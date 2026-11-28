import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def show(transactions, amounts, RETAIL, INSTITUTIONAL):
    st.markdown("## Historical Trends")

    col_l, col_r = st.columns([2, 1])
    with col_l:
        category = st.selectbox("Payment Method", RETAIL + INSTITUTIONAL)
    with col_r:
        metric = st.radio("Metric", ["Transactions", "Amount (NPR M)", "Avg. Value (NPR)"], horizontal=True)

    if metric == "Transactions":
        source = transactions[transactions["category"] == category].copy()
        y_col, y_label = "value", "Number of Transactions"
    elif metric == "Amount (NPR M)":
        source = amounts[amounts["category"] == category].copy()
        y_col, y_label = "value", "Amount (NPR Millions)"
    else:
        source = pd.merge(
            transactions[transactions["category"] == category],
            amounts[amounts["category"] == category],
            on=["category", "fiscal_year", "month", "month_order", "month_label"],
            suffixes=("_txn", "_amt"),
        )
        source["avg_val"] = (source["value_amt"] / source["value_txn"] * 1e6).round(2)
        y_col, y_label = "avg_val", "Avg. Transaction Value (NPR)"

    source["period"] = source["month"] + "\n" + source["fiscal_year"].str.replace("FY ", "")

    # Timeline
    st.markdown("#### Monthly Timeline")
    fig = px.area(source, x="period", y=y_col, labels={y_col: y_label, "period": ""})
    fig.update_layout(height=380, xaxis_tickangle=-45, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # Annual summary + growth
    st.markdown("#### Annual Summary")
    agg_func = "mean" if metric == "Avg. Value (NPR)" else "sum"
    annual = source.groupby("fiscal_year")[y_col].agg(agg_func).reset_index(name="annual")
    annual["growth_pct"] = annual["annual"].pct_change() * 100

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(annual, x="fiscal_year", y="annual", labels={"annual": y_label, "fiscal_year": ""})
        fig.update_layout(height=350, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        growth = annual.dropna(subset=["growth_pct"])
        colors = ["#22c55e" if v >= 0 else "#ef4444" for v in growth["growth_pct"]]
        fig = go.Figure(go.Bar(
            x=growth["fiscal_year"], y=growth["growth_pct"],
            marker_color=colors,
            text=[f"{v:+.1f}%" for v in growth["growth_pct"]],
            textposition="outside",
        ))
        fig.update_layout(title="Year-over-Year Growth", yaxis_title="Growth (%)", height=350)
        st.plotly_chart(fig, use_container_width=True)

    # Stats table
    with st.expander("Detailed Statistics"):
        if metric == "Avg. Value (NPR)":
            stats = source.groupby("fiscal_year")[y_col].agg(["mean", "min", "max"]).reset_index()
            stats.columns = ["Fiscal Year", "Annual Average", "Min Month", "Max Month"]
            fmt_dict = {c: "Rs {:,.0f}" for c in stats.columns[1:]}
        else:
            stats = source.groupby("fiscal_year")[y_col].agg(["sum", "mean", "min", "max"]).reset_index()
            stats.columns = ["Fiscal Year", "Annual Total", "Monthly Avg", "Min Month", "Max Month"]
            fmt_dict = {c: "{:,.0f}" for c in stats.columns[1:]}
        st.dataframe(stats.style.format(fmt_dict), use_container_width=True)
