import streamlit as st


def show(transactions, amounts, access):
    st.markdown("## Data Documentation")
    st.markdown("""
    ### Source
    All data is sourced from **Nepal Rastra Bank (NRB)**, the central bank of Nepal.
    The Payment Systems Department publishes monthly payment system indicators
    covering all licensed payment methods in the country.

    - **URL:** [NRB Payment Systems Indicators](https://www.nrb.org.np/category/indicators/?department=psd)
    - **File:** Historical Data Compilation (XLSX)
    - **Coverage:** FY 2077/78 to FY 2083/84 (75 months)
    - **Last updated:** 2083 Asoj (Sep/Oct 2026)

    ### Data Sections
    | Section | Description | Unit |
    |---|---|---|
    | Access | Payment infrastructure & user counts | Count |
    | Transactions | Monthly transaction numbers | Number of transactions |
    | Amounts | Monthly transaction values | NPR Millions |

    ### Calendar
    Nepal uses the Bikram Sambat calendar. Each Nepali month's approximate
    Gregorian equivalent is shown in parentheses throughout the dashboard.

    A Nepali fiscal year runs from Saun (Jul/Aug) to Asar (Jun/Jul).

    ### Payment Method Categories
    **Retail:** Mobile Banking, Internet Banking, QR-Based Payments, Digital Wallets,
    ConnectIPS, Debit/Credit Cards, POS, E-Commerce, ATM, Prepaid Cards,
    Branchless Banking, Faster Payment Systems, Cross Border QR.

    **Institutional:** RTGS (Real Time Gross Settlement), ECC (Electronic Cheque Clearing),
    IPS (Interbank Payment System).
    """)

    st.markdown("---")
    st.markdown("### Browse Raw Data")
    dataset = st.selectbox("Dataset", ["Transactions", "Amounts", "Access"])
    df_map = {"Transactions": transactions, "Amounts": amounts, "Access": access}
    st.dataframe(df_map[dataset].drop(columns=["month_order"]), use_container_width=True, height=400)
