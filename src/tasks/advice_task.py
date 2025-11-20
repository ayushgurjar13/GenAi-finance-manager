from crewai import Task
from src.agents.advisor_agent import advisor_agent
from src.tools.rag_tool import finance_rag_tool
from src.callbacks import trigger_task_complete

# Callback function for advice task
def advice_callback(output):
    """Called when advice task completes"""
    trigger_task_complete(
        agent_name="Advisor Agent",
        task_output=str(output)
    )

advice_task = Task(
    description=(
        "You are a top Indian financial advisor. Analyze the user's budget and spending below.\n"
        "Generate a comprehensive personal finance report with:\n"
        "1. A short spending insight summary (2-3 lines)\n"
        "2. **At least 7 detailed, actionable suggestions** using Indian context:\n"
        "   - Emergency fund (6 months)\n"
        "   - Section 80C tax savings (PPF, ELSS)\n"
        "   - SIP in Nifty 50\n"
        "   - Health insurance (₹10L+)\n"
        "   - UPI spend tracking\n"
        "   - Festival budgeting\n"
        "   - Subscription audit\n"
        "   - Rent vs EMI advice\n"
        "3. A summary table of actions (Monthly Action, Annual Impact)\n\n"
        "Budget Data:\n{budget_data}\n\n"
        "Use rupees (₹), Indian brands (Swiggy, Paytm, LIC), and realistic numbers."
    ),
    expected_output=(
        "A well-formatted markdown report with:\n"
        "- Spending Insights section\n"
        "- 7+ numbered detailed recommendations\n"
        "- Bonus tips section\n"
        "- Summary action table"
    ),
    agent=advisor_agent,
    tools=[finance_rag_tool],
    callback=advice_callback,  
)