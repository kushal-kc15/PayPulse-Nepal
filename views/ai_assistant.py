import os
import streamlit as st


def show(transactions, amounts, access):
    st.markdown("## AI Research Assistant")

    @st.cache_data
    def build_data_summary(_transactions, _amounts, _access):
        lines = ["NEPAL DIGITAL PAYMENT DATA SUMMARY (Source: Nepal Rastra Bank)\n"]

        lines.append("ANNUAL TRANSACTION COUNTS:")
        annual_t = _transactions.groupby(["fiscal_year", "category"])["value"].sum().reset_index()
        for fy in sorted(annual_t["fiscal_year"].unique()):
            lines.append(f"\n{fy}:")
            fy_data = annual_t[annual_t["fiscal_year"] == fy].sort_values("value", ascending=False)
            for _, row in fy_data.iterrows():
                lines.append(f"  {row['category']}: {row['value']:,.0f}")

        lines.append("\n\nANNUAL TRANSACTION AMOUNTS (NPR Millions):")
        annual_a = _amounts.groupby(["fiscal_year", "category"])["value"].sum().reset_index()
        for fy in sorted(annual_a["fiscal_year"].unique()):
            lines.append(f"\n{fy}:")
            fy_data = annual_a[annual_a["fiscal_year"] == fy].sort_values("value", ascending=False)
            for _, row in fy_data.iterrows():
                lines.append(f"  {row['category']}: NPR {row['value']:,.0f} million")

        latest_period = _access.sort_values(["fiscal_year", "month_order"]).iloc[-1]
        latest_acc = _access[
            (_access["fiscal_year"] == latest_period["fiscal_year"]) &
            (_access["month_order"] == latest_period["month_order"])
        ]
        lines.append(f"\n\nLATEST ADOPTION ({latest_period['fiscal_year']} {latest_period['month']}):")
        for _, row in latest_acc.sort_values("value", ascending=False).iterrows():
            lines.append(f"  {row['category']}: {row['value']:,.0f}")

        lines.append("\n\nNOTE: Nepal uses Bikram Sambat calendar. FY runs Saun (Jul/Aug) to Asar (Jun/Jul).")
        lines.append("Payment categories: Mobile Banking, Internet Banking, QR-Based Payments, Wallet, ConnectIPS, Debit Cards, Credit Cards, POS, E-Commerce, ATM, Prepaid Cards, Branchless Banking, RTGS, ECC, IPS, etc.")
        return "\n".join(lines)

    data_summary = build_data_summary(transactions, amounts, access)

    SUGGESTIONS = [
        "Which payment method has the most transactions?",
        "How has mobile banking grown over the years?",
        "Compare QR payments vs wallet transactions",
        "What does the latest month's data look like?",
    ]

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Show suggestion buttons when chat is empty
    prompt = None
    if not st.session_state.chat_history:
        st.markdown("Ask me anything about Nepal's digital payment data.")
        cols = st.columns(2)
        for i, suggestion in enumerate(SUGGESTIONS):
            if cols[i % 2].button(suggestion, key=f"sug_{i}", use_container_width=True):
                prompt = suggestion

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    typed = st.chat_input("Ask about Nepal's digital payments...")
    if typed:
        prompt = typed

    if prompt:
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    import boto3

                    def get_secret(key, default=None):
                        try:
                            return st.secrets[key]
                        except (KeyError, FileNotFoundError):
                            return os.getenv(key, default)

                    @st.cache_resource
                    def get_bedrock_client():
                        return boto3.client(
                            "bedrock-runtime",
                            region_name=get_secret("AWS_DEFAULT_REGION", "us-east-1"),
                            aws_access_key_id=get_secret("AWS_ACCESS_KEY_ID"),
                            aws_secret_access_key=get_secret("AWS_SECRET_ACCESS_KEY"),
                        )

                    bedrock = get_bedrock_client()

                    system_prompt = (
                        "You are PayPulse AI, a data assistant for Nepal's digital payment statistics.\n\n"
                        "RULES:\n"
                        "- ONLY use the data provided below. Never add outside knowledge or assumptions.\n"
                        "- Keep answers short and clear. Use bullet points for comparisons.\n"
                        "- Always include specific numbers from the data.\n"
                        "- Use simple language. No jargon or technical finance terms.\n"
                        "- If the question is not answerable from the data, say: 'This is not covered in the available NRB data.'\n"
                        "- Do not speculate about reasons, causes, or future trends.\n"
                        "- Format large numbers clearly (e.g. 12.5 million, not 12,500,000).\n\n"
                        "FORMAT your answers using markdown:\n"
                        "- Use **bold** for key numbers and payment method names.\n"
                        "- Use bullet points (- ) for lists.\n"
                        "- Use ### for section headings if comparing multiple things.\n"
                        "- Add a one-line summary at the top in bold before the details.\n"
                        "- End with a single line starting with 'Source:' crediting NRB.\n\n"
                        "DATA:\n" + data_summary
                    )

                    messages = []
                    for msg in st.session_state.chat_history:
                        messages.append({"role": msg["role"], "content": msg["content"]})

                    response = bedrock.converse(
                        modelId="us.anthropic.claude-haiku-4-5-20251001-v1:0",
                        system=[{"text": system_prompt}],
                        messages=[{"role": m["role"], "content": [{"text": m["content"]}]} for m in messages],
                        inferenceConfig={"maxTokens": 1024},
                    )

                    reply = response["output"]["message"]["content"][0]["text"]
                except Exception as e:
                    reply = f"Error: {e}"

            st.markdown(reply)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()
