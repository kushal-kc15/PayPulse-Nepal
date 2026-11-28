import streamlit as st
import plotly.express as px


def show(transactions, amounts, RETAIL, INSTITUTIONAL):
    st.markdown("## Compare Payment Methods")
    st.caption("Pick two or more methods to see how they stack up")

    all_methods = RETAIL + INSTITUTIONAL
    c1, c2 = st.columns(2)
    with c1:
        method_a = st.selectbox("Method A", all_methods, index=0, key="cmp_a")
    with c2:
        method_b = st.selectbox("Method B", all_methods, index=2, key="cmp_b")

    extra = st.multiselect("Add more methods (optional)", [m for m in all_methods if m not in [method_a, method_b]])
    selected = list(dict.fromkeys([method_a, method_b] + extra))

    st.markdown("---")

    # Transaction count comparison
    st.markdown("#### How many transactions?")
    t_agg = transactions[transactions["category"].isin(selected)].groupby(["fiscal_year", "category"])["value"].sum().reset_index()
    fig = px.bar(t_agg, x="fiscal_year", y="value", color="category", barmode="group",
                 labels={"value": "Number of Transactions", "fiscal_year": "", "category": ""})
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Amount comparison
    st.markdown("#### How much money moved?")
    a_agg = amounts[amounts["category"].isin(selected)].groupby(["fiscal_year", "category"])["value"].sum().reset_index()
    fig = px.bar(a_agg, x="fiscal_year", y="value", color="category", barmode="group",
                 labels={"value": "Amount (NPR Millions)", "fiscal_year": "", "category": ""})
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    # Market share donut
    st.markdown("#### Market share in latest year")
    latest_fy = sorted(transactions["fiscal_year"].unique())[-1]
    share = transactions[(transactions["fiscal_year"] == latest_fy) & (transactions["category"].isin(selected))]
    share = share.groupby("category")["value"].sum().reset_index()
    fig = px.pie(share, values="value", names="category", hole=0.4)
    fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    # Quick stats
    with st.expander("View numbers"):
        combined = t_agg.rename(columns={"value": "Transactions"}).merge(
            a_agg.rename(columns={"value": "Amount (NPR M)"}),
            on=["fiscal_year", "category"],
        )
        st.dataframe(combined.style.format({"Transactions": "{:,.0f}", "Amount (NPR M)": "{:,.0f}"}),
                     use_container_width=True)
