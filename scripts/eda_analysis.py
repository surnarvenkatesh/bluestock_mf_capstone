"""
Day 3 EDA Analysis Script
Generates all visualizations for the Bluestock Mutual Fund Analytics Capstone
"""

import os
import warnings
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import seaborn as sns

warnings.filterwarnings("ignore")

# Configuration
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "raw"
CHARTS_DIR = PROJECT_ROOT / "reports" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Set style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (14, 8)
plt.rcParams["font.size"] = 10


def load_data():
    """Load all required datasets."""
    nav_cleaned = pd.read_csv(PROCESSED_DIR / "cleaned_nav_history.csv")
    nav_cleaned["date"] = pd.to_datetime(nav_cleaned["date"])
    
    aum = pd.read_csv(RAW_DIR / "03_aum_by_fund_house.csv")
    aum["date"] = pd.to_datetime(aum["date"])
    
    sip = pd.read_csv(RAW_DIR / "04_monthly_sip_inflows.csv")
    sip["month"] = pd.to_datetime(sip["month"])
    
    category = pd.read_csv(RAW_DIR / "05_category_inflows.csv")
    category["month"] = pd.to_datetime(category["month"])
    
    folio = pd.read_csv(RAW_DIR / "06_industry_folio_count.csv")
    folio["month"] = pd.to_datetime(folio["month"])
    
    trans = pd.read_csv(PROCESSED_DIR / "cleaned_investor_transactions.csv")
    trans["transaction_date"] = pd.to_datetime(trans["transaction_date"])
    
    holdings = pd.read_csv(RAW_DIR / "09_portfolio_holdings.csv")
    
    fund_master = pd.read_csv(RAW_DIR / "01_fund_master.csv")
    
    return {
        "nav": nav_cleaned,
        "aum": aum,
        "sip": sip,
        "category": category,
        "folio": folio,
        "transactions": trans,
        "holdings": holdings,
        "fund_master": fund_master,
    }


def save_fig(fig, filename, format="png"):
    """Save matplotlib figure as PNG."""
    filepath = CHARTS_DIR / filename
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"✓ Saved: {filename}")
    return str(filepath)


def save_plotly_fig(fig, filename):
    """Save plotly figure as PNG using kaleido."""
    filepath = CHARTS_DIR / filename
    fig.write_image(str(filepath), width=1200, height=700)
    print(f"✓ Saved: {filename}")
    return str(filepath)


def chart_1_nav_trend_analysis(data):
    """Chart 1: NAV trend for all 40 schemes."""
    df = data["nav"].copy()
    df = df[(df["date"] >= "2022-01-01") & (df["date"] <= "2026-05-31")]
    df["date_str"] = df["date"].astype(str)
    
    fig = go.Figure()
    for amfi_code in df["amfi_code"].unique()[:40]:
        scheme_data = df[df["amfi_code"] == amfi_code].sort_values("date")
        fig.add_trace(go.Scatter(
            x=scheme_data["date_str"],
            y=scheme_data["nav"],
            mode="lines",
            name=f"Scheme {amfi_code}",
            hovertemplate=f"<b>Scheme {amfi_code}</b><br>Date: %{{x}}<br>NAV: ₹%{{y:.2f}}<extra></extra>",
        ))
    
    fig.add_vrect(x0="2023-01-01", x1="2023-12-31", annotation_text="2023 Bull Run",
                  annotation_position="top left", fillcolor="green", opacity=0.1, line_width=0)
    fig.add_vrect(x0="2024-01-01", x1="2024-06-30", annotation_text="2024 Market Correction",
                  annotation_position="top right", fillcolor="red", opacity=0.1, line_width=0)
    
    fig.update_layout(
        title="NAV Trend Analysis: All 40 Schemes (Jan 2022 - May 2026)",
        xaxis_title="Date",
        yaxis_title="NAV (₹)",
        hovermode="x unified",
        height=700,
        width=1200,
    )
    save_plotly_fig(fig, "nav_trend_analysis.png")


