#!/usr/bin/env python3
"""Fund Recommender CLI

Purpose:
    Read VaR report and NAV history to compute Sharpe and 3Y CAGR then
    recommend top funds based on user risk appetite.

Notes:
    This script is intentionally lightweight and relies on preprocessed
    CSV inputs in `reports/metrics/` and `data/processed/`.
"""
import sys
import pandas as pd
import numpy as np
from math import sqrt
from datetime import datetime, timedelta
import os

VAR_PATH = 'reports/metrics/var_cvar_report.csv'
NAV_PATHS = ['data/processed/cleaned_nav_history.csv','data/raw/02_nav_history.csv']
FUND_MASTER_PATHS = ['data/processed/cleaned_fund_master.csv','data/raw/01_fund_master.csv']

RISK_MAP = {
    'Low': lambda var: var > -0.02,
    'Moderate': lambda var: (var <= -0.02) & (var > -0.05),
    'High': lambda var: var <= -0.05
}


def find_path(paths):
    """Return the first existing path from a list of candidate paths.

    Parameters:
        paths: Iterable of filesystem path strings.

    Returns:
        The first path that exists or None.
    """
    for p in paths:
        if os.path.exists(p):
            return p
    return None


def compute_metrics(nav_df, as_of_date=None):
    """Compute per-fund Sharpe and 3Y CAGR from NAV history DataFrame.

    Parameters:
        nav_df: DataFrame containing columns `amfi_code`, `date`, `nav`.
        as_of_date: Optional date to anchor 3-year lookback.

    Returns:
        DataFrame with `amfi_code`, `Sharpe`, and `3Y_CAGR`.
    """
    # compute daily returns
    nav_df['date'] = pd.to_datetime(nav_df['date'])
    if as_of_date is None:
        as_of_date = nav_df['date'].max()
    three_years_ago = as_of_date - pd.DateOffset(years=3)

    results = []
    for amfi, g in nav_df.groupby('amfi_code'):
        g = g.sort_values('date')
        returns = g['nav'].pct_change().dropna()
        returns_3y = g[g['date'] >= three_years_ago]['nav'].pct_change().dropna()
        if len(returns) < 2:
            continue
        sharpe = (returns.mean() / returns.std()) * sqrt(252) if returns.std() > 0 else np.nan
        # 3Y CAGR approximate using start/end if available
        g3 = g[g['date'] >= three_years_ago]
        if len(g3) >= 2:
            start = g3.iloc[0]['nav']
            end = g3.iloc[-1]['nav']
            years = (g3.iloc[-1]['date'] - g3.iloc[0]['date']).days / 365.25
            cagr = (end / start) ** (1/years) - 1 if years > 0 else np.nan
        else:
            cagr = np.nan
        results.append({'amfi_code': amfi, 'Sharpe': sharpe, '3Y_CAGR': cagr})
    return pd.DataFrame(results)


def main():
    """CLI entrypoint: merge VaR report with computed metrics and recommend funds."""
    if not os.path.exists(VAR_PATH):
        print('Missing var/cvar report: {}'.format(VAR_PATH))
        sys.exit(1)

    var_df = pd.read_csv(VAR_PATH)
    nav_path = find_path(NAV_PATHS)
    if not nav_path:
        print('NAV history not found; cannot compute Sharpe/CAGR')
        sys.exit(1)

    nav = pd.read_csv(nav_path)
    # normalize column names
    if 'amfi_code' not in nav.columns:
        for c in nav.columns:
            if 'amfi' in c.lower():
                nav = nav.rename(columns={c: 'amfi_code'})
                break
    if 'date' not in nav.columns:
        for c in nav.columns:
            if 'date' in c.lower():
                nav = nav.rename(columns={c: 'date'})
                break
    if 'nav' not in nav.columns:
        numcols = nav.select_dtypes('number').columns.tolist()
        nav = nav.rename(columns={numcols[0]: 'nav'})

    metrics = compute_metrics(nav)
    merged = var_df.merge(metrics, on='amfi_code', how='left')

    # Ask user for risk appetite
    if len(sys.argv) > 1:
        appetite = sys.argv[1].capitalize()
    else:
        appetite = input('Enter risk appetite (Low / Moderate / High): ').strip().capitalize()

    if appetite not in RISK_MAP:
        print('Unknown appetite. Choose Low, Moderate, or High.')
        sys.exit(1)

    mask_func = RISK_MAP[appetite]
    # some VaR values may be NaN; drop them
    candidates = merged.dropna(subset=['VaR_95']).copy()
    candidates['risk_grade'] = candidates['VaR_95'].apply(lambda v: 'Low' if v > -0.02 else ('Moderate' if v > -0.05 else 'High'))
    filtered = candidates[candidates['risk_grade'] == appetite]
    filtered = filtered.sort_values('Sharpe', ascending=False)

    top3 = filtered.head(3)
    if top3.empty:
        print('No funds match the selected risk appetite.')
        sys.exit(0)

    # Attach fund names if present
    fm_path = find_path(FUND_MASTER_PATHS)
    if fm_path:
        fm = pd.read_csv(fm_path)
        name_col = None
        for c in fm.columns:
            if 'scheme' in c.lower() or 'name' in c.lower():
                name_col = c
                break
        if name_col:
            fm = fm.rename(columns={name_col: 'scheme_name'})
            top3 = top3.merge(fm[['amfi_code','scheme_name','expense_ratio']].drop_duplicates(), on='amfi_code', how='left') if 'expense_ratio' in fm.columns else top3.merge(fm[['amfi_code','scheme_name']].drop_duplicates(), on='amfi_code', how='left')

    out_cols = ['scheme_name','risk_grade','Sharpe','3Y_CAGR']
    available = [c for c in out_cols if c in top3.columns]
    print('\nTop 3 Recommended Funds for {} risk appetite:\n'.format(appetite))
    print(top3[available].to_string(index=False))

if __name__ == '__main__':
    main()
