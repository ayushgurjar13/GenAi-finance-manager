from crewai import Task
from src.agents.categorizer_agent import categorizer_agent
from src.tools.reflection_tool import reflection_tool
from src.callbacks import trigger_task_complete

# Callback function for categorization task
def categorization_callback(output):
    """Called when categorization task completes"""
    trigger_task_complete(
        agent_name="Categorizer Agent",
        task_output=str(output)
    )

categorization_task = Task(
    description=(
        "You are given raw transaction data from an Indian user.\n"
        "Categorize EVERY transaction into one of these categories: "
        "Food, Groceries, Rent, Utilities, Shopping, Entertainment, Transport, Health, Investments, Income, Bills, Other.\n\n"
        "Transactions:\n{transactions}\n\n"
        "Return ONLY a valid JSON array. Each item must have: description, amount, category."
    ),
    expected_output="A JSON array of objects with keys: description (str), amount (float), category (str).",
    agent=categorizer_agent,
    tools=[reflection_tool],
    callback=categorization_callback, 
)