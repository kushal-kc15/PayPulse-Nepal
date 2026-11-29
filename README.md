# PayPulse Nepal

**Live Demo:** [paypulse-nepal.streamlit.app](https://paypulse-nepal.streamlit.app/)

A dashboard for analyzing Nepal's digital payment trends using data from Nepal Rastra Bank (NRB).

Built with Streamlit, Pandas, and Plotly. Includes an AI assistant.

## Problem

Nepal's digital payment space has grown rapidly — mobile banking, QR payments, wallets, and other methods have expanded across the country in just a few years. Nepal Rastra Bank (NRB) publishes monthly payment data, but it comes as a raw Excel file with merged cells, Bikram Sambat date headers, and no visual summaries. It's hard to quickly understand what's growing, what's declining, or how methods compare.

PayPulse solves this by turning that raw data into a clean, interactive dashboard where anyone can:
- See the current state of digital payments at a glance
- Track how any payment method has grown over 7 fiscal years
- Compare methods side by side
- Ask questions in plain language and get data-backed answers from an AI assistant

## Features

- **Overview** — Monthly metrics, top payment methods, transaction trends, and adoption stats
- **Trends** — Historical timeline, annual summaries, and year-over-year growth for any payment method
- **Compare** — Side-by-side comparison of payment methods by transactions, amount, and market share
- **AI Assistant** — Ask questions about the data in plain language and get answers backed by real numbers
- **Data** — Documentation about the dataset and a browsable raw data viewer

## Data Source

All data comes from **Nepal Rastra Bank**, the central bank of Nepal.

- **Source:** [NRB Payment Systems Indicators](https://www.nrb.org.np/category/indicators/?department=psd)
- **Coverage:** FY 2077/78 to FY 2083/84 (75 months)
- **Includes:** 18 payment categories (Mobile Banking, QR Payments, Wallets, RTGS, etc.)
- **Calendar:** Nepal uses the Bikram Sambat calendar. Fiscal year runs Saun (Jul/Aug) to Asar (Jun/Jul).

The raw Excel file was cleaned using `scripts/clean_data.py` into 3 structured CSVs:
- `access.csv` — Payment infrastructure and user counts
- `transactions.csv` — Monthly transaction numbers
- `amounts.csv` — Monthly transaction amounts (NPR Millions)

## Project Structure

```
PayPulse/
├── app.py                  # Main app: config, sidebar, data loading, routing
├── views/
│   ├── overview.py         # Overview page
│   ├── trends.py           # Trends page
│   ├── compare.py          # Compare page
│   ├── ai_assistant.py     # AI chat page (AWS Bedrock)
│   └── data_page.py        # Data documentation page
├── scripts/
│   └── clean_data.py       # One-time data cleaning pipeline
├── data/
│   ├── raw/                # Original NRB Excel file
│   └── processed/          # Cleaned CSVs used by the dashboard
├── requirements.txt
└── .env                    # AWS credentials (not committed)
```

## Setup

1. Clone the repo
   ```
   git clone https://github.com/kushal-kc15/PayPulse.git
   cd PayPulse
   ```

2. Install dependencies
   ```
   pip install -r requirements.txt
   ```

3. Set up environment variables (only needed for the AI assistant)
   
   Create a `.env` file in the project root:
   ```
   AWS_ACCESS_KEY_ID=your_key
   AWS_SECRET_ACCESS_KEY=your_secret
   AWS_DEFAULT_REGION=us-east-1
   ```

4. Run the app
   ```
   streamlit run app.py
   ```

## Tech Stack

- **Streamlit** — Web dashboard framework
- **Pandas** — Data loading and processing
- **Plotly** — Interactive charts and visualizations
- **AWS Bedrock (Claude)** — AI assistant for data Q&A
- **OpenPyXL** — Excel file parsing (used in data cleaning)