def chart_2_aum_growth_bar(data):
    """Chart 2: AUM growth comparison by fund house."""
    df = data["aum"].copy()
    df["year"] = df["date"].dt.year
    
    aum_pivot = df.groupby(["fund_house", "year"])["aum_crore"].first().reset_index()
    aum_pivot = aum_pivot[aum_pivot["year"].isin([2022, 2023, 2024, 2025])]
    
    fig, ax = plt.subplots(figsize=(14, 8))
    pivot_table = aum_pivot.pivot(index="fund_house", columns="year", values="aum_crore")
    pivot_table.plot(kind="bar", ax=ax, width=0.8)
    
    ax.set_title("AUM Growth by Fund House (2022-2025)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Fund House", fontsize=12)
    ax.set_ylabel("AUM (₹ Crore)", fontsize=12)
    ax.legend(title="Year", labels=["2022", "2023", "2024", "2025"])
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=45, ha="right")
    
    # Highlight SBI dominance
    for i, fund_house in enumerate(pivot_table.index):
        if "SBI" in fund_house:
            ax.patches[i].set_edgecolor("gold")
            ax.patches[i].set_linewidth(3)
    
    plt.tight_layout()
    save_fig(fig, "aum_growth_bar_chart.png")


def chart_3_sip_inflow_trend(data):
    """Chart 3: Monthly SIP inflow trend."""
    df = data["sip"].copy().sort_values("month")
    df["month_str"] = df["month"].astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["month_str"],
        y=df["sip_inflow_crore"],
        mode="lines+markers",
        name="SIP Inflow",
        line=dict(color="green", width=3),
        marker=dict(size=8),
        hovertemplate="<b>%{x}</b><br>SIP Inflow: ₹%{y:,.0f} Cr<extra></extra>",
    ))
    
    # Annotate December 2025 peak
    max_val = df["sip_inflow_crore"].max()
    max_idx = df["sip_inflow_crore"].idxmax()
    max_month = df.loc[max_idx, "month_str"]
    fig.add_annotation(
        x=max_month, y=max_val,
        text="₹31,002 Cr<br>December 2025",
        showarrow=True,
        arrowhead=2,
        arrowsize=1,
        arrowwidth=2,
        arrowcolor="darkgreen",
        ax=-50, ay=-50,
        bgcolor="lightgreen",
        bordercolor="darkgreen",
        borderwidth=2,
    )
    
    fig.update_layout(
        title="Monthly SIP Inflow Trend (Jan 2022 - Dec 2025)",
        xaxis_title="Month",
        yaxis_title="SIP Inflow (₹ Crore)",
        hovermode="x unified",
        height=700,
        width=1200,
    )
    save_plotly_fig(fig, "sip_inflow_trend.png")


def chart_4_category_inflow_heatmap(data):
    """Chart 4: Category inflow heatmap."""
    df = data["category"].copy()
    df["month"] = df["month"].dt.strftime("%Y-%m")
    
    heatmap_data = df.pivot_table(
        index="category",
        columns="month",
        values="net_inflow_crore",
        aggfunc="sum"
    )
    
    fig, ax = plt.subplots(figsize=(16, 8))
    sns.heatmap(heatmap_data, annot=True, fmt=".0f", cmap="RdYlGn", center=0,
                cbar_kws={"label": "Net Inflow (₹ Crore)"}, ax=ax, linewidths=0.5)
    
    ax.set_title("Category Inflow Heatmap (2022-2025)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month", fontsize=12)
    ax.set_ylabel("Fund Category", fontsize=12)
    plt.xticks(rotation=45, ha="right")
    
    plt.tight_layout()
    save_fig(fig, "category_inflow_heatmap.png")


def chart_5_age_distribution_pie(data):
    """Chart 5: Age group distribution pie chart."""
    df = data["transactions"].copy()
    age_counts = df["age_group"].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = plt.cm.Set3(np.linspace(0, 1, len(age_counts)))
    wedges, texts, autotexts = ax.pie(
        age_counts.values,
        labels=age_counts.index,
        autopct="%1.1f%%",
        colors=colors,
        startangle=90,
    )
    
    for autotext in autotexts:
        autotext.set_color("black")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(10)
    
    ax.set_title("Investor Distribution by Age Group", fontsize=14, fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "age_distribution.png")


