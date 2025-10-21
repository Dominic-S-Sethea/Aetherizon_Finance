"""
FinanceKPIEngine: Computes standardized financial KPIs from canonical trade data.
"""
import pandas as pd
from typing import Dict, Any, List

class FinanceKPIEngine:
    """
    Computes key financial performance indicators from a DataFrame
    conforming to the FINANCE_CANONICAL_SCHEMA.
    All calculations are vectorized for performance.
    """
    def compute_kpis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates a set of standard financial KPIs from the input DataFrame.

        Args:
            df: A pandas DataFrame matching FINANCE_CANONICAL_SCHEMA.

        Returns:
            A dictionary containing the computed KPIs.
        """
        kpis: Dict[str, Any] = {}

        if df.empty:
            # Return default KPIs for an empty DataFrame
            return {
                "total_pnl": 0.0,
                "win_rate": 0.0,
                "total_fees": 0.0,
                "fee_ratio": 0.0,
                "top_symbol_concentration": {},
                "avg_trade_pnl": 0.0,
                "max_drawdown": 0.0,
                "trade_count": 0,
                "start_time": pd.NaT,
                "end_time": pd.NaT
            }

        # --- Basic Calculations ---
        # Ensure numeric columns are correctly typed for calculations
        df["pnl_realized"] = pd.to_numeric(df["pnl_realized"], errors='coerce').fillna(0.0)
        df["fee_amount"] = pd.to_numeric(df["fee_amount"], errors='coerce').fillna(0.0)
        df["quantity"] = pd.to_numeric(df["quantity"], errors='coerce').fillna(0.0)
        df["price"] = pd.to_numeric(df["price"], errors='coerce').fillna(0.0)

        total_pnl = df["pnl_realized"].sum()
        total_fees = df["fee_amount"].sum()
        trade_count = len(df)
        start_time = df["timestamp"].min()
        end_time = df["timestamp"].max()

        # --- Win Rate ---
        winning_trades = df[df["pnl_realized"] > 0]
        win_count = len(winning_trades)
        win_rate = (win_count / trade_count) * 100.0 if trade_count > 0 else 0.0

        # --- Fee Ratio ---
        gross_volume = (df["price"] * df["quantity"]).abs().sum()
        fee_ratio = (total_fees / gross_volume) * 100.0 if gross_volume != 0 else 0.0

        # --- Top Symbol Concentration ---
        symbol_counts = df["symbol"].value_counts()
        total_symbols = symbol_counts.sum()
        top_3_symbol_counts = symbol_counts.head(3)
        top_symbol_concentration = {}
        for symbol, count in top_3_symbol_counts.items():
            percentage = (count / total_symbols) * 100.0
            top_symbol_concentration[symbol] = round(percentage, 2)

        # --- Average Trade PnL ---
        avg_trade_pnl = df["pnl_realized"].mean()

        # --- Max Drawdown (Approximation using cumulative PnL) ---
        # Note: This is a simplified calculation. A true drawdown looks for peak-to-trough.
        # Sorting by timestamp is ideal but not strictly required for a cumulative sum if data is generally ordered.
        cumulative_pnl = df["pnl_realized"].cumsum()
        running_max = cumulative_pnl.expanding(min_periods=1).max()
        drawdowns = cumulative_pnl - running_max
        max_drawdown = drawdowns.min() # This will be a negative number or zero, representing the drop from peak

        kpis.update({
            "total_pnl": round(float(total_pnl), 6),
            "win_rate": round(win_rate, 2),
            "total_fees": round(float(total_fees), 6),
            "fee_ratio": round(fee_ratio, 4), # e.g., 0.1234%
            "top_symbol_concentration": top_symbol_concentration,
            "avg_trade_pnl": round(float(avg_trade_pnl), 6),
            "max_drawdown": round(float(max_drawdown), 6), # Negative value indicates drawdown
            "trade_count": int(trade_count),
            "start_time": start_time,
            "end_time": end_time
        })

        return kpis

# Example usage (optional, can be removed or commented out):
# if __name__ == "__main__":
#     import pandas as pd
#     from finance.schema import FINANCE_CANONICAL_SCHEMA
#     # Example DataFrame creation (replace with actual data loading/cleaning)
#     example_data = {
#         "transaction_id": ["1", "2", "3", "4"],
#         "timestamp": pd.to_datetime(["2023-10-27 10:00", "2023-10-27 11:00", "2023-10-27 12:00", "2023-10-27 13:00"]),
#         "symbol": ["BTCUSDT", "ETHUSDT", "BTCUSDT", "SOLUSDT"],
#         "side": ["BUY", "SELL", "BUY", "SELL"],
#         "quantity": [0.1, 0.5, 0.05, 10.0],
#         "price": [30000, 1500, 31000, 50],
#         "fee_amount": [0.001, 0.002, 0.0005, 0.01],
#         "fee_currency": ["BTC", "USDT", "BTC", "USDT"],
#         "pnl_realized": [100.0, -50.0, 200.0, -30.0],
#         "account": ["test_acc", "test_acc", "test_acc", "test_acc"]
#     }
#     df_example = pd.DataFrame(example_data)
#     engine = FinanceKPIEngine()
#     results = engine.compute_kpis(df_example)
#     print("Computed KPIs:")
#     for key, value in results.items():
#         print(f"  {key}: {value}")