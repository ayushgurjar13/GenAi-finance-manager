
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from pathlib import Path
import json
import os
import sys
import google.generativeai as genai
from dotenv import load_dotenv
import pickle

# Google ADK imports
try:
    from google import genai as google_genai
    from google.genai import types
    GOOGLE_ADK_AVAILABLE = True
except ImportError:
    GOOGLE_ADK_AVAILABLE = False
    logger_temp = None

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.crew import create_finance_crew, run_crew_with_adk_coordination
from src.logging_config import setup_logging, get_logger
from src.models import Transaction, FinancialData, ChatMessage, SavingsGoal
from src.callbacks import trigger_chat_message, trigger_chat_response, trigger_analysis_start, trigger_analysis_complete, trigger_error
from src.callback_storage import callback_storage

# Setup
load_dotenv()
setup_logging()
logger = get_logger(__name__)

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Configure Google ADK if available
if GOOGLE_ADK_AVAILABLE:
    google_genai_client = google_genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
else:
    google_genai_client = None

# Page config
st.set_page_config(
    page_title="🤖 AI Finance Manager",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
        margin-left: 20%;
    }
    .assistant-message {
        background-color: #f3e5f5;
        margin-right: 20%;
    }
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """Initialize Streamlit session state"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'adk_chat_session' not in st.session_state:
        st.session_state.adk_chat_session = None
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'financial_report' not in st.session_state:
        st.session_state.financial_report = None
    if 'transactions_df' not in st.session_state:
        st.session_state.transactions_df = None
    if 'savings_goals' not in st.session_state:
        st.session_state.savings_goals = []
    if 'session_id' not in st.session_state:
        st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    if 'created_at' not in st.session_state:
        st.session_state.created_at = datetime.now().isoformat()
    if 'a2a_enabled' not in st.session_state:
        st.session_state.a2a_enabled = True  # Enable A2A by default
    if 'adk_coordination_results' not in st.session_state:
        st.session_state.adk_coordination_results = None

def load_transactions(file_path):
    """Load transactions from CSV file"""
    try:
        df = pd.read_csv(file_path)
        df['Date'] = pd.to_datetime(df['Date'])
        df['Amount'] = df['Amount'].astype(float)
        logger.info(f"Loaded {len(df)} transactions from {file_path}")
        return df
    except Exception as e:
        logger.error(f"Error loading transactions: {e}")
        st.error(f"Error loading file: {e}")
        return None

def analyze_transactions(df):
    """Analyze transactions using CrewAI agents with optional ADK coordination"""
    try:
        logger.info("Starting transaction analysis with CrewAI agents")
        
        # Convert dataframe to string format for agents
        transactions_str = df.to_string(index=False)
        
        # Check if A2A communication is enabled
        if st.session_state.a2a_enabled:
            logger.info("A2A communication enabled - using ADK Coordinator")
            
            with st.spinner("🤖 AI Agents are analyzing (with ADK Coordinator)..."):
                # Run crew with ADK coordination
                result = run_crew_with_adk_coordination(transactions_str)
                
                # Store coordination results
                st.session_state.adk_coordination_results = result.get("adk_coordination")
                
                # Return the crew result
                crew_output = result.get("crew_result", "")
                
                logger.info("Analysis with A2A coordination completed successfully")
                return crew_output
        else:
            # Original method without A2A
            logger.info("A2A communication disabled - using standard CrewAI")
            crew = create_finance_crew(transactions_str)
            
            with st.spinner("🤖 AI Agents are analyzing your finances..."):
                result = crew.kickoff()
            
            logger.info("Analysis completed successfully")
            return str(result)
    
    except Exception as e:
        logger.error(f"Error during analysis: {e}")
        st.error(f"Analysis error: {e}")
        return None

def create_spending_charts(df):
    """Create interactive spending visualizations"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Category breakdown pie chart
        category_totals = df.groupby('Category')['Amount'].sum().abs()
        fig_pie = px.pie(
            values=category_totals.values,
            names=category_totals.index,
            title="Spending by Category",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Monthly trend
        df_expense = df[df['Amount'] < 0].copy()
        df_expense['Month'] = df_expense['Date'].dt.to_period('M').astype(str)
        monthly_spend = df_expense.groupby('Month')['Amount'].sum().abs()
        
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=monthly_spend.index,
            y=monthly_spend.values,
            mode='lines+markers',
            name='Monthly Spending',
            line=dict(color='#764ba2', width=3),
            marker=dict(size=10)
        ))
        fig_line.update_layout(
            title="Monthly Spending Trend",
            xaxis_title="Month",
            yaxis_title="Amount (₹)",
            hovermode='x unified'
        )
        st.plotly_chart(fig_line, use_container_width=True)

