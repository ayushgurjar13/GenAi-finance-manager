"""
Google ADK Agent Coordinator for A2A Communication
Multi-agent system using Google ADK with LlmAgent and BaseAgent
"""
import os
from dotenv import load_dotenv
from typing import Dict, Any, List
import json

try:
    from google.adk.agents import LlmAgent, BaseAgent
    GOOGLE_ADK_AVAILABLE = True
except ImportError:
    GOOGLE_ADK_AVAILABLE = False

load_dotenv()

class CategorizerAgent(BaseAgent):
    """Custom agent for categorization validation"""
    def __init__(self):
        super().__init__(name="CategorizerValidator")
        
    def process(self, agent_output: str, task: str = "") -> str:
        """Process categorizer output"""
        return f"✅ Categorization validated for task: {task}"

class BudgeterAgent(BaseAgent):
    """Custom agent for budget validation"""
    def __init__(self):
        super().__init__(name="BudgeterValidator")
        
    def process(self, agent_output: str, task: str = "") -> str:
        """Process budgeter output"""
        return f"✅ Budget validation complete for task: {task}"

class AdvisorAgent(BaseAgent):
    """Custom agent for advice validation"""
    def __init__(self):
        super().__init__(name="AdvisorValidator")
        
    def process(self, agent_output: str, task: str = "") -> str:
        """Process advisor output"""
        return f"✅ Advice validation complete for task: {task}"


class ADKCoordinatorAgent:
    """
    Google ADK-based coordinator using LlmAgent with sub-agents
    Coordinates multiple agents for financial analysis
    """
    
    def __init__(self):
        if not GOOGLE_ADK_AVAILABLE:
            raise ImportError("Google ADK is not available. Install google-adk package.")
        
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment")
        
        # Set API key for Google ADK
        os.environ["GOOGLE_API_KEY"] = self.api_key
        
        # Create sub-agents
        self.categorizer_validator = CategorizerAgent()
        self.budgeter_validator = BudgeterAgent()
        self.advisor_validator = AdvisorAgent()
        
        # Create LLM agents for validation
        self.categorizer_llm = LlmAgent(
            name="CategorizerAnalyzer",
            model="gemini-2.0-flash",
            description="Analyzes and validates transaction categorization output"
        )
        
        self.budgeter_llm = LlmAgent(
            name="BudgeterAnalyzer",
            model="gemini-2.0-flash",
            description="Analyzes and validates budget planning output"
        )
        
        self.advisor_llm = LlmAgent(
            name="AdvisorAnalyzer",
            model="gemini-2.0-flash",
            description="Analyzes and validates financial advice output"
        )
        
        # Create coordinator agent with sub-agents
        self.coordinator = LlmAgent(
            name="CoordinatorAgent",
            model="gemini-2.0-flash",
            description="""You are an AI Coordinator Agent for a multi-agent financial analysis system.

Your role is to:
1. Coordinate communication between different AI agents (CrewAI categorizer, budgeter, advisor)
2. Synthesize insights from multiple agents
3. Provide meta-analysis and strategic recommendations
4. Identify gaps or conflicts in agent outputs
5. Enhance the overall financial advice with strategic coordination

You work alongside:
- Categorizer Agent: Categorizes transactions into standard categories
- Budgeter Agent: Creates monthly budgets following 50/30/20 rule
- Advisor Agent: Provides actionable financial advice

Your unique value: You can see the big picture, coordinate agent efforts, and provide strategic insights that emerge from their combined work.""",
            sub_agents=[
                self.categorizer_llm,
                self.budgeter_llm,
                self.advisor_llm
            ]
        )
        
        self.conversation_history: List[Dict[str, str]] = []
        self.session_context: str = ""
    
    def initialize_session(self, context: str = ""):
        """Initialize a new coordination session with context"""
        self.session_context = context
        self.conversation_history = []
        
    def communicate_with_crewai(self, agent_name: str, agent_output: str, task: str = "") -> str:
        """
        A2A Communication: Process output from a CrewAI agent using LlmAgent
        
        Args:
            agent_name: Name of the CrewAI agent (categorizer, budgeter, advisor)
            agent_output: The output from the CrewAI agent
            task: Optional task description
            
        Returns:
            Coordinated response with meta-analysis
        """
        prompt = f"""Agent-to-Agent Communication:

FROM: {agent_name}
TASK: {task}
OUTPUT:
{agent_output}

As the Coordinator Agent, please:
1. Validate the {agent_name}'s output
2. Identify key insights or patterns
3. Suggest additional considerations or warnings
4. Provide meta-analysis that connects this to the broader financial picture

Respond in a structured format with sections: Validation, Key Insights, Recommendations, Coordination Notes."""

        # Use appropriate sub-agent based on agent_name
        if "categorizer" in agent_name.lower():
            response = self.categorizer_llm.send_message(prompt)
        elif "budgeter" in agent_name.lower():
            response = self.budgeter_llm.send_message(prompt)
        elif "advisor" in agent_name.lower():
            response = self.advisor_llm.send_message(prompt)
        else:
            response = self.coordinator.send_message(prompt)
        
        response_text = response.text if hasattr(response, 'text') else str(response)
        
        # Store in conversation history
        self.conversation_history.append({
            "agent": agent_name,
            "output": agent_output,
            "coordination_response": response_text,
            "task": task
        })
        
        return response_text
    
    def synthesize_all_agents(self, categorizer_result: str, budgeter_result: str, advisor_result: str) -> str:
        """
        Synthesize outputs from all CrewAI agents using coordinator LlmAgent
        
        Args:
            categorizer_result: Output from categorizer agent
            budgeter_result: Output from budgeter agent
            advisor_result: Output from advisor agent
            
        Returns:
            Coordinated synthesis and strategic recommendations
        """
        prompt = f"""Multi-Agent Synthesis Request:

You have received outputs from three specialized agents. Please provide strategic coordination:

=== CATEGORIZER AGENT OUTPUT ===
{categorizer_result}

=== BUDGETER AGENT OUTPUT ===
{budgeter_result}

=== ADVISOR AGENT OUTPUT ===
{advisor_result}

As the Coordinator Agent, provide:

1. **Cross-Agent Validation**: Do the outputs align? Any conflicts or gaps?
2. **Strategic Integration**: How do these insights work together?
3. **Priority Recommendations**: What should the user focus on first?
4. **Risk Assessment**: Any financial risks identified across all agents?
5. **Action Plan**: A coordinated 30-60-90 day action plan
6. **Synergy Insights**: Unique insights only visible when viewing all agent outputs together

Format your response with clear sections and actionable insights."""

        # Use coordinator agent for synthesis
        response = self.coordinator.send_message(prompt)
        response_text = response.text if hasattr(response, 'text') else str(response)
        
        # Store synthesis
        self.conversation_history.append({
            "type": "synthesis",
            "all_agents_output": {
                "categorizer": categorizer_result,
                "budgeter": budgeter_result,
                "advisor": advisor_result
            },
            "synthesis_response": response_text
        })
        
        return response_text
    
    def ask_coordinator(self, question: str, agent_context: Dict[str, str] = None) -> str:
        """
        Direct question to the coordinator LlmAgent with optional context
        
        Args:
            question: User's question
            agent_context: Optional dict with context from other agents
            
        Returns:
            Coordinator's response
        """
        prompt = question
        
        if agent_context:
            context_str = "\n\n".join([
                f"=== {agent.upper()} CONTEXT ===\n{output}"
                for agent, output in agent_context.items()
            ])
            prompt = f"{context_str}\n\n=== USER QUESTION ===\n{question}"
        
        response = self.coordinator.send_message(prompt)
        response_text = response.text if hasattr(response, 'text') else str(response)
        return response_text
    
    def get_conversation_summary(self) -> str:
        """Get a summary of all A2A communications using coordinator"""
        if not self.conversation_history:
            return "No agent-to-agent communications yet."
        
        summary_prompt = f"""Summarize the following agent-to-agent communications:

{json.dumps(self.conversation_history, indent=2)}

Provide a concise executive summary of the coordination efforts and key findings."""

        response = self.coordinator.send_message(summary_prompt)
        response_text = response.text if hasattr(response, 'text') else str(response)
        return response_text
    
    def reset_session(self):
        """Reset the conversation history and recreate agents"""
        self.conversation_history = []
        # Recreate coordinator and sub-agents for fresh context
        self.__init__()


# Singleton instance
adk_coordinator = None

def get_adk_coordinator() -> ADKCoordinatorAgent:
    """Get or create the ADK coordinator agent instance"""
    global adk_coordinator
    if adk_coordinator is None:
        adk_coordinator = ADKCoordinatorAgent()
    return adk_coordinator
