import streamlit as st
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

from views import overview, trends, compare, ai_assistant, data_page

load_dotenv()

st.set_page_config(page_title="PayPulse Nepal", page_icon="📊", layout="wide")

st.markdown("""
<style>
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .main .block-container {
        animation: fadeIn 0.3s ease-out;
    }
    section[data-testid="stSidebar"] .stRadio > div {
        gap: 6px;
    }
    section[data-testid="stSidebar"] .stRadio > div > label {
        border-radius: 8px;
        padding: 10px 14px;
        margin: 0;
        font-size: 0.95rem;
    }
    div[data-testid="stStatusWidget"] {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# --- Constants ---
DATA_DIR = Path(__file__).resolve().parent / "data" / "processed"

MONTH_ORDER = [
    "Saun", "Bhadau", "Asoj", "Kartik", "Mangsir", "Push",
    "Magh", "Falgun", "Chaitra", "Baisakh", "Jestha", "Asar",
]

GREG_MAP = {
    "Baisakh": "Apr/May", "Jestha": "May/Jun", "Asar": "Jun/Jul",
    "Saun": "Jul/Aug", "Bhadau": "Aug/Sep", "Asoj": "Sep/Oct",
    "Kartik": "Oct/Nov", "Mangsir": "Nov/Dec", "Push": "Dec/Jan",
    "Magh": "Jan/Feb", "Falgun": "Feb/Mar", "Chaitra": "Mar/Apr",
}

RETAIL = [
    "Mobile Banking", "Internet Banking", "QR-Based Payments", "Wallet",
    "ConnectIPS", "Debit Cards", "Credit Cards", "Point of Sales (POS)",
    "E-Commerce", "ATM-Cash Withdrawal", "Prepaid Cards",
    "Branchless Banking", "Faster Payment Systems",
    "Cross Border QR Acquiring", "Other Retail Payments",
]

INSTITUTIONAL = ["RTGS", "ECC", "IPS"]


# --- Load data ---
@st.cache_data
def load_data():
    dfs = {}
    for name in ["access", "transactions", "amounts"]:
        df = pd.read_csv(DATA_DIR / f"{name}.csv")
        df["month_order"] = df["month"].map({m: i for i, m in enumerate(MONTH_ORDER)})
        df.sort_values(["fiscal_year", "month_order"], inplace=True)
        df["month_label"] = df["month"] + " (" + df["month"].map(GREG_MAP) + ")"
        dfs[name] = df
    return dfs["access"], dfs["transactions"], dfs["amounts"]


access, transactions, amounts = load_data()


# --- Helpers ---
def fmt(n, prefix=""):
    if n is None or pd.isna(n):
        return "N/A"
    for threshold, suffix in [(1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if abs(n) >= threshold:
            return f"{prefix}{n / threshold:.1f}{suffix}"
    return f"{prefix}{n:,.0f}"


def pct_change(current, previous):
    if previous:
        return f"{(current - previous) / previous * 100:+.1f}%"
    return None


def get_month_data(df, offset=-1):
    periods = df[["fiscal_year", "month_order"]].drop_duplicates().sort_values(["fiscal_year", "month_order"])
    if len(periods) < abs(offset):
        return df.iloc[:0]
    row = periods.iloc[offset]
    return df[(df["fiscal_year"] == row["fiscal_year"]) & (df["month_order"] == row["month_order"])]


# --- Sidebar ---
with st.sidebar:
    st.markdown(
        "<div style='text-align:center; padding:0'>"
        "<span style='font-size:1.6rem'>📊</span>"
        " <b style='font-size:1.2rem'>PayPulse Nepal</b>"
        "<p style='font-size:0.75rem; margin:0'>Digital Payment Intelligence</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    page = st.radio("Navigate", ["🏠 Overview", "📈 Trends", "⚖️ Compare", "🤖 AI Assistant", "📋 Data"],
                    label_visibility="collapsed")
    st.markdown("---")
    st.markdown(
        "<div style='padding:0.8rem; border:1px solid rgba(128,128,128,0.2); border-radius:8px; font-size:0.82rem; line-height:1.8'>"
        "📅 &nbsp;75 months of data<br>"
        "📆 &nbsp;FY 2077/78 – 2083/84<br>"
        "🏦 &nbsp;<a href='https://www.nrb.org.np' target='_blank'>Nepal Rastra Bank</a>"
        "</div>",
        unsafe_allow_html=True,
    )


# --- Page routing ---
if page == "🏠 Overview":
    overview.show(transactions, amounts, access, RETAIL, fmt, pct_change, get_month_data)

elif page == "📈 Trends":
    trends.show(transactions, amounts, RETAIL, INSTITUTIONAL)

elif page == "⚖️ Compare":
    compare.show(transactions, amounts, RETAIL, INSTITUTIONAL)

elif page == "🤖 AI Assistant":
    ai_assistant.show(transactions, amounts, access)

elif page == "📋 Data":
    data_page.show(transactions, amounts, access)