def create_category_bar_chart(df):
    """Create category comparison bar chart"""
    expense_df = df[df['Amount'] < 0].copy()
    expense_df['Amount'] = expense_df['Amount'].abs()
    category_summary = expense_df.groupby('Category')['Amount'].agg(['sum', 'count']).reset_index()
    category_summary.columns = ['Category', 'Total', 'Count']
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=category_summary['Category'],
        y=category_summary['Total'],
        text=category_summary['Total'].apply(lambda x: f'₹{x:,.0f}'),
        textposition='auto',
        marker=dict(
            color=category_summary['Total'],
            colorscale='Viridis',
            showscale=True
        )
    ))
    fig.update_layout(
        title="Total Spending by Category",
        xaxis_title="Category",
        yaxis_title="Amount (₹)",
        showlegend=False
    )
    st.plotly_chart(fig, use_container_width=True)

def save_chat_session():
    """Save chat session to disk"""
    try:
        session_dir = Path(__file__).parent / "sessions"
        session_dir.mkdir(exist_ok=True)
        
        session_file = session_dir / f"chat_session_{st.session_state.session_id}.json"
        
        session_data = {
            'session_id': st.session_state.session_id,
            'chat_history': st.session_state.chat_history,
            'created_at': st.session_state.get('created_at', datetime.now().isoformat()),
            'last_updated': datetime.now().isoformat()
        }
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, default=str)
        
        logger.info(f"Chat session saved: {session_file}")
    except Exception as e:
        logger.error(f"Error saving chat session: {e}")