def chart_6_sip_boxplot_age(data):
    """Chart 6: SIP amount boxplot by age group."""
    df = data["transactions"][data["transactions"]["transaction_type"] == "SIP"].copy()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    sns.boxplot(
        data=df,
        x="age_group",
        y="amount_inr",
        palette="Set2",
        ax=ax,
    )
    
    ax.set_title("SIP Amount Distribution by Age Group", fontsize=14, fontweight="bold")
    ax.set_xlabel("Age Group", fontsize=12)
    ax.set_ylabel("SIP Amount (₹)", fontsize=12)
    ax.set_yscale("log")
    plt.xticks(rotation=45, ha="right")
    ax.grid(axis="y", alpha=0.3)
    
    plt.tight_layout()
    save_fig(fig, "sip_boxplot_agegroup.png")


def chart_7_gender_split(data):
    """Chart 7: Gender split chart."""
    df = data["transactions"].copy()
    gender_counts = df["gender"].value_counts()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ["#FF69B4", "#4169E1"]
    bars = ax.barh(gender_counts.index, gender_counts.values, color=colors)
    
    ax.set_title("Investor Distribution by Gender", fontsize=14, fontweight="bold")
    ax.set_xlabel("Number of Investors", fontsize=12)
    
    # Add value labels
    for bar in bars:
        width = bar.get_width()
        ax.text(
            width,
            bar.get_y() + bar.get_height() / 2,
            f"{int(width):,} ({width/gender_counts.sum()*100:.1f}%)",
            ha="left",
            va="center",
            fontweight="bold",
        )
    
    plt.tight_layout()
    save_fig(fig, "gender_split.png")


def chart_8_state_sip_distribution(data):
    """Chart 8: SIP amount by state."""
    df = data["transactions"][data["transactions"]["transaction_type"] == "SIP"].copy()
    state_sip = df.groupby("state")["amount_inr"].sum().sort_values(ascending=True).tail(15)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    state_sip.plot(kind="barh", ax=ax, color="steelblue")
    
    ax.set_title("Top 15 States by SIP Contribution", fontsize=14, fontweight="bold")
    ax.set_xlabel("Total SIP Amount (₹)", fontsize=12)
    ax.set_ylabel("State", fontsize=12)
    ax.grid(axis="x", alpha=0.3)
    
    # Add value labels
    for i, v in enumerate(state_sip.values):
        ax.text(v, i, f"₹{v/1e7:.1f}Cr", va="center", fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "state_sip_distribution.png")


def chart_9_city_tier_distribution(data):
    """Chart 9: City tier distribution pie chart."""
    df = data["transactions"].copy()
    tier_sip = df[df["transaction_type"] == "SIP"].groupby("city_tier")["amount_inr"].sum()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = ["#FF6B6B", "#4ECDC4"]
    wedges, texts, autotexts = ax.pie(
        tier_sip.values,
        labels=[f"{tier}\n₹{val/1e7:.1f}Cr" for tier, val in tier_sip.items()],
        autopct="%1.1f%%",
        colors=colors,
        startangle=90,
    )
    
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
        autotext.set_fontsize(11)
    
    ax.set_title("SIP Distribution: T30 vs B30 Cities", fontsize=14, fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "city_tier_distribution.png")


def chart_10_folio_growth(data):
    """Chart 10: Folio count growth trend."""
    df = data["folio"].copy().sort_values("month")
    df = df[(df["month"] >= "2022-01-01") & (df["month"] <= "2025-12-31")]
    df["month_str"] = df["month"].astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["month_str"],
        y=df["total_folios_crore"],
        mode="lines+markers",
        name="Total Folios",
        line=dict(color="darkblue", width=3),
        marker=dict(size=8),
        hovertemplate="<b>%{x}</b><br>Folios: %{y:.2f} Cr<extra></extra>",
    ))
    
    # Annotate start and end
    fig.add_annotation(
        x=df["month_str"].iloc[0], y=df["total_folios_crore"].iloc[0],
        text="13.26 Cr<br>Jan 2022",
        showarrow=True,
        arrowhead=2,
        ax=-40, ay=-40,
        bgcolor="lightblue",
        bordercolor="darkblue",
    )
    
    fig.add_annotation(
        x=df["month_str"].iloc[-1], y=df["total_folios_crore"].iloc[-1],
        text="26.12 Cr<br>Dec 2025",
        showarrow=True,
        arrowhead=2,
        ax=40, ay=40,
        bgcolor="lightgreen",
        bordercolor="darkgreen",
    )
    
    fig.update_layout(
        title="Industry Folio Growth (Jan 2022 - Dec 2025)",
        xaxis_title="Date",
        yaxis_title="Total Folios (Crore)",
        hovermode="x unified",
        height=700,
        width=1200,
    )
    save_plotly_fig(fig, "folio_growth.png")


