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

advisor_agent = Agent(
    role="Personal Finance Advisor",
    goal="Provide actionable, personalized savings tips and overspending alerts.",
    backstory="""You are a proactive financial coach who spots risks early and gives empathetic, practical advice. 
    You use financial best practices and user history to guide decisions.""",
    llm=llm,
    verbose=True,
    a2a=a2a_config  
)