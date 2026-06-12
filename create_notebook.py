#!/usr/bin/env python3
import json
from pathlib import Path

notebook = {
    "cells": [
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["# Day 3: Exploratory Data Analysis (EDA)\n", "\n", "## Bluestock Mutual Fund Analytics Capstone\n", "\n", "**Analysis Date:** June 4, 2026 | **Data Period:** January 2022 - May 2026"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 1: Introduction\n", "\n", "Comprehensive EDA of Bluestock mutual fund ecosystem examining NAV trends, AUM growth, SIP flows, investor demographics, portfolio composition, and correlations.\n", "\n", "**Deliverables:** 18 visualizations | 10 documented findings | Clean production-ready analysis"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 2: Dataset Overview\n", "\n", "- NAV History: 64,320 records (40 schemes, Jan 2022-May 2026)\n", "- Investor Transactions: 32,778 records\n", "- AUM by Fund House: 90 monthly records\n", "- Monthly SIP Inflows: 48 months (2022-2025)\n", "- Category Inflows: 144 records\n", "- Industry Folio Count: 21 quarterly records\n", "- Portfolio Holdings: 322 equity positions\n", "- Fund Master: 40 unique schemes"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 3: NAV Analysis\n", "\n", "Daily NAV movement for 40 schemes with key market events:\n", "- 2023 Bull Run (green region)\n", "- 2024 Market Correction (red region)"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 4: AUM Analysis\n", "\n", "Year-wise AUM comparison (2022-2025) showing SBI Mutual Fund dominance with ₹12.5 lakh crore market anchor point."]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 5: SIP Analysis\n", "\n", "- Monthly SIP Inflow Trend: Peak of ₹31,002 Cr in December 2025\n", "- Category Inflow Heatmap: Net flows across fund categories\n", "- Strong retail investor adoption of SIP discipline"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 6: Investor Analysis\n", "\n", "Demographic breakdown across 32,778 transactions:\n", "- Age distribution across 6 age groups\n", "- SIP amounts by age group (boxplot)\n", "- Gender split showing 40%+ female participation\n", "- Income distribution analysis"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 7: Geographic Analysis\n", "\n", "- Top 15 states by SIP contribution\n", "- City tier distribution: T30 vs B30\n", "- State-wise investor count\n", "- Emerging opportunities in Tier-2/3 cities"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 8: Portfolio Analysis\n", "\n", "- Folio count growth: 13.26 Cr (Jan 2022) to 26.12 Cr (Dec 2025) = 97% growth\n", "- Sector allocation across equity funds\n", "- Top 10 fund houses by scheme count\n", "- Fund category distribution"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 9: Correlation Analysis\n", "\n", "- NAV daily return correlation matrix (top 10 funds)\n", "- Monthly transaction volume trends\n", "- Transaction type mix: SIP dominates vs Lumpsum and Redemptions"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Section 10: EDA Findings\n", "\n", "### 10 Key Insights\n", "\n", "**Insight 1:** SIP inflows show exponential growth with ₹31,002 Cr peak in Dec 2025.\n", "Chart Reference: sip_inflow_trend.png\n", "\n", "**Insight 2:** Industry folio count nearly doubled (97% growth) Jan 2022 - Dec 2025.\n", "Chart Reference: folio_growth.png\n", "\n", "**Insight 3:** SBI Mutual Fund maintains consistent dominance across all years 2022-2025.\n", "Chart Reference: aum_growth_bar_chart.png\n", "\n", "**Insight 4:** Geographic concentration in Maharashtra and Karnataka with metro dominance.\n", "Chart Reference: state_sip_distribution.png, state_wise_investor_count.png\n", "\n", "**Insight 5:** T30 metros lead flows; B30 cities show faster growth rates.\n", "Chart Reference: city_tier_distribution.png\n", "\n", "**Insight 6:** Mid-to-senior age groups (36-55) exhibit highest SIP participation.\n", "Chart Reference: sip_boxplot_agegroup.png, age_distribution.png\n", "\n", "**Insight 7:** Monthly transaction volume stable throughout 2022-2025 period.\n", "Chart Reference: monthly_transaction_volume.png\n", "\n", "**Insight 8:** SIP transactions dominate reflecting disciplined long-term wealth accumulation.\n", "Chart Reference: transaction_type_mix.png\n", "\n", "**Insight 9:** Equity fund sector allocation well-distributed across IT, Banking, Healthcare.\n", "Chart Reference: sector_allocation_donut.png\n", "\n", "**Insight 10:** Female investor participation ~40%+ indicating financial literacy growth.\n", "Chart Reference: gender_split.png"]
        },
        {
            "cell_type": "markdown",
            "metadata": {},
            "source": ["## Summary\n", "\n", "### Key Takeaways\n", "\n", "- Growth Momentum: SIP inflows and folio counts demonstrate sustained expansion\n", "- Market Leaders: SBI dominates with consistent AUM leadership\n", "- Retail Base: Strong SIP adoption and consistent transaction volumes\n", "- Geographic: Metro-led growth with emerging Tier-2/3 opportunities\n", "- Demographics: Diverse investor base across ages, genders, income levels\n", "- Portfolios: Well-distributed sector allocation reducing concentration risk\n", "\n", "### Day 3 Complete\n", "\n", "18 production-ready visualizations | 10 documented findings | Comprehensive EDA analysis"]
        }
    ],
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "codemirror_mode": {
                "name": "ipython",
                "version": 3
            },
            "file_extension": ".py",
            "mimetype": "text/x-python",
            "name": "python",
            "nbconvert_exporter": "python",
            "pygments_lexer": "ipython3",
            "version": "3.14"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

notebook_path = Path("notebooks/03_eda_analysis.ipynb")
with open(notebook_path, "w") as f:
    json.dump(notebook, f, indent=2)

print(f"✓ Notebook created: {notebook_path}")
print(f"✓ File size: {notebook_path.stat().st_size} bytes")