def chart_11_nav_correlation_matrix(data):
    """Chart 11: NAV correlation matrix for top 10 funds."""
    df = data["nav"].copy()
    
    # Select top 10 funds by data points
    top_10_funds = df["amfi_code"].value_counts().head(10).index
    df_top = df[df["amfi_code"].isin(top_10_funds)].copy()
    
    # Compute daily returns
    returns_data = []
    for fund in top_10_funds:
        fund_nav = df_top[df_top["amfi_code"] == fund].sort_values("date").copy()
        fund_nav["daily_return"] = fund_nav["nav"].pct_change()
        returns_data.append(fund_nav[["date", "daily_return"]].copy())
        returns_data[-1]["amfi_code"] = fund
    
    returns_df = pd.concat(returns_data, ignore_index=True)
    returns_pivot = returns_df.pivot_table(
        index="date",
        columns="amfi_code",
        values="daily_return",
    )
    
    correlation = returns_pivot.corr()
    
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(
        correlation,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        cbar_kws={"label": "Correlation"},
        ax=ax,
        vmin=-1,
        vmax=1,
        linewidths=0.5,
    )
    
    ax.set_title("NAV Daily Return Correlation Matrix (Top 10 Funds)", fontsize=14, fontweight="bold")
    ax.set_xlabel("Fund AMFI Code", fontsize=12)
    ax.set_ylabel("Fund AMFI Code", fontsize=12)
    
    plt.tight_layout()
    save_fig(fig, "nav_correlation_matrix.png")


def chart_12_sector_allocation_donut(data):
    """Chart 12: Sector allocation donut chart."""
    df = data["holdings"].copy()
    
    # Aggregate sector weights
    sector_allocation = df.groupby("sector")["weight_pct"].sum().sort_values(ascending=False)
    
    fig = go.Figure(data=[go.Pie(
        labels=sector_allocation.index,
        values=sector_allocation.values,
        hole=0.3,
        hovertemplate="<b>%{label}</b><br>Weight: %{value:.1f}%<extra></extra>",
    )])
    
    fig.update_layout(
        title="Sector Allocation in Equity Funds",
        height=700,
        width=900,
    )
    save_plotly_fig(fig, "sector_allocation_donut.png")


def chart_13_top_fund_houses_by_scheme(data):
    """Chart 13: Top fund houses by scheme count."""
    df = data["fund_master"].copy()
    house_counts = df["fund_house"].value_counts().head(10)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    house_counts.plot(kind="barh", ax=ax, color="coral")
    
    ax.set_title("Top 10 Fund Houses by Scheme Count", fontsize=14, fontweight="bold")
    ax.set_xlabel("Number of Schemes", fontsize=12)
    ax.set_ylabel("Fund House", fontsize=12)
    ax.grid(axis="x", alpha=0.3)
    
    for i, v in enumerate(house_counts.values):
        ax.text(v, i, f" {int(v)}", va="center", fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "top_fund_houses_scheme_count.png")


def chart_14_category_distribution(data):
    """Chart 14: Fund category distribution."""
    df = data["fund_master"].copy()
    category_counts = df["category"].value_counts()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    category_counts.plot(kind="bar", ax=ax, color="mediumseagreen")
    
    ax.set_title("Fund Category Distribution", fontsize=14, fontweight="bold")
    ax.set_xlabel("Category", fontsize=12)
    ax.set_ylabel("Number of Funds", fontsize=12)
    ax.grid(axis="y", alpha=0.3)
    plt.xticks(rotation=45, ha="right")
    
    for i, v in enumerate(category_counts.values):
        ax.text(i, v, f"{int(v)}", ha="center", va="bottom", fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "category_distribution.png")


