from crewai import Task
from src.agents.budgeter_agent import budgeter_agent
from src.callbacks import trigger_task_complete

# Callback function for budgeting task
def budgeting_callback(output):
    """Called when budgeting task completes"""
    trigger_task_complete(
        agent_name="Budgeter Agent",
        task_output=str(output)
    )

budgeting_task = Task(
    description=(
        "Based on the categorized transactions below, create a detailed monthly budget for an Indian urban professional.\n"
        "Assume monthly income is ₹120000 (from salary entries).\n"
        "Follow these rules:\n"
        "- Rent should be ≤25% of income\n"
        "- Groceries + Food ≤20%\n"
        "- Savings/Investments ≥20%\n"
        "- Include realistic Indian spends: UPI, Swiggy, Metro, Festivals\n\n"
        "Categorized Data:\n{categorized_data}\n\n"
        "Output a markdown table with: Category, Current Spend, Recommended Limit, Notes"
    ),
    expected_output="A markdown table with 4 columns: Category, Current Spend (₹), Recommended Limit (₹), Notes",
    agent=budgeter_agent,
    callback=budgeting_callback, 
)