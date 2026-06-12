import os
import sys
from typing import Dict, List, Optional

import pandas as pd


RAW_FILES = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv",
]


def get_project_root() -> str:
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def get_raw_dir() -> str:
    return os.path.join(get_project_root(), "data", "raw")


def load_dataset(filename: str) -> Optional[pd.DataFrame]:
    filepath = os.path.join(get_raw_dir(), filename)
    print(f"\n=== Loading {filename} ===")

    if not os.path.exists(filepath):
        print(f"ERROR: File not found: {filepath}")
        return None

    try:
        df = pd.read_csv(filepath, low_memory=False)
    except Exception as exc:
        print(f"ERROR: Failed to load {filename}: {exc}")
        return None

    print(f"File: {filename}")
    print(f"Shape: {df.shape}")
    print("Data types:")
    print(df.dtypes)
    print("First 5 rows:")
    print(df.head(5).to_string(index=False))
    print("Missing values per column:")
    print(df.isna().sum())

    return df


def detect_scheme_code_column(columns: pd.Index) -> Optional[str]:
    lower_cols = [col.lower() for col in columns]
    candidates = [
        col for col in columns if "scheme" in col.lower() and "code" in col.lower()
    ]
    if candidates:
        return candidates[0]

    candidates = [col for col in columns if "amfi" in col.lower() and "code" in col.lower()]
    if candidates:
        return candidates[0]

    candidates = [col for col in columns if "scheme" in col.lower() and "id" in col.lower()]
    if candidates:
        return candidates[0]

    if "scheme_code" in lower_cols:
        return columns[lower_cols.index("scheme_code")]

    return None


def print_unique_values(df: pd.DataFrame, column_name: str, label: str) -> None:
    if column_name not in df.columns:
        print(f"WARNING: Column not found for {label}: {column_name}")
        return

    unique_values = df[column_name].dropna().unique()
    print(f"Unique {label} ({len(unique_values)}):")
    print(unique_values)


def main() -> None:
    raw_dir = get_raw_dir()
    if not os.path.exists(raw_dir):
        print(f"ERROR: Raw data directory does not exist: {raw_dir}")
        sys.exit(1)

    datasets: Dict[str, pd.DataFrame] = {}
    total_missing = 0
    total_duplicates = 0

    for filename in RAW_FILES:
        df = load_dataset(filename)
        if df is None:
            continue
        datasets[filename] = df
        total_missing += int(df.isna().sum().sum())
        total_duplicates += int(df.duplicated().sum())

    print("\n=== Fund Master Exploration ===")
    fund_master = datasets.get("01_fund_master.csv")
    if fund_master is not None:
        print_unique_values(fund_master, "Fund House", "fund houses")
        print_unique_values(fund_master, "Category", "categories")
        print_unique_values(fund_master, "Sub Category", "sub-categories")
        print_unique_values(fund_master, "Risk Grade", "risk grades")
    else:
        print("WARNING: Fund master dataset not loaded; skipping exploration.")

    print("\n=== AMFI Scheme Code Validation ===")
    nav_history = datasets.get("02_nav_history.csv")
    if fund_master is not None and nav_history is not None:
        master_code_col = detect_scheme_code_column(fund_master.columns)
        nav_code_col = detect_scheme_code_column(nav_history.columns)

        if master_code_col is None or nav_code_col is None:
            print("ERROR: Could not detect scheme code columns for validation.")
        else:
            master_codes = set(fund_master[master_code_col].dropna().astype(str).unique())
            nav_codes = set(nav_history[nav_code_col].dropna().astype(str).unique())

            missing_in_nav = sorted(master_codes - nav_codes)
            print(f"Total codes in fund master: {len(master_codes)}")
            print(f"Total codes in nav history: {len(nav_codes)}")
            print(f"Missing codes in NAV history: {len(missing_in_nav)}")
            if missing_in_nav:
                print("Missing fund master scheme codes from NAV history:")
                print(missing_in_nav[:20])
                if len(missing_in_nav) > 20:
                    print(f"...and {len(missing_in_nav) - 20} more")
            else:
                print("No missing scheme codes detected. Validation passed.")
    else:
        print("WARNING: Required datasets not available for AMFI validation.")

    print("\n=== Day 1 Data Quality Summary ===")
    print(f"Total datasets loaded: {len(datasets)}")
    print(f"Total missing values found: {total_missing}")
    print(f"Total duplicate records found: {total_duplicates}")

    if fund_master is None or nav_history is None:
        print("AMFI validation result: Not completed due to missing dataset(s).")
    else:
        print("AMFI validation result: Completed. See validation output above.")

    print("NAV API fetch status: Pending. Run scripts/live_nav_fetch.py to retrieve live NAV data.")


if __name__ == "__main__":
    main()
