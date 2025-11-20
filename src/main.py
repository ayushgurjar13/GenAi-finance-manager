import click
import pandas as pd
import os
from pathlib import Path
from src.crew import run_crew_with_a2a_protocol

@click.command()
@click.option('--file', default='data/transactions.csv', help='Path to transactions CSV')
def run_finance_manager(file):
    # Resolve absolute path
    project_root = Path(__file__).parent.parent
    csv_path = project_root / file
    
    if not csv_path.exists():
        raise FileNotFoundError(f"Transaction file not found: {csv_path}")
    
    df = pd.read_csv(csv_path)
    transactions_str = df.to_string(index=False)

    # Run crew with A2A protocol enabled
    result = run_crew_with_a2a_protocol(transactions_str)
    
    crew_output = result.get('crew_result', 'No result')

    report_path = project_root / "finance_report.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# AI Personal Finance Report\n\n")
        f.write("## A2A Protocol Status\n\n")
        f.write(f"- A2A Enabled: {result.get('a2a_enabled', False)}\n")
        f.write(f"- Duration: {result.get('duration', 0):.2f}s\n")
        f.write(f"- Status: {result.get('status', 'unknown')}\n\n")
        f.write("## Analysis Results\n\n")
        f.write(str(crew_output))

    print(f"\n✅ Report saved to {report_path}")

if __name__ == "__main__":
    run_finance_manager()