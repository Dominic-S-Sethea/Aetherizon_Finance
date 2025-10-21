# TARGET_FILE: E:\Aetherizon\Aetherizon_Finance\finance\cleaner.py
"""
FinanceCleaner: Adapts messy financial data exports (e.g., Binance CSV) into the canonical Aetherizon Finance schema.
"""

import pandas as pd
import numpy as np
from finance.schema import FINANCE_CANONICAL_SCHEMA
import re
from typing import Dict, Any


class FinanceCleaner:
    """
    Converts raw financial DataFrames into the canonical Aetherizon Finance structure.
    Uses fuzzy matching and vectorized operations for robust cleaning.
    """

    def __init__(self):
        # Define mapping from canonical fields to potential raw column name keywords
        # These keywords should match the *normalized* form after _normalize_column_names
        # e.g., "Trade ID" becomes "trade_id", so keywords should be "trade", "id", "trade_id"
        self.column_mapping_hints = {
            "transaction_id": ["id", "trade_id", "order", "exec_id", "tid", "order_id", "trade", "transaction"],
            "timestamp": ["date", "time", "exec", "created", "dt", "timestamp", "date_utc", "exec_time"],
            "symbol": ["symbol", "pair", "instrument", "ticker", "market", "coin", "coin_pair"],
            "side": ["side", "direction", "type", "action", "buy_sell", "b_s", "buy", "sell"],
            "quantity": ["amount", "qty", "filled", "size", "volume", "quantity_base", "base_asset_amount"],
            "price": ["price", "rate", "avg_price", "exec_price", "value", "price_in_usdt"],
            "fee_amount": ["fee", "commission", "cost", "charge", "fee_paid", "fee_amount"],
            "fee_currency": ["fee", "commission", "cost", "charge", "currency", "fee_currency"], # Often combined with amount
            "pnl_realized": ["pnl", "profit", "gain", "realized", "pnl_realized", "realized_pnl"],
            "account": ["account", "wallet", "source", "platform", "exchange"]
        }

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Cleans a raw financial DataFrame and returns one matching FINANCE_CANONICAL_SCHEMA.
        """
        if df.empty:
            # Return an empty DataFrame with the correct schema and dtypes
            return self._create_empty_canonical_df()

        # 1. Normalize column names for fuzzy matching
        normalized_col_map = self._normalize_column_names(df.columns)
        df_normalized = df.rename(columns=normalized_col_map)

        # 2. Identify and map columns to canonical fields
        canonical_col_map = self._map_to_canonical_columns(normalized_col_map)

        # 3. Create the output DataFrame with canonical structure
        cleaned_df = pd.DataFrame(index=df.index)

        # Apply cleaning logic for each canonical field
        for canon_field, raw_col_name in canonical_col_map.items():
            # Use the normalized column name to look up the series in df_normalized
            # The key in normalized_col_map is the original name, value is the normalized name
            normalized_col_name = normalized_col_map.get(raw_col_name)
            if normalized_col_name and normalized_col_name in df_normalized.columns:
                raw_series = df_normalized[normalized_col_name]
                cleaned_df[canon_field] = self._clean_field(raw_series, canon_field)
            else:
                # Add missing column as NaN with appropriate dtype
                if FINANCE_CANONICAL_SCHEMA[canon_field] == "datetime":
                    cleaned_df[canon_field] = pd.NaT
                elif FINANCE_CANONICAL_SCHEMA[canon_field] == "float":
                    cleaned_df[canon_field] = np.nan
                elif FINANCE_CANONICAL_SCHEMA[canon_field] == "str":
                    cleaned_df[canon_field] = pd.NA

        # 4. Ensure all canonical columns exist and enforce dtypes
        for canon_field, expected_dtype_str in FINANCE_CANONICAL_SCHEMA.items():
            if canon_field not in cleaned_df.columns:
                # Add missing column as NaN with appropriate dtype
                if expected_dtype_str == "datetime":
                    cleaned_df[canon_field] = pd.NaT
                elif expected_dtype_str == "float":
                    cleaned_df[canon_field] = np.nan
                elif expected_dtype_str == "str":
                    cleaned_df[canon_field] = pd.NA
                else: # Default for 'str' or other string types
                    cleaned_df[canon_field] = pd.NA

        # Enforce data types
        for canon_field, expected_dtype_str in FINANCE_CANONICAL_SCHEMA.items():
            if expected_dtype_str == "datetime":
                cleaned_df[canon_field] = pd.to_datetime(cleaned_df[canon_field], errors='coerce', utc=True)
            elif expected_dtype_str == "float":
                cleaned_df[canon_field] = pd.to_numeric(cleaned_df[canon_field], errors='coerce').astype('float64')
            elif expected_dtype_str == "str":
                # Convert to string, handling NaN/NaT/None explicitly to avoid 'nan', 'NaT' strings
                cleaned_df[canon_field] = cleaned_df[canon_field].astype('object').where(cleaned_df[canon_field].notna(), None)
                cleaned_df[canon_field] = cleaned_df[canon_field].apply(lambda x: str(x).strip() if pd.notna(x) else pd.NA).astype('string')

        # Special case: default 'account' if missing or all NaN
        if cleaned_df['account'].isna().all():
            cleaned_df['account'] = "unknown"

        return cleaned_df

    def _create_empty_canonical_df(self):
        """Helper to return an empty DataFrame with the correct schema and dtypes."""
        data = {}
        for field, dtype_str in FINANCE_CANONICAL_SCHEMA.items():
            if dtype_str == "datetime":
                data[field] = pd.Series([], dtype='datetime64[ns, UTC]')
            elif dtype_str == "float":
                data[field] = pd.Series([], dtype='float64')
            elif dtype_str == "str":
                data[field] = pd.Series([], dtype='string')
        return pd.DataFrame(data)


    def _normalize_column_names(self, columns):
        """Normalize column names for easier matching."""
        norm_map = {}
        for col in columns:
            # Convert to lowercase, replace non-alphanumeric with underscores, strip underscores
            # Also handle common separators like parentheses
            normalized = re.sub(r'[^a-z0-9_]', '_', col.lower()).strip('_')
            # Further clean up common patterns like double underscores or trailing/leading underscores from special chars
            normalized = re.sub(r'_+', '_', normalized) # Replace multiple underscores with single
            norm_map[col] = normalized
        return norm_map

    def _map_to_canonical_columns(self, normalized_col_map: Dict[str, str]) -> Dict[str, str]:
        """Maps normalized raw column names to canonical field names using keyword heuristics."""
        reverse_norm_map = {v: k for k, v in normalized_col_map.items()} # {normalized_name: original_name}
        canonical_map = {}

        for canon_field, keywords in self.column_mapping_hints.items():
            mapped_col = None
            for norm_name in reverse_norm_map:
                # Check if any keyword from the list is a substring of the normalized column name
                # Now keywords are also in underscore format, so this should match correctly
                if any(keyword in norm_name for keyword in keywords):
                    mapped_col = reverse_norm_map[norm_name]
                    break
            canonical_map[canon_field] = mapped_col

        # Special handling for fee_amount and fee_currency which might be in the same raw column
        # Prefer explicit mappings if found, otherwise handle combined fee columns later in _clean_field
        if not canonical_map.get("fee_currency"):
             # If no explicit currency column found, look for a fee column that might contain both amount and currency
             fee_col = canonical_map.get("fee_amount")
             if fee_col:
                 canonical_map["fee_currency"] = fee_col # Mark it for special parsing in _clean_field

        return canonical_map


    def _clean_field(self, series: pd.Series, field_name: str) -> pd.Series:
        """Applies field-specific cleaning logic."""
        if field_name == "timestamp":
            # Attempt to parse various formats including epoch
            # First try: direct datetime parsing
            parsed_series = pd.to_datetime(series, errors='coerce', utc=True)
            # If still object type, try numeric conversion (epoch)
            if parsed_series.dtype == 'object':
                try:
                    numeric_timestamps = pd.to_numeric(series, errors='coerce')
                    # Check if the numbers are large enough to be milliseconds (e.g., > 1e12 for year 2001 in ms)
                    if numeric_timestamps.dropna().max() > 1e12: # Likely milliseconds
                        parsed_series = pd.to_datetime(numeric_timestamps, unit='ms', errors='coerce', utc=True)
                    else: # Likely seconds
                        parsed_series = pd.to_datetime(numeric_timestamps, unit='s', errors='coerce', utc=True)
                except (ValueError, TypeError):
                    pass # If all fails, return the coerced datetime from string parsing
            return parsed_series
        elif field_name == "side":
            # Vectorized mapping for side
            side_map = {
                'buy': 'BUY', 'b': 'BUY', 'buying': 'BUY',
                'sell': 'SELL', 's': 'SELL', 'selling': 'SELL',
                'long': 'BUY' # Handle "Long" as "BUY"
            }
            # Convert to string, lowercase, then map
            lower_series = series.astype(str).str.lower()
            mapped_series = lower_series.map(side_map).fillna(pd.NA) # Fills unmapped values with NA
            return mapped_series
        elif field_name == "fee_amount":
            # Assume series might contain combined "amount currency" strings like "0.0001 BTC"
            # This function extracts the numeric amount
            return self._extract_fee_amount(series)
        elif field_name == "fee_currency":
            # This function extracts the currency part
            return self._extract_fee_currency(series)
        elif field_name in ["quantity", "price", "pnl_realized"]:
            # Coerce to numeric, invalid -> NaN
            numeric_series = pd.to_numeric(series, errors='coerce')
            return numeric_series
        elif field_name == "transaction_id":
            # Coerce to string, strip whitespace, handle NaN
            temp_series = series.astype(str).str.strip()
            temp_series = temp_series.where(temp_series != 'nan', pd.NA)
            return temp_series.astype('string')
        elif field_name == "account":
            # Default handling: convert to string, strip, handle NaN
            temp_series = series.astype(str).str.strip()
            temp_series = temp_series.where(temp_series != 'nan', pd.NA)
            return temp_series.astype('string')
        elif field_name in ["symbol"]:
             # Default handling for string fields: convert to string, strip, handle NaN
            temp_series = series.astype(str).str.strip()
            temp_series = temp_series.where(temp_series != 'nan', pd.NA)
            return temp_series.astype('string')
        else: # Default for any other canonical field not explicitly handled
            temp_series = series.astype(str).str.strip()
            temp_series = temp_series.where(temp_series != 'nan', pd.NA)
            return temp_series.astype('string')


    def _extract_fee_amount(self, series: pd.Series) -> pd.Series:
        """
        Extracts numeric fee amount from a series that might contain "amount currency" strings.
        e.g., "0.0001 BTC" -> 0.0001, "1.25 USDT" -> 1.25
        """
        # Use regex to find the first float number in the string
        # \d*\.?\d+ matches integers and floats (e.g., 123, 12.34, .56)
        extracted = series.astype(str).str.extract(r'(\d*\.?\d+)')[0]
        # Convert the extracted string numbers to float
        numeric_extracted = pd.to_numeric(extracted, errors='coerce')
        return numeric_extracted

    def _extract_fee_currency(self, series: pd.Series) -> pd.Series:
        """
        Extracts currency string from a series that might contain "amount currency" strings.
        e.g., "0.0001 BTC" -> "BTC", "1.25 USDT" -> "USDT"
        """
        # Use regex to find the trailing alphabetic characters (currency code)
        # Assumes currency follows the number, e.g., "0.0001 BTC", "1.25 USDT"
        # [a-zA-Z]+ matches one or more letters
        extracted = series.astype(str).str.extract(r'([a-zA-Z]+)$')[0]
        # Convert the extracted currency codes to string dtype, handling NaNs
        result = extracted.where(extracted.notna(), pd.NA).astype('string')
        return result
