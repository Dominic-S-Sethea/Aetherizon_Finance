"""
Finance Dashboard UI: Renders financial KPIs, insights, and data in a black/red Streamlit theme.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Dict, Any, List


def render_finance_dashboard(df: pd.DataFrame, kpis: Dict[str, Any], insights: List[Dict[str, Any]]):
    """
    Renders the main Streamlit dashboard for Aetherizon Finance.

    Args:
        df: Clean DataFrame matching FINANCE_CANONICAL_SCHEMA.
        kpis: Dictionary of computed KPIs.
        insights: List of generated insights.
    """
    # Note: st.set_page_config() is now handled in main.py as the first command.
    # Apply black and red theme using Streamlit's theme config is done in main.py
    # This function focuses only on rendering the dashboard content.

    # Inject custom CSS for the black and red theme
    # This is placed *after* any potential st.set_page_config call in main.py
    st.markdown("""
    <style>
    :root {
        --bg-color: #000000;
        --text-color: #ffffff;
        --highlight-color: #ff4d4d;
    }
    .stApp {
        background-color: #000000;
        color: #ffffff;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #ff4d4d !important;
    }
    .stMetric {
        background-color: #1a1a1a;
        border-radius: 5px;
        padding: 10px;
        border: 1px solid #333333;
    }
    .critical { color: #ff4d4d; font-weight: bold; }
    .warning { color: #ffaa00; font-weight: bold; }
    .info { color: #ffffff; }
    </style>
    """, unsafe_allow_html=True)

    st.title("Aetherizon Finance Dashboard")

    # --- KPI Summary Cards ---
    st.header("KPI Summary")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Total PnL",
            value=f"{kpis.get('total_pnl', 0.0):.4f}",
            delta_color="normal"
        )
    with col2:
        st.metric(
            label="Win Rate (%)",
            value=f"{kpis.get('win_rate', 0.0):.2f}%",
        )
    with col3:
        st.metric(
            label="Total Fees",
            value=f"{kpis.get('total_fees', 0.0):.4f}",
        )
    with col4:
        st.metric(
            label="Fee Ratio (%)",
            value=f"{kpis.get('fee_ratio', 0.0):.2f}%",
        )

    # --- Insight Alerts ---
    st.header("Insights & Alerts")
    if not insights:
        st.info("No significant insights detected.")
    else:
        for insight in insights:
            severity_class = insight.get("severity", "info")
            message = insight.get("message", "No message")
            # Use markdown with custom CSS classes for coloring
            st.markdown(f'<div class="{severity_class}">{message}</div>', unsafe_allow_html=True)

    # --- Trade Data Preview ---
    st.header("Trade Data Preview (Canonical)")
    # Display only canonical columns, first 20 rows
    canonical_cols = list(df.columns.intersection(list(kpis.get('example_row_keys', df.columns)))) # Fallback to all if example_row_keys not in kpis
    canonical_cols = list(df.columns) # Use all columns from the df which should be canonical
    st.dataframe(df[canonical_cols].head(20), use_container_width=True)

    # --- PnL Over Time Chart ---
    st.header("Cumulative PnL Over Time")
    if 'timestamp' in df.columns and 'pnl_realized' in df.columns and not df.empty:
        df_chart = df.copy()
        df_chart = df_chart.sort_values("timestamp")
        df_chart["cumulative_pnl"] = df_chart["pnl_realized"].cumsum()
        fig_pnl = px.line(
            df_chart,
            x='timestamp',
            y='cumulative_pnl',
            title='Cumulative Realized PnL',
            labels={'cumulative_pnl': 'Cumulative PnL', 'timestamp': 'Time'},
        )
        fig_pnl.update_traces(line=dict(color='#ff4d4d'))
        fig_pnl.update_layout(
            plot_bgcolor="#000000",
            paper_bgcolor="#000000",
            font_color="#ffffff",
            title_font_color="#ff4d4d"
        )
        st.plotly_chart(fig_pnl, use_container_width=True)
    else:
        st.warning("PnL or Timestamp data not available for charting.")

    # --- Symbol Concentration Chart ---
    st.header("Top Symbols by Trade Count")
    if 'symbol' in df.columns and not df.empty:
        symbol_counts = df['symbol'].value_counts().head(5)
        fig_symbol = px.bar(
            x=symbol_counts.index,
            y=symbol_counts.values,
            title='Trade Count by Symbol (Top 5)',
            labels={'x': 'Symbol', 'y': 'Number of Trades'},
        )
        fig_symbol.update_traces(marker_color='#ff4d4d')
        fig_symbol.update_layout(
            plot_bgcolor="#000000",
            paper_bgcolor="#000000",
            font_color="#ffffff",
            title_font_color="#ff4d4d"
        )
        st.plotly_chart(fig_symbol, use_container_width=True)
    else:
        st.warning("Symbol data not available for charting.")

# Example usage for testing within this file (optional, can be removed or commented out)
# if __name__ == "__main__":
#     import pandas as pd
#     # Example data
#     example_df = pd.DataFrame({
#         "transaction_id": ["1", "2", "3", "4", "5"],
#         "timestamp": pd.to_datetime(["2023-10-27 10:00", "2023-10-27 11:00", "2023-10-27 12:00", "2023-10-27 13:00", "2023-10-27 14:00"]),
#         "symbol": ["BTCUSDT", "ETHUSDT", "BTCUSDT", "SOLUSDT", "ETHUSDT"],
#         "side": ["BUY", "SELL", "BUY", "SELL", "BUY"],
#         "quantity": [0.1, 0.5, 0.05, 10.0, 0.2],
#         "price": [30000, 1500, 31000, 50, 1550],
#         "fee_amount": [0.001, 0.002, 0.0005, 0.01, 0.003],
#         "fee_currency": ["BTC", "USDT", "BTC", "USDT", "ETH"],
#         "pnl_realized": [100.0, -50.0, 200.0, -30.0, 10.0],
#         "account": ["test_acc", "test_acc", "test_acc", "test_acc", "test_acc"]
#     })
#     example_kpis = {
#         "total_pnl": 230.0, "win_rate": 60.0, "total_fees": 0.0165, "fee_ratio": 0.05, "top_symbol_concentration": {"BTCUSDT": 40.0, "ETHUSDT": 40.0}, "avg_trade_pnl": 46.0, "max_drawdown": -10.0, "trade_count": 5, "start_time": example_df["timestamp"].min(), "end_time": example_df["timestamp"].max()
#     }
#     example_insights = [
#         {"insight_type": "low_win_rate", "severity": "warning", "context": {"win_rate": 44.0}, "message": "Win rate is low: 44.0%."}
#     ]
#     render_finance_dashboard(example_df, example_kpis, example_insights)