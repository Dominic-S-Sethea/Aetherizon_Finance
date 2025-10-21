# Aetherizon Finance - Entry Point
import streamlit as st
from ingestion.loader import load_file
from finance.cleaner import FinanceCleaner
from finance.kpis import FinanceKPIEngine
from finance.insights import FinanceInsightEngine
from ui.dashboard import render_finance_dashboard
import traceback

# Set Streamlit page config
st.set_page_config(
    page_title="Aetherizon Finance",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="auto",
)

# Inject custom CSS for the black and red theme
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

st.title("Aetherizon Finance — Trading Intelligence")

# File uploader
uploaded_file = st.file_uploader(
    "Upload a Financial Export (CSV or Excel)", type=["csv", "xlsx", "xls"]
)

if uploaded_file is not None:
    try:
        # 1. Load Raw Data
        # Streamlit UploadedFile needs to be saved temporarily or read as bytes
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            temp_path = tmp_file.name

        raw_df = load_file(temp_path)
        # Clean up the temporary file after loading
        os.unlink(temp_path)

        # 2. Clean Data
        cleaner = FinanceCleaner()
        clean_df = cleaner.clean(raw_df)

        # 3. Compute KPIs
        kpi_engine = FinanceKPIEngine()
        kpis = kpi_engine.compute_kpis(clean_df)

        # 4. Generate Insights
        insight_engine = FinanceInsightEngine()
        insights = insight_engine.generate_insights(clean_df, kpis)

        # 5. Render Dashboard
        render_finance_dashboard(clean_df, kpis, insights)

    except Exception as e:
        st.error(f"Failed to process file: {e}")
        st.error(f"Traceback: {traceback.format_exc()}")
        # Optional: Add more specific error messages based on common issues

else:
    st.info("Upload a trade export (e.g., Binance CSV) to begin.")