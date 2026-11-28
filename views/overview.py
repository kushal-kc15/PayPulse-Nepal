import streamlit as st
import plotly.express as px


def show(transactions, amounts, access, RETAIL, fmt, pct_change, get_month_data):
    st.markdown("## Payment Overview")

    latest_t = get_month_data(transactions, -1)
    prev_t = get_month_data(transactions, -2)
    latest_a = get_month_data(amounts, -1)
    prev_a = get_month_data(amounts, -2)

    retail_t = latest_t[latest_t["category"].isin(RETAIL)]
    retail_a = latest_a[latest_a["category"].isin(RETAIL)]
    total_txns = retail_t["value"].sum()
    total_amt = retail_a["value"].sum()
    prev_txns = prev_t[prev_t["category"].isin(RETAIL)]["value"].sum()
    prev_amt = prev_a[prev_a["category"].isin(RETAIL)]["value"].sum()

    st.caption(f"Latest: {latest_t['month_label'].iloc[0]}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monthly Transactions", fmt(total_txns), delta=pct_change(total_txns, prev_txns))
    c2.metric("Monthly Volume (NPR)", fmt(total_amt * 1e6, "Rs "), delta=pct_change(total_amt, prev_amt))
    c3.metric("Top Method", retail_t.loc[retail_t["value"].idxmax(), "category"])
    c4.metric("Active Methods", retail_t[retail_t["value"] > 0]["category"].nunique())

    st.markdown("---")

    # Top payment methods
    st.markdown("#### Top Retail Payment Methods")
    st.caption("By transaction count — latest month")
    top = retail_t.nlargest(8, "value")[["category", "value"]].sort_values("value", ascending=True)
    fig = px.bar(top, x="value", y="category", orientation="h",
                 color="category", labels={"value": "Transactions", "category": ""})
    fig.update_layout(showlegend=False, height=350, margin=dict(l=20, r=20, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Monthly trend (last 2 fiscal years)
    st.markdown("#### Monthly Digital Payment Trend")
    recent_fys = sorted(transactions["fiscal_year"].unique())[-2:]
    recent = transactions[transactions["fiscal_year"].isin(recent_fys) & transactions["category"].isin(RETAIL)]
    monthly = recent.groupby(["fiscal_year", "month", "month_order", "month_label"])["value"].sum().reset_index()
    monthly = monthly.sort_values(["fiscal_year", "month_order"])
    fig = px.line(monthly, x="month_label", y="value", color="fiscal_year", markers=True,
                  labels={"value": "Total Transactions", "month_label": "", "fiscal_year": "Fiscal Year"})
    fig.update_layout(height=380, xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Adoption metrics
    st.markdown("#### Digital Payment Adoption")
    st.caption("User base at latest available month")
    latest_acc = get_month_data(access, -1)
    prev_acc = get_month_data(access, -2)
    infra_items = ["Wallet Users", "Mobile Banking Customers", "Internet Banking Customers", "Debit Cards", "Credit Cards"]
    icons = ["🪪", "📱", "🌐", "💳", "💳"]
    cols = st.columns(len(infra_items))
    for col, cat, icon in zip(cols, infra_items, icons):
        val = latest_acc.loc[latest_acc["category"] == cat, "value"].iloc[0] if cat in latest_acc["category"].values else 0
        prev = prev_acc.loc[prev_acc["category"] == cat, "value"].iloc[0] if cat in prev_acc["category"].values else 0
        col.metric(f"{icon} {cat}", fmt(val), delta=pct_change(val, prev))
