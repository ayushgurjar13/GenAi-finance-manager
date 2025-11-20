"""
Google ADK A2A Server
Exposes Google ADK agents as A2A-compliant endpoints for CrewAI delegation
"""
import os
from dotenv import load_dotenv
from flask import Flask, jsonify, request
import json
import google.generativeai as genai
import logging
from datetime import datetime

load_dotenv()

app = Flask(__name__)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/a2a_server.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configure Google AI
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Agent Card - describes the coordinator's capabilities
AGENT_CARD = {
    "name": "Financial Coordinator Agent",
    "description": "Google ADK-powered coordinator for financial analysis, providing meta-analysis and strategic synthesis across multiple agents",
    "capabilities": [
        "financial-analysis",
        "multi-agent-coordination",
        "strategic-synthesis",
        "budget-validation",
        "expense-categorization-review",
        "financial-advice-validation"
    ],
    "version": "1.0.0",
    "protocol_version": "1.0",
    "endpoints": {
        "chat": "/a2a/chat",
        "tasks": "/a2a/tasks"
    },
    "authentication": {
        "required": False,
        "schemes": []
    },
    "models": {
        "categorizer_analyzer": {
            "name": "Categorizer Analyzer",
            "description": "Validates and analyzes transaction categorization",
            "model": "gemini-2.0-flash"
        },
        "budgeter_analyzer": {
            "name": "Budgeter Analyzer", 
            "description": "Validates and analyzes budget planning",
            "model": "gemini-2.0-flash"
        },
        "advisor_analyzer": {
            "name": "Advisor Analyzer",
            "description": "Validates and analyzes financial advice",
            "model": "gemini-2.0-flash"
        },
        "coordinator": {
            "name": "Strategic Coordinator",
            "description": "Provides strategic synthesis and coordination across all agents",
            "model": "gemini-2.0-flash"
        }
    }
}

# Create specialized Google AI models
categorizer_model = genai.GenerativeModel(
    'gemini-2.0-flash',
    system_instruction="You validate and analyze transaction categorization outputs. Provide insights on category accuracy and improvement suggestions."
)

budgeter_model = genai.GenerativeModel(
    'gemini-2.0-flash',
    system_instruction="You validate and analyze budget planning outputs. Focus on financial prudence, realistic limits, and Indian context."
)

advisor_model = genai.GenerativeModel(
    'gemini-2.0-flash',
    system_instruction="You validate and analyze financial advice outputs. Provide strategic insights, identify gaps, and suggest improvements."
)

coordinator_model = genai.GenerativeModel(
    'gemini-2.0-flash',
    system_instruction="""You are the Strategic Coordinator for a multi-agent financial analysis system.

Your role:
1. Coordinate communication between multiple agents (categorizer, budgeter, advisor)
2. Synthesize insights from all agents into cohesive recommendations
3. Provide meta-analysis and strategic insights
4. Identify conflicts, gaps, or opportunities across agent outputs
5. Create actionable 30-60-90 day plans

You see the big picture and provide strategic value through coordination."""
)

@app.route('/.well-known/agent-card.json', methods=['GET'])
def agent_card():
    """Return the A2A agent card describing capabilities"""
    return jsonify(AGENT_CARD)

@app.route('/a2a/chat', methods=['POST'])
def chat():
    """
    A2A chat endpoint for agent-to-agent communication
    Handles messages from CrewAI agents and routes to appropriate Google ADK model
    """
    try:
        data = request.json
        messages = data.get('messages', [])
        agent_type = data.get('agent_type', 'coordinator')  # which agent to use
        
        logger.info(f"📥 A2A Chat Request received")
        logger.info(f"   Agent Type: {agent_type}")
        logger.info(f"   Message Count: {len(messages)}")
        
        if not messages:
            logger.warning("⚠️ No messages provided in A2A request")
            return jsonify({"error": "No messages provided"}), 400
        
        # Get the last user message
        last_message = messages[-1].get('content', '')
        logger.info(f"   Message Preview: {last_message[:100]}...")
        
        # Route to appropriate model based on agent_type or content
        if 'categoriz' in last_message.lower() or agent_type == 'categorizer':
            model = categorizer_model
            model_name = "Categorizer Analyzer"
        elif 'budget' in last_message.lower() or agent_type == 'budgeter':
            model = budgeter_model
            model_name = "Budgeter Analyzer"
        elif 'advice' in last_message.lower() or 'advisor' in last_message.lower() or agent_type == 'advisor':
            model = advisor_model
            model_name = "Advisor Analyzer"
        else:
            model = coordinator_model
            model_name = "Strategic Coordinator"
        
        logger.info(f"🤖 Routing to: {model_name}")
        
        # Generate response
        response = model.generate_content(last_message)
        
        logger.info(f"📤 A2A Chat Response sent (length: {len(response.text)})")
        
        return jsonify({
            "response": {
                "role": "assistant",
                "content": response.text
            },
            "status": "completed",
            "agent_used": model_name
        })
        
    except Exception as e:
        logger.error(f"❌ A2A Chat Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/a2a/tasks', methods=['POST'])
def tasks():
    """
    A2A tasks endpoint for delegating specific tasks
    """
    try:
        data = request.json
        task_description = data.get('description', '')
        task_type = data.get('type', 'general')
        context = data.get('context', {})
        
        logger.info(f"📥 A2A Task Request received")
        logger.info(f"   Task Type: {task_type}")
        logger.info(f"   Description: {task_description[:100]}...")
        
        # Build prompt with context
        prompt = f"""Task: {task_description}

Type: {task_type}
Context: {json.dumps(context, indent=2)}

Please provide your analysis and recommendations."""

        # Route based on task type
        if task_type == 'categorization':
            model = categorizer_model
            model_name = "Categorizer Analyzer"
        elif task_type == 'budgeting':
            model = budgeter_model
            model_name = "Budgeter Analyzer"
        elif task_type == 'advice':
            model = advisor_model
            model_name = "Advisor Analyzer"
        elif task_type == 'synthesis':
            model = coordinator_model
            model_name = "Strategic Coordinator"
        else:
            model = coordinator_model
            model_name = "Strategic Coordinator"
        
        logger.info(f"🤖 Using model: {model_name}")
        
        response = model.generate_content(prompt)
        
        task_id = f"task_{hash(task_description) % 10000}"
        logger.info(f"📤 A2A Task Response sent (ID: {task_id}, length: {len(response.text)})")
        
        return jsonify({
            "task_id": task_id,
            "status": "completed",
            "result": response.text,
            "model_used": model_name
        })
        
    except Exception as e:
        logger.error(f"❌ A2A Task Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "Google ADK A2A Server"})

if __name__ == '__main__':
    port = int(os.getenv('A2A_SERVER_PORT', 5001))
    print(f"🚀 Google ADK A2A Server starting on http://localhost:{port}")
    print(f"📋 Agent Card: http://localhost:{port}/.well-known/agent-card.json")
    print(f"💬 Chat endpoint: http://localhost:{port}/a2a/chat")
    print(f"📝 Tasks endpoint: http://localhost:{port}/a2a/tasks")
    app.run(host='0.0.0.0', port=port, debug=False)
