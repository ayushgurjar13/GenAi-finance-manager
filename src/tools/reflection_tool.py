from crewai.tools import tool

@tool
def reflection_tool(original_input: str, proposed_category: str) -> str:
    """Review and correct misclassified expenses."""
    common_categories = ["Food", "Shopping", "Income", "Entertainment", "Utilities", "Transport", "Health", "Rent", "Investments", "Groceries", "Bills"]
    if proposed_category in common_categories:
        return f"Category '{proposed_category}' is valid."
    else:
        return f"Warning: '{proposed_category}' is unusual. Suggest: 'Shopping' or 'Food'."