def chart_15_monthly_transaction_volume(data):
    """Chart 15: Monthly transaction volume."""
    df = data["transactions"].copy()
    df["month"] = df["transaction_date"].dt.to_period("M")
    
    monthly_vol = df.groupby("month").size()
    
    fig, ax = plt.subplots(figsize=(14, 8))
    monthly_vol.plot(kind="line", ax=ax, marker="o", linewidth=2, markersize=6, color="purple")
    
    ax.set_title("Monthly Transaction Volume", fontsize=14, fontweight="bold")
    ax.set_xlabel("Month", fontsize=12)
    ax.set_ylabel("Number of Transactions", fontsize=12)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha="right")
    
    plt.tight_layout()
    save_fig(fig, "monthly_transaction_volume.png")


def chart_16_transaction_type_mix(data):
    """Chart 16: Transaction type distribution."""
    df = data["transactions"].copy()
    trans_type = df["transaction_type"].value_counts()
    
    fig = go.Figure(data=[go.Pie(
        labels=trans_type.index,
        values=trans_type.values,
        hovertemplate="<b>%{label}</b><br>Count: %{value:,}<extra></extra>",
    )])
    
    fig.update_layout(
        title="Transaction Type Distribution",
        height=700,
        width=900,
    )
    save_plotly_fig(fig, "transaction_type_mix.png")


def chart_17_income_distribution(data):
    """Chart 17: Income distribution of investors."""
    df = data["transactions"].copy()
    
    fig, ax = plt.subplots(figsize=(12, 8))
    df["annual_income_lakh"].hist(bins=50, ax=ax, color="skyblue", edgecolor="black")
    
    ax.set_title("Investor Annual Income Distribution", fontsize=14, fontweight="bold")
    ax.set_xlabel("Annual Income (Lakhs)", fontsize=12)
    ax.set_ylabel("Number of Investors", fontsize=12)
    ax.grid(axis="y", alpha=0.3)
    
    plt.tight_layout()
    save_fig(fig, "income_distribution.png")


def chart_18_state_wise_investor_count(data):
    """Chart 18: State-wise investor count."""
    df = data["transactions"].copy()
    state_counts = df["state"].value_counts().head(12)
    
    fig, ax = plt.subplots(figsize=(12, 8))
    state_counts.plot(kind="barh", ax=ax, color="lightcoral")
    
    ax.set_title("Top 12 States by Investor Count", fontsize=14, fontweight="bold")
    ax.set_xlabel("Number of Investors", fontsize=12)
    ax.set_ylabel("State", fontsize=12)
    ax.grid(axis="x", alpha=0.3)
    
    for i, v in enumerate(state_counts.values):
        ax.text(v, i, f" {int(v)}", va="center", fontweight="bold")
    
    plt.tight_layout()
    save_fig(fig, "state_wise_investor_count.png")


def generate_all_charts(data):
    """Generate all EDA charts."""
    print("\n📊 Generating EDA Visualizations...")
    
    chart_1_nav_trend_analysis(data)
    chart_2_aum_growth_bar(data)
    chart_3_sip_inflow_trend(data)
    chart_4_category_inflow_heatmap(data)
    chart_5_age_distribution_pie(data)
    chart_6_sip_boxplot_age(data)
    chart_7_gender_split(data)
    chart_8_state_sip_distribution(data)
    chart_9_city_tier_distribution(data)
    chart_10_folio_growth(data)
    chart_11_nav_correlation_matrix(data)
    chart_12_sector_allocation_donut(data)
    chart_13_top_fund_houses_by_scheme(data)
    chart_14_category_distribution(data)
    chart_15_monthly_transaction_volume(data)
    chart_16_transaction_type_mix(data)
    chart_17_income_distribution(data)
    chart_18_state_wise_investor_count(data)
    
    print(f"\n✅ All charts saved to: {CHARTS_DIR}")
    print(f"Total charts generated: 18")


if __name__ == "__main__":
    data = load_data()
    generate_all_charts(data)
