"""
FinanceInsightEngine: Generates actionable financial insights from trade data and KPIs.
"""
import pandas as pd
from typing import Dict, Any, List

class FinanceInsightEngine:
    """
    Analyzes financial data and KPIs to generate actionable business insights.
    Uses configurable thresholds and vectorized operations to identify risks and opportunities.
    """
    def generate_insights(self, df: pd.DataFrame, kpis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generates a list of insights based on the provided DataFrame and computed KPIs.

        Args:
            df: A pandas DataFrame matching FINANCE_CANONICAL_SCHEMA.
            kpis: A dictionary of KPIs computed by FinanceKPIEngine.

        Returns:
            A list of dictionaries, where each dictionary represents an insight.
        """
        insights = []

        if df.empty:
            return insights

        # Ensure numeric values in KPIs are floats for comparison
        total_pnl = float(kpis.get("total_pnl", 0.0))
        win_rate = float(kpis.get("win_rate", 0.0))
        fee_ratio = float(kpis.get("fee_ratio", 0.0))
        top_symbol_concentration = kpis.get("top_symbol_concentration", {})
        avg_trade_pnl = float(kpis.get("avg_trade_pnl", 0.0))
        trade_count = int(kpis.get("trade_count", 0))
        pnl_realized_series = pd.to_numeric(df["pnl_realized"], errors='coerce').dropna()

        # 1. High Fee Alert
        if fee_ratio > 1.0: # 1%
            severity = "critical" if fee_ratio > 2.0 else "warning"
            message = f"Fee ratio is high: {fee_ratio:.2f}% of gross volume."
            insights.append({
                "insight_type": "high_fees",
                "severity": severity,
                "context": {"fee_ratio": fee_ratio},
                "message": message
            })

        # 2. Low Win Rate
        if win_rate < 45.0: # 45%
            severity = "critical" if win_rate < 40.0 else "warning"
            message = f"Win rate is low: {win_rate:.2f}%."
            insights.append({
                "insight_type": "low_win_rate",
                "severity": severity,
                "context": {"win_rate": win_rate},
                "message": message
            })

        # 3. Concentration Risk
        for symbol, share in top_symbol_concentration.items():
            if share > 60.0: # 60%
                message = f"High concentration risk: {symbol} accounts for {share:.2f}% of trades."
                insights.append({
                    "insight_type": "concentration_risk",
                    "severity": "warning",
                    "context": {"symbol": symbol, "share": share},
                    "message": message
                })
                break # Only report the first symbol over the threshold

        # 4. PnL Volatility Spike (approximate)
        if len(pnl_realized_series) > 1:
            std_pnl = pnl_realized_series.std()
            mean_abs_pnl = pnl_realized_series.abs().mean()
            # Using mean absolute deviation as a simple baseline for 'normal' volatility
            if std_pnl > 0 and mean_abs_pnl > 0 and (std_pnl / mean_abs_pnl) > 2.0:
                message = "PnL volatility is significantly higher than average."
                insights.append({
                    "insight_type": "pnl_volatility_spike",
                    "severity": "info",
                    "context": {"std_dev_pnl": std_pnl, "mean_abs_pnl": mean_abs_pnl},
                    "message": message
                })

        # 5. Negative Total PnL (with sufficient data)
        if total_pnl < 0 and trade_count > 10:
            message = f"Total realized PnL is negative: {total_pnl:.2f}."
            insights.append({
                "insight_type": "negative_pnl",
                "severity": "warning",
                "context": {"total_pnl": total_pnl, "trade_count": trade_count},
                "message": message
            })

        return insights

# Example usage (optional, can be removed or commented out):
# if __name__ == "__main__":
#     import json
#     # Example usage would require a df and kpis from previous steps
#     # df_example = ...
#     # kpis_example = FinanceKPIEngine().compute_kpis(df_example)
#     # engine = FinanceInsightEngine()
#     # insights = engine.generate_insights(df_example, kpis_example)
#     # print("Generated Insights:")
#     # print(json.dumps(insights, indent=2))