def load_chat_session(session_id):
    """Load chat session from disk"""
    try:
        session_dir = Path(__file__).parent / "sessions"
        session_file = session_dir / f"chat_session_{session_id}.json"
        
        if session_file.exists():
            with open(session_file, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            return session_data
    except Exception as e:
        logger.error(f"Error loading chat session: {e}")
    return None

def chatbot_interface():
    """AI Chatbot interface using Google ADK"""
    st.markdown("### 💬 Chat with AI Financial Advisor (Google ADK)")
    
    # Session management
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("💾 Save Session"):
            save_chat_session()
            st.success("Session saved!")
    
    # Display chat history
    for msg in st.session_state.chat_history:
        role_class = "user-message" if msg['role'] == 'user' else "assistant-message"
        st.markdown(f'<div class="chat-message {role_class}"><b>{msg["role"].title()}:</b> {msg["content"]}</div>', 
                   unsafe_allow_html=True)
    
    # Chat input
    user_input = st.chat_input("Ask me anything about your finances...")
    
    if user_input:
        # Add user message
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_input,
            'timestamp': datetime.now().isoformat()
        })
        
        # Trigger callback for user message (auto-saves via callback)
        trigger_chat_message(
            user_id=st.session_state.session_id,
            message=user_input,
            session_id=st.session_state.session_id,
            chat_history=st.session_state.chat_history,
            created_at=st.session_state.get('created_at', datetime.now().isoformat())
        )
        
        # Generate response using Google ADK or Gemini
        try:
            if GOOGLE_ADK_AVAILABLE and google_genai_client:
                # Use Google ADK
                # Build context from analysis if available
                system_instruction = "You are an expert Indian financial advisor. Provide practical, actionable advice in a friendly tone. Use Indian rupees (₹) and context when discussing finances."
                
                if st.session_state.financial_report:
                    system_instruction += f"\n\nFinancial Report Context:\n{st.session_state.financial_report[:1000]}"
                
                # Initialize or continue chat session
                if st.session_state.adk_chat_session is None:
                    # Create new chat session
                    st.session_state.adk_chat_session = google_genai_client.chats.create(
                        model="gemini-2.0-flash",
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=0.7,
                        )
                    )
                
                # Send message
                response = st.session_state.adk_chat_session.send_message(user_input)
                assistant_response = response.text
                
            else:
                # Fallback to regular Gemini API
                model = genai.GenerativeModel("gemini-2.0-flash")
                
                # Build context from analysis if available
                context = ""
                if st.session_state.financial_report:
                    context = f"Financial Report Context:\n{st.session_state.financial_report[:1000]}\n\n"
                
                # Build chat history
                chat_context = "\n".join([
                    f"{msg['role']}: {msg['content']}" 
                    for msg in st.session_state.chat_history[-5:]
                ])
                
                prompt = f"""{context}You are an expert Indian financial advisor. 
                Provide practical, actionable advice in a friendly tone.
                Use Indian rupees (₹) and context when discussing finances.
                
                Chat History:
                {chat_context}
                
                Respond to the latest user message with specific, helpful financial advice."""
                
                response = model.generate_content(prompt)
                assistant_response = response.text
            
            # Add assistant message
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': assistant_response,
                'timestamp': datetime.now().isoformat()
            })
            
            # Trigger callback for chat response (auto-saves via callback)
            trigger_chat_response(
                response=assistant_response,
                model="gemini-2.0-flash" if GOOGLE_ADK_AVAILABLE else "gemini",
                session_id=st.session_state.session_id,
                chat_history=st.session_state.chat_history
            )
            
            # Force save callbacks to ensure they're persisted
            callback_storage.save_to_json()
            
            logger.info(f"Chatbot interaction - User: {user_input[:50]}...")
            st.rerun()
            
        except Exception as e:
            logger.error(f"Chatbot error: {e}")
            st.error(f"Chat error: {e}")
            # Try fallback to regular Gemini if ADK fails
            if GOOGLE_ADK_AVAILABLE:
                st.info("Falling back to standard Gemini API...")

def main():
    """Main application"""
    init_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Finance Manager</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #666; font-size: 1.2rem;">Powered by Google Gemini AI, CrewAI & Multi-Agent System</p>', 
                unsafe_allow_html=True)
    st.divider()
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/clouds/200/money-bag.png", width=150)
        st.markdown("### 📊 Financial Dashboard")
        st.markdown("---")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload Transaction CSV",
            type=['csv'],
            help="Upload your transaction history in CSV format"
        )
        
        if uploaded_file:
            df = load_transactions(uploaded_file)
            if df is not None:
                st.session_state.transactions_df = df
                st.success(f"✅ Loaded {len(df)} transactions")
        
        # Default file option
        if st.button("📂 Load Sample Data"):
            default_path = Path(__file__).parent.parent / "data" / "transactions.csv"
            if default_path.exists():
                df = load_transactions(default_path)
                if df is not None:
                    st.session_state.transactions_df = df
                    st.success(f"✅ Loaded {len(df)} transactions")
        
        st.markdown("---")
        st.markdown("### 🔧 Tech Stack")
        st.markdown("""
        - 🐍 Python
        - 🎈 Streamlit
        - 🤖 Google Gemini AI
        - 🔷 Google ADK
        - 👥 CrewAI
        - 📊 Plotly
        - ✅ Pydantic
        - 🗄️ ChromaDB
        """)
        
        st.markdown("---")
        st.markdown("### 💾 Session Management")
        
        # Display current session ID
        st.caption(f"Session: {st.session_state.session_id}")
        
        # Load previous session
        session_dir = Path(__file__).parent / "sessions"
        if session_dir.exists():
            session_files = sorted(session_dir.glob("chat_session_*.json"), reverse=True)
            if session_files:
                session_options = ["Current Session"] + [f.stem.replace("chat_session_", "") for f in session_files[:10]]
                selected_session = st.selectbox("Load Session", session_options)
                
                if selected_session != "Current Session" and st.button("📂 Load Selected"):
                    loaded_data = load_chat_session(selected_session)
                    if loaded_data:
                        st.session_state.chat_history = loaded_data['chat_history']
                        st.session_state.session_id = loaded_data['session_id']
                        st.success("Session loaded!")
                        st.rerun()
        
        # Clear chat button
        if st.button("🗑️ Clear Chat"):
            st.session_state.chat_history = []
            st.session_state.adk_chat_session = None
            st.session_state.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            st.success("Chat cleared!")
            st.rerun()
    
    # Main content tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Analysis", "💬 AI Chatbot", "🔗 A2A Coordination", "🎯 Goals", "📋 Reports"])
    
    with tab1:
        st.markdown("## 📊 Financial Analysis")
        
        # A2A Communication Toggle
        col_toggle, col_space = st.columns([1, 3])
        with col_toggle:
            st.session_state.a2a_enabled = st.checkbox(
                "🔗 Enable A2A Communication",
                value=st.session_state.a2a_enabled,
                help="Enable Agent-to-Agent communication with Google ADK Coordinator for enhanced insights"
            )
        
        if st.session_state.transactions_df is not None:
            df = st.session_state.transactions_df
            
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            total_income = df[df['Amount'] > 0]['Amount'].sum()
            total_expenses = df[df['Amount'] < 0]['Amount'].sum()
            net_savings = total_income + total_expenses
            savings_rate = (net_savings / total_income * 100) if total_income > 0 else 0
            
            with col1:
                st.metric("💰 Total Income", f"₹{total_income:,.2f}")
            with col2:
                st.metric("💸 Total Expenses", f"₹{abs(total_expenses):,.2f}")
            with col3:
                st.metric("💵 Net Savings", f"₹{net_savings:,.2f}")
            with col4:
                st.metric("📊 Savings Rate", f"{savings_rate:.1f}%")
            
            st.divider()
            
            # Transaction table
            st.markdown("### 📋 Transaction History")
            st.dataframe(
                df.style.format({'Amount': '₹{:,.2f}'}),
                use_container_width=True,
                height=300
            )
            
            st.divider()
            
            # Visualizations
            st.markdown("### 📊 Spending Analytics")
            create_spending_charts(df)
            create_category_bar_chart(df)
            
            st.divider()
            
            # Run AI analysis
            if st.button("🚀 Run AI Analysis", type="primary", use_container_width=True):
                report = analyze_transactions(df)
                if report:
                    st.session_state.financial_report = report
                    st.session_state.analysis_complete = True
                    
                    # Save report
                    report_path = Path(__file__).parent.parent / "finance_report.md"
                    with open(report_path, "w", encoding="utf-8") as f:
                        f.write("# AI Personal Finance Report\n\n")
                        f.write(str(report))
                    
                    st.success("✅ Analysis complete! Check the Reports tab.")
                    logger.info("Financial analysis completed and saved")
        else:
            st.info("👆 Please upload a transaction CSV file or load sample data from the sidebar.")
    
    with tab2:
        chatbot_interface()
    
    with tab3:
        st.markdown("## 🔗 Agent-to-Agent (A2A) Coordination")
        st.caption("Real-time communication between CrewAI agents and Google ADK Coordinator")
        
        if not st.session_state.a2a_enabled:
            st.warning("⚠️ A2A Communication is currently disabled. Enable it in the Analysis tab to see coordination insights.")
        elif st.session_state.adk_coordination_results is None:
            st.info("💡 Run an AI Analysis with A2A enabled to see coordination insights here.")
        else:
            coordination = st.session_state.adk_coordination_results
            
            st.success("✅ A2A Coordination Active - Google ADK Coordinator is enhancing agent collaboration")
            
            # Display coordination for each agent
            st.markdown("### 🤝 Agent Coordination Feedback")
            
            # Categorizer feedback
            with st.expander("📊 Categorizer Agent Coordination", expanded=True):
                if coordination.get("categorizer_feedback"):
                    st.markdown(coordination["categorizer_feedback"])
                else:
                    st.info("No coordination feedback available")
            
            # Budgeter feedback
            with st.expander("💰 Budgeter Agent Coordination", expanded=True):
                if coordination.get("budgeter_feedback"):
                    st.markdown(coordination["budgeter_feedback"])
                else:
                    st.info("No coordination feedback available")
            
            # Advisor feedback  
            with st.expander("💡 Advisor Agent Coordination", expanded=True):
                if coordination.get("advisor_feedback"):
                    st.markdown(coordination["advisor_feedback"])
                else:
                    st.info("No coordination feedback available")
            
            st.divider()
            
            # Strategic synthesis
            st.markdown("### 🎯 Strategic Synthesis")
            st.caption("Cross-agent insights and coordinated recommendations from ADK Coordinator")
            
            if coordination.get("strategic_synthesis"):
                st.markdown(coordination["strategic_synthesis"])
            else:
                st.info("No strategic synthesis available")
            
            st.divider()
            
            # A2A Communication Stats
            st.markdown("### 📊 A2A Communication Stats")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Agents Coordinated", "3", help="Categorizer, Budgeter, Advisor")
            with col2:
                st.metric("Coordination Type", "Sequential", help="Agents communicate in sequence")
            with col3:
                coordinator_status = "✅ Active" if coordination else "❌ Inactive"
                st.metric("ADK Coordinator", coordinator_status)
    
    with tab4:
        st.markdown("## 🎯 Savings Goals")
        
        # Add new goal
        with st.expander("➕ Add New Goal"):
            with st.form("new_goal"):
                goal_name = st.text_input("Goal Name", placeholder="e.g., Emergency Fund")
                goal_amount = st.number_input("Target Amount (₹)", min_value=0.0, step=1000.0)
                current_amount = st.number_input("Current Amount (₹)", min_value=0.0, step=1000.0)
                goal_deadline = st.date_input("Target Date")
                
                if st.form_submit_button("Add Goal"):
                    new_goal = {
                        'name': goal_name,
                        'target': goal_amount,
                        'current': current_amount,
                        'deadline': goal_deadline.isoformat()
                    }
                    st.session_state.savings_goals.append(new_goal)
                    st.success(f"✅ Added goal: {goal_name}")
                    st.rerun()
        
        # Display goals
        if st.session_state.savings_goals:
            for idx, goal in enumerate(st.session_state.savings_goals):
                progress = (goal['current'] / goal['target'] * 100) if goal['target'] > 0 else 0
                
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"### {goal['name']}")
                    st.progress(min(progress / 100, 1.0))
                    st.caption(f"₹{goal['current']:,.0f} / ₹{goal['target']:,.0f} ({progress:.1f}%)")
                with col2:
                    st.metric("Remaining", f"₹{goal['target'] - goal['current']:,.0f}")
                with col3:
                    st.metric("Deadline", goal['deadline'])
                
                st.divider()
        else:
            st.info("No savings goals yet. Add one above!")
    
    with tab5:
        st.markdown("## 📋 Financial Reports")
        
        if st.session_state.financial_report:
            st.markdown(st.session_state.financial_report)
            
            # Download button
            report_path = Path(__file__).parent.parent / "finance_report.md"
            if report_path.exists():
                with open(report_path, 'r', encoding='utf-8') as f:
                    st.download_button(
                        "📥 Download Report",
                        f.read(),
                        file_name="finance_report.md",
                        mime="text/markdown"
                    )
        else:
            st.info("No report generated yet. Run the AI analysis from the Analysis tab.")

if __name__ == "__main__":
    main()
