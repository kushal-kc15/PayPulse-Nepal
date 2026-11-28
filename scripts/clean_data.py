"""
Cleans the NRB Historical Data Compilation XLSX and produces tidy CSVs.

Input:  data/raw/Historical-Data-Compilation.xlsx
Output: data/processed/access.csv        - payment infrastructure counts
        data/processed/transactions.csv   - monthly transaction numbers
        data/processed/amounts.csv        - monthly transaction amounts (NPR millions)

Source: Nepal Rastra Bank - Payment Systems Indicators
        https://www.nrb.org.np/category/indicators/?department=psd
"""

import sys
from pathlib import Path

import pandas as pd

RAW_FILE = Path(__file__).resolve().parent.parent / "data" / "raw" / "Historical-Data-Compilation.xlsx"
OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"

NEPALI_MONTHS = [
    "Baisakh", "Jestha", "Asar", "Saun", "Bhadau", "Asoj",
    "Kartik", "Mangsir", "Push", "Pus", "Magh", "Falgun", "Chaitra",
]

SECTIONS = {
    "access": {"header_row": 4, "start_row": 5, "end_row": 19},
    "transactions": {"header_row": 25, "start_row": 26, "end_row": 43},
    "amounts": {"header_row": 48, "start_row": 49, "end_row": 66},
}

SKIP_LABELS = {"", "None", "* Other than BFIs", "** Also includes card issued by PSPs"}


def parse_period(col_header: str) -> tuple[str, str] | None:
    """Parse '2077 Saun' into (fiscal_year, month)."""
    if not col_header or not isinstance(col_header, str):
        return None
    parts = col_header.strip().split()
    if len(parts) != 2:
        return None
    year_str, month = parts
    if not year_str.isdigit():
        return None
    year = int(year_str)
    month_clean = month.strip()
    if month_clean == "Pus":
        month_clean = "Push"
    if month_clean == "Bhadra":
        month_clean = "Bhadau"
    month_idx = next((i for i, m in enumerate(NEPALI_MONTHS) if m.lower() == month_clean.lower()), None)
    if month_idx is None:
        return None
    if month_clean in ("Baisakh", "Jestha", "Asar"):
        fy = f"FY {year - 1}/{str(year)[-2:]}"
    else:
        fy = f"FY {year}/{str(year + 1)[-2:]}"
    return fy, month_clean


def extract_section(ws, section_cfg: dict) -> pd.DataFrame:
    """Extract a section from the worksheet into a long-format DataFrame."""
    header_row = section_cfg["header_row"]
    start_row = section_cfg["start_row"]
    end_row = section_cfg["end_row"]

    periods = []
    for col in range(2, ws.max_column + 1):
        raw = ws.cell(row=header_row, column=col).value
        parsed = parse_period(str(raw) if raw else "")
        if parsed:
            periods.append((col, parsed[0], parsed[1]))

    rows = []
    for r in range(start_row, end_row + 1):
        label = ws.cell(row=r, column=1).value
        if label is None or str(label).strip() in SKIP_LABELS:
            continue
        label = str(label).strip().rstrip("*").strip()
        for col, fy, month in periods:
            val = ws.cell(row=r, column=col).value
            if val is None or str(val).strip() in ("-", "", "None"):
                numeric_val = None
            else:
                try:
                    numeric_val = float(str(val).replace(",", ""))
                except ValueError:
                    numeric_val = None
            rows.append({
                "category": label,
                "fiscal_year": fy,
                "month": month,
                "value": numeric_val,
            })

    return pd.DataFrame(rows)


def add_sort_key(df: pd.DataFrame) -> pd.DataFrame:
    """Add a sortable period index based on fiscal year and month order."""
    month_order = {m: i for i, m in enumerate([
        "Saun", "Bhadau", "Asoj", "Kartik", "Mangsir", "Push",
        "Magh", "Falgun", "Chaitra", "Baisakh", "Jestha", "Asar",
    ])}
    df = df.copy()
    df["month_order"] = df["month"].map(month_order)
    df = df.sort_values(["category", "fiscal_year", "month_order"]).reset_index(drop=True)
    df = df.drop(columns=["month_order"])
    return df


def main():
    if not RAW_FILE.exists():
        print(f"ERROR: Raw file not found at {RAW_FILE}")
        sys.exit(1)

    import openpyxl
    wb = openpyxl.load_workbook(RAW_FILE, data_only=True)
    ws = wb["DataPSD"]

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, cfg in SECTIONS.items():
        df = extract_section(ws, cfg)
        df = add_sort_key(df)
        out_path = OUT_DIR / f"{name}.csv"
        df.to_csv(out_path, index=False)
        non_null = df["value"].notna().sum()
        print(f"  {name}.csv: {len(df)} rows, {df['category'].nunique()} categories, {non_null} data points")

    print("\nDone. Files saved to:", OUT_DIR)


if __name__ == "__main__":
    main()
