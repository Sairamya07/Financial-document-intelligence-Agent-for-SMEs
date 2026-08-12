import os
import pandas as pd
import openpyxl

def generate_csv_pnl(output_dir: str):
    pnl_data = {
        "Line Item": [
            "Revenue",
            "Cost of Goods Sold",
            "Gross Profit",
            "Operating Expenses",
            "Depreciation",
            "Interest Expense",
            "Tax",
            "Net Profit"
        ],
        "Q1 2026": [120000.0, -40000.0, 80000.0, -50000.0, -5000.0, -1000.0, -4800.0, 19200.0],
        "Q2 2026": [140000.0, -45000.0, 95000.0, -52000.0, -5000.0, -1000.0, -7400.0, 29600.0],
        "Q3 2026": [165000.0, -50000.0, 115000.0, -55000.0, -5000.0, -1000.0, -10800.0, 43200.0],
        "Q4 2026": [210000.0, -65000.0, 145000.0, -60000.0, -5000.0, -1000.0, -15800.0, 63200.0]
    }
    df = pd.DataFrame(pnl_data)
    filepath = os.path.join(output_dir, "pnl_statement_2026.csv")
    df.to_csv(filepath, index=False)
    print(f"Generated CSV P&L: {filepath}")

def generate_xlsx_balance_sheet(output_dir: str):
    filepath = os.path.join(output_dir, "balance_sheet_2026.xlsx")
    writer = pd.ExcelWriter(filepath, engine='openpyxl')
    
    assets_data = {
        "Asset Category": [
            "Cash and Cash Equivalents",
            "Accounts Receivable",
            "Inventory",
            "Current Assets",
            "Fixed Assets",
            "Total Assets"
        ],
        "Value (USD)": [
            85000.0,
            42000.0,
            30000.0,
            157000.0,
            120000.0,
            277000.0
        ]
    }
    df_assets = pd.DataFrame(assets_data)
    df_assets.to_excel(writer, sheet_name="Assets", index=False)
    
    liabilities_data = {
        "Liabilities & Equity Category": [
            "Accounts Payable",
            "Current Liabilities",
            "Long-term Debt",
            "Total Liabilities",
            "Equity",
            "Total Liabilities & Equity"
        ],
        "Value (USD)": [
            25000.0,
            25000.0,
            90000.0,
            115000.0,
            162000.0,
            277000.0
        ]
    }
    df_liabilities = pd.DataFrame(liabilities_data)
    df_liabilities.to_excel(writer, sheet_name="Liabilities & Equity", index=False)
    
    writer.close()
    print(f"Generated XLSX Balance Sheet: {filepath}")

def generate_transactions_csv(output_dir: str):
    tx_data = {
        "Date": [
            "2026-03-01", "2026-03-02", "2026-03-05", "2026-03-10", "2026-03-12",
            "2026-03-15", "2026-03-18", "2026-03-20", "2026-03-22", "2026-03-25"
        ],
        "Vendor": [
            "AWS Cloud Services", "Google Ads Agency", "Office Rent Inc", "Slack Technologies",
            "Figma Pro Subscription", "GitHub Enterprise", "HubSpot CRM", "Stripe Fee Processor",
            "WeWork Spaces", "Upwork Gig Contractors"
        ],
        "Category": [
            "Infrastructure", "Sales & Marketing", "Rent", "SaaS Subscriptions",
            "SaaS Subscriptions", "Infrastructure", "Sales & Marketing", "Operating Expenses",
            "Rent", "Operating Expenses"
        ],
        "Amount": [
            -7200.0, -15000.0, -8500.0, -1200.0, -800.0, -2500.0, -4200.0, -1100.0, -3200.0, -6800.0
        ],
        "Currency": ["USD"] * 10
    }
    df = pd.DataFrame(tx_data)
    filepath = os.path.join(output_dir, "opex_transactions_q1_2026.csv")
    df.to_csv(filepath, index=False)
    print(f"Generated CSV OPEX Transactions: {filepath}")

def main():
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_data")
    os.makedirs(output_dir, exist_ok=True)
    generate_csv_pnl(output_dir)
    generate_xlsx_balance_sheet(output_dir)
    generate_transactions_csv(output_dir)
    print("\nAll mock financial datasets generated successsfully.")

if __name__ == '__main__':
    main()
