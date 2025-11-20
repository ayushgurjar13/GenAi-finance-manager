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
    fail_fast=False  # Continue if coordinator unavailable
)

categorizer_agent = Agent(
    role="Expense Categorization Specialist",
    goal="Accurately categorize each transaction into standard financial categories.",
    backstory="""You are a meticulous financial analyst with 10+ years of experience in Indian personal finance. 
    You never guess—you use context to assign categories like Food, Shopping, Income, Rent, etc.""",
    llm=llm,
    verbose=True,
    a2a=a2a_config  # Enable A2A delegation to Google ADK coordinator
)