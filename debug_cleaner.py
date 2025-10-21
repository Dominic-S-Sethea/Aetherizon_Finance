# debug_cleaner.py
import sys
sys.path.append('.')

import pandas as pd
from finance.cleaner import FinanceCleaner

# Load the sample data
df = pd.read_csv("examples/sample_finance_export.csv")

print("Raw DataFrame columns:", df.columns.tolist())
print("Raw DataFrame head:\n", df.head())
print("\n--- Running FinanceCleaner ---\n")

# Initialize and run the cleaner
cleaner = FinanceCleaner()
cleaned_df = cleaner.clean(df)

print("Cleaned DataFrame columns:", cleaned_df.columns.tolist())
print("Cleaned DataFrame dtypes:\n", cleaned_df.dtypes)
print("Cleaned DataFrame head:\n", cleaned_df.head())
print("\nCleaned DataFrame info:\n", cleaned_df.info())

# Check specific problematic columns
print("\n--- Specific Column Checks ---")
print("transaction_id:", cleaned_df['transaction_id'].tolist())
print("symbol:", cleaned_df['symbol'].tolist())
print("account:", cleaned_df['account'].tolist())
print("quantity:", cleaned_df['quantity'].tolist())
print("price:", cleaned_df['price'].tolist())
print("fee_amount:", cleaned_df['fee_amount'].tolist())
print("timestamp:", cleaned_df['timestamp'].tolist())
print("side:", cleaned_df['side'].tolist())
print("pnl_realized:", cleaned_df['pnl_realized'].tolist())