from crewai import Agent, LLM
from crewai.a2a import A2AConfig
from dotenv import load_dotenv
import os

load_dotenv()

# Use Gemini 2.0 Flash via litellm routing
llm = LLM(
    model="gemini/gemini-2.0-flash",
    api_key=os.getenv("GOOGLE_API_KEY"),
)

# A2A Configuration for Google ADK Coordinator
a2a_config = A2AConfig(
    endpoint="http://localhost:5001/.well-known/agent-card.json",
    timeout=120,
    max_turns=10,
    fail_fast=False  
)

budgeter_agent = Agent(
    role="Adaptive Budget Planner",
    goal="Create a personalized monthly budget based on spending patterns frpm transactions.csv.",
    backstory="""You are a certified financial planner who builds dynamic budgets that adjust to user behavior. 
    You follow the 50/30/20 rule but adapt based on real data.""",
    llm=llm,
    verbose=True,
    a2a=a2a_config  
)