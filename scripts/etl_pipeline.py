from __future__ import annotations

"""Bluestock Mutual Fund ETL Pipeline

Purpose:
    ETL utilities to load, clean, and persist mutual fund datasets into
    a SQLite database used by the project notebooks and reports.

Author: Venkatesh Surnar
"""

import os
from datetime import date
from pathlib import Path
from typing import Dict, List

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DB_DIR = PROJECT_ROOT / "data" / "db"
DB_PATH = DB_DIR / "bluestock_mf.db"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def ensure_directories() -> None:
    """Ensure required output directories exist.

    Creates `data/processed` and `data/db` if they do not exist.
    """
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    DB_DIR.mkdir(parents=True, exist_ok=True)


def read_csv_safe(path: Path) -> pd.DataFrame:
    """Load a CSV from disk and raise a clear error if missing.

    Parameters:
        path: Path to the CSV file.

    Returns:
        A pandas DataFrame loaded from the path.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing required source file: {path}")

    return pd.read_csv(path, low_memory=False)


def clean_nav_history() -> pd.DataFrame:
    """Clean and impute NAV history.

    Steps:
    - Read `data/raw/02_nav_history.csv`.
    - Validate required columns `amfi_code`, `date`, `nav`.
    - Cast types, drop invalid rows and forward-fill NAVs to fill gaps.
    - Export cleaned CSV to `data/processed/cleaned_nav_history.csv`.

    Returns:
        Cleaned NAV DataFrame with columns `amfi_code`, `date`, `nav`.
    """
    source_path = RAW_DIR / "02_nav_history.csv"
    output_path = PROCESSED_DIR / "cleaned_nav_history.csv"
    df = read_csv_safe(source_path)

    if not {"amfi_code", "date", "nav"}.issubset(df.columns):
        raise ValueError("NAV history file must contain amfi_code, date, and nav columns.")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.dropna(subset=["amfi_code", "date", "nav"])
    df = df[df["nav"] > 0]
    df = df.sort_values(["amfi_code", "date"])
    df = df.drop_duplicates(subset=["amfi_code", "date"], keep="first")

    cleaned_groups: List[pd.DataFrame] = []

    for amfi_code, group in df.groupby("amfi_code", sort=False):
        group = group.set_index("date").sort_index()
        full_index = pd.date_range(group.index.min(), group.index.max(), freq="D")
        group = group.reindex(full_index)
        group.index.name = "date"
        group["amfi_code"] = amfi_code
        group["nav"] = group["nav"].ffill()
        group = group.dropna(subset=["nav"])
        cleaned_groups.append(group.reset_index())

    cleaned = pd.concat(cleaned_groups, ignore_index=True)
    cleaned = cleaned[["amfi_code", "date", "nav"]]
    cleaned = cleaned.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    cleaned.to_csv(output_path, index=False, date_format="%Y-%m-%d")
    return cleaned


def clean_investor_transactions() -> pd.DataFrame:
    """Clean investor transaction records.

    Validates presence of required columns, normalizes transaction types and KYC
    statuses, removes invalid rows, and writes `cleaned_investor_transactions.csv`.

    Returns:
        Cleaned transactions DataFrame.
    """
    source_path = RAW_DIR / "08_investor_transactions.csv"
    output_path = PROCESSED_DIR / "cleaned_investor_transactions.csv"
    df = read_csv_safe(source_path)

    if not {"investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr", "kyc_status"}.issubset(df.columns):
        raise ValueError("Investor transactions file is missing a required column.")

    df = df.copy()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")

    df["transaction_type"] = (
        df["transaction_type"].astype(str).str.strip().str.lower().replace(
            {
                "sip": "SIP",
                "monthly sip": "SIP",
                "lumpsum": "Lumpsum",
                "lump sum": "Lumpsum",
                "lumpsump": "Lumpsum",
                "redemption": "Redemption",
                "redeem": "Redemption",
            }
        )
    )

    df["kyc_status"] = df["kyc_status"].astype(str).str.strip().str.title()
    valid_kyc = {"Verified", "Pending"}
    valid_transaction_types = {"SIP", "Lumpsum", "Redemption"}

    df = df.dropna(subset=["investor_id", "transaction_date", "amfi_code", "transaction_type", "amount_inr", "kyc_status"])
    df = df[df["transaction_type"].isin(valid_transaction_types)]
    df = df[df["kyc_status"].isin(valid_kyc)]
    df = df[df["amount_inr"] > 0]
    df = df.drop_duplicates()
    df = df.sort_values(["transaction_date", "investor_id"]).reset_index(drop=True)
    df.to_csv(output_path, index=False, date_format="%Y-%m-%d")
    return df


def clean_scheme_performance() -> pd.DataFrame:
    """Validate and clean scheme performance table.

    - Converts return columns to numeric and records anomalies to
      `data/processed/scheme_performance_anomalies.csv`.
    - Writes cleaned table to `data/processed/cleaned_scheme_performance.csv`.

    Returns:
        Cleaned scheme performance DataFrame.
    """
    source_path = RAW_DIR / "07_scheme_performance.csv"
    output_path = PROCESSED_DIR / "cleaned_scheme_performance.csv"
    anomaly_path = PROCESSED_DIR / "scheme_performance_anomalies.csv"
    df = read_csv_safe(source_path)

    return_columns = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
    ]
    numeric_columns = return_columns + [
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
    ]

    df = df.copy()
    for column in df.select_dtypes(include=["string", "object"]).columns:
        df[column] = df[column].astype(str).str.strip()

    anomalies: List[Dict[str, str]] = []

    for column in return_columns:
        converted = pd.to_numeric(df[column], errors="coerce")
        invalid = df[converted.isna() & df[column].notna()]
        for _, row in invalid.iterrows():
            anomalies.append(
                {
                    "amfi_code": str(row.get("amfi_code", "")),
                    "scheme_name": str(row.get("scheme_name", "")),
                    "issue": "invalid_return",
                    "column": column,
                    "value": str(row[column]),
                }
            )
        df[column] = converted

    df["expense_ratio_pct"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
    invalid_expense = df[(df["expense_ratio_pct"].isna()) | (df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
    for _, row in invalid_expense.iterrows():
        anomalies.append(
            {
                "amfi_code": str(row.get("amfi_code", "")),
                "scheme_name": str(row.get("scheme_name", "")),
                "issue": "invalid_expense_ratio",
                "column": "expense_ratio_pct",
                "value": str(row.get("expense_ratio_pct", "")),
            }
        )

    cleaned = df.drop(invalid_expense.index)
    cleaned = cleaned.dropna(subset=return_columns)
    cleaned = cleaned.reset_index(drop=True)
    cleaned.to_csv(output_path, index=False)

    if anomalies:
        anomaly_df = pd.DataFrame(anomalies)
        anomaly_df.to_csv(anomaly_path, index=False)
    else:
        pd.DataFrame(columns=["amfi_code", "scheme_name", "issue", "column", "value"]).to_csv(anomaly_path, index=False)

    return cleaned


def create_date_dimension(start_date: pd.Timestamp, end_date: pd.Timestamp) -> pd.DataFrame:
    """Create a simple date dimension DataFrame.

    Parameters:
        start_date: Period start (inclusive).
        end_date: Period end (inclusive).

    Returns:
        Date dimension with columns `date`, `year`, `quarter`, `month`, `day`, `weekday`.
    """
    dates = pd.date_range(start_date, end_date, freq="D")
    date_dim = pd.DataFrame(
        {
            "date": dates,
            "year": dates.year,
            "quarter": dates.quarter,
            "month": dates.month,
            "day": dates.day,
            "weekday": dates.day_name(),
        }
    )
    date_dim["date"] = date_dim["date"].dt.strftime("%Y-%m-%d")
    return date_dim


def build_dim_fund() -> pd.DataFrame:
    """Build the fund dimension from `01_fund_master.csv`.

    Returns:
        Dimension DataFrame with canonical fund metadata.
    """
    source_path = RAW_DIR / "01_fund_master.csv"
    df = read_csv_safe(source_path)
    df = df.copy()
    df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    df["expense_ratio_pct"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
    df["exit_load_pct"] = pd.to_numeric(df["exit_load_pct"], errors="coerce")
    df["min_sip_amount"] = pd.to_numeric(df["min_sip_amount"], errors="coerce").astype("Int64")
    df["min_lumpsum_amount"] = pd.to_numeric(df["min_lumpsum_amount"], errors="coerce").astype("Int64")
    df = df.dropna(subset=["amfi_code"])
    df = df.drop_duplicates(subset=["amfi_code"], keep="first")
    columns = [
        "amfi_code",
        "fund_house",
        "scheme_name",
        "category",
        "sub_category",
        "plan",
        "launch_date",
        "benchmark",
        "expense_ratio_pct",
        "exit_load_pct",
        "min_sip_amount",
        "min_lumpsum_amount",
        "fund_manager",
        "risk_category",
        "sebi_category_code",
    ]
    return df.loc[:, [col for col in columns if col in df.columns]]


def persist_dataframe(engine, df: pd.DataFrame, table_name: str) -> None:
    """Persist a DataFrame to the SQLite engine.

    Parameters:
        engine: SQLAlchemy engine instance.
        df: DataFrame to persist.
        table_name: Target table name.
    """
    df.to_sql(table_name, engine, if_exists="append", index=False)


def count_table(engine, table_name: str) -> int:
    """Return row count for a table in the connected database."""
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
        return int(result.scalar() or 0)


def load_cleaned_data_to_sqlite() -> None:
    """Create SQLite schema and load cleaned tables into the database.

    The function recreates `data/db/bluestock_mf.db`, executes `sql/schema.sql`,
    and inserts cleaned dimensions and fact tables used downstream.
    """
    if DB_PATH.exists():
        DB_PATH.unlink()

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError("schema.sql is required to create the SQLite schema.")

    engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")

    nav = clean_nav_history()
    transactions = clean_investor_transactions()
    performance = clean_scheme_performance()
    fund_dim = build_dim_fund()
    aum_raw = read_csv_safe(RAW_DIR / "03_aum_by_fund_house.csv").copy()
    aum_raw["date"] = pd.to_datetime(aum_raw["date"], errors="coerce")
    aum_raw["aum_lakh_crore"] = pd.to_numeric(aum_raw["aum_lakh_crore"], errors="coerce")
    aum_raw["aum_crore"] = pd.to_numeric(aum_raw["aum_crore"], errors="coerce")
    aum_raw["num_schemes"] = pd.to_numeric(aum_raw["num_schemes"], errors="coerce").astype("Int64")
    aum_raw = aum_raw.dropna(subset=["date"]).reset_index(drop=True)

    start_date = min(
        nav["date"].min(),
        transactions["transaction_date"].min(),
        aum_raw["date"].min(),
    )
    end_date = max(
        nav["date"].max(),
        transactions["transaction_date"].max(),
        aum_raw["date"].max(),
        pd.Timestamp(date.today()),
    )

    date_dim = create_date_dimension(start_date, end_date)

    performance_copy = performance.copy()
    performance_copy["load_date"] = pd.Timestamp(date.today()).strftime("%Y-%m-%d")
    performance_columns = [
        "amfi_code",
        "load_date",
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
        "risk_grade",
    ]
    performance_insert = performance_copy.loc[:, [col for col in performance_columns if col in performance_copy.columns]]

    schema_sql = SCHEMA_PATH.read_text()

    with engine.begin() as conn:
        conn.exec_driver_sql("PRAGMA foreign_keys = ON;")

    raw_connection = engine.raw_connection()
    try:
        raw_connection.executescript(schema_sql)
        raw_connection.commit()
    finally:
        raw_connection.close()

    persist_dataframe(engine, fund_dim, "dim_fund")
    persist_dataframe(engine, date_dim, "dim_date")

    nav_insert = nav.copy()
    nav_insert["date"] = nav_insert["date"].dt.strftime("%Y-%m-%d")
    persist_dataframe(engine, nav_insert, "fact_nav")

    transactions_insert = transactions.copy()
    transactions_insert["transaction_date"] = transactions_insert["transaction_date"].dt.strftime("%Y-%m-%d")
    persist_dataframe(engine, transactions_insert, "fact_transactions")

    persist_dataframe(engine, performance_insert, "fact_performance")

    aum_insert = aum_raw.copy()
    aum_insert["date"] = aum_insert["date"].dt.strftime("%Y-%m-%d")
    persist_dataframe(engine, aum_insert, "fact_aum")

    validation_rows = {
        "cleaned_nav_history": len(nav),
        "cleaned_investor_transactions": len(transactions),
        "cleaned_scheme_performance": len(performance),
        "dim_fund": len(fund_dim),
        "dim_date": len(date_dim),
        "fact_nav": count_table(engine, "fact_nav"),
        "fact_transactions": count_table(engine, "fact_transactions"),
        "fact_performance": count_table(engine, "fact_performance"),
        "fact_aum": count_table(engine, "fact_aum"),
    }

    print("=== Load Validation ===")
    for name, count in validation_rows.items():
        print(f"{name}: {count}")

    print(f"SQLite database created at: {DB_PATH}")


def main() -> None:
    ensure_directories()
    try:
        clean_nav_history()
        clean_investor_transactions()
        clean_scheme_performance()
        load_cleaned_data_to_sqlite()
    except (FileNotFoundError, ValueError, SQLAlchemyError) as exc:
        print(f"ERROR: {exc}")
        raise


if __name__ == "__main__":
    main()
