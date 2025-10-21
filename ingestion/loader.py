"""
Raw data ingestion layer for Aetherizon Finance.
Loads CSV and Excel files, preserving original structure for the cleaner.
"""
import pandas as pd
import os
from typing import Union


def load_file(file_path: str) -> pd.DataFrame:
    """
    Loads a financial data file (CSV or Excel) into a raw pandas DataFrame.

    This function acts as the initial ingestion layer, preserving the original
    column names and data types as closely as possible. It handles common
    encoding issues and file format variations before the data is passed
    to the FinanceCleaner for standardization.

    Args:
        file_path: Path to the input file (e.g., 'data/trades.csv').

    Returns:
        A pandas DataFrame containing the raw data from the file.

    Raises:
        ValueError: If the file extension is not supported.
        FileNotFoundError: If the specified file does not exist.
        pd.errors.EmptyDataError: If the file is empty.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    _, file_extension = os.path.splitext(file_path.lower())

    if file_extension == '.csv':
        # Attempt to read CSV with utf-8 first
        encodings_to_try = ['utf-8', 'latin-1', 'cp1252']
        last_exception = None
        for encoding in encodings_to_try:
            try:
                df = pd.read_csv(file_path, encoding=encoding, on_bad_lines='skip')
                return df
            except UnicodeDecodeError as e:
                last_exception = e
                continue
            except Exception as e:
                # For other potential CSV reading errors, raise them
                raise e
        # If all encodings failed due to UnicodeDecodeError
        if last_exception:
             raise last_exception

    elif file_extension in ['.xlsx', '.xls']:
        # Read the first sheet of an Excel file
        df = pd.read_excel(file_path, sheet_name=0, engine='openpyxl' if file_extension == '.xlsx' else 'xlrd')
        return df

    else:
        raise ValueError(f"Unsupported file type: {file_extension}. Supported types are .csv, .xlsx, .xls")


# Example usage (optional, can be removed or commented out):
# if __name__ == "__main__":
#     import sys
#     if len(sys.argv) != 2:
#         print("Usage: python loader.py <path_to_file>")
#         sys.exit(1)
#     filepath = sys.argv[1]
#     try:
#         raw_df = load_file(filepath)
#         print("Loaded DataFrame:")
#         print(raw_df.head())
#         print("\nColumns:")
#         print(raw_df.columns.tolist())
#     except Exception as e:
#         print(f"Error loading file: {e}")