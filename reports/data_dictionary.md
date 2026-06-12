# Bluestock Mutual Fund Analytics Data Dictionary

## Raw and Processed Datasets

### `data/raw/02_nav_history.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Unique AMFI scheme identifier | 02_nav_history.csv |
| date | Date | NAV record date | 02_nav_history.csv |
| nav | Real | Net asset value for the scheme on the given date | 02_nav_history.csv |

### `data/processed/cleaned_nav_history.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Unique AMFI scheme identifier | 02_nav_history.csv |
| date | Date | Daily NAV date after continuous calendar reindexing | 02_nav_history.csv |
| nav | Real | Forward-filled NAV value for weekends and holidays | 02_nav_history.csv |

### `data/raw/08_investor_transactions.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| investor_id | Text | Unique investor identifier | 08_investor_transactions.csv |
| transaction_date | Date | Date of investor transaction | 08_investor_transactions.csv |
| amfi_code | Integer | AMFI scheme identifier for the transaction | 08_investor_transactions.csv |
| transaction_type | Text | Transaction type (SIP, Lumpsum, Redemption) | 08_investor_transactions.csv |
| amount_inr | Real | Transaction value in INR | 08_investor_transactions.csv |
| state | Text | Investor state | 08_investor_transactions.csv |
| city | Text | Investor city | 08_investor_transactions.csv |
| city_tier | Text | Tier classification for the city | 08_investor_transactions.csv |
| age_group | Text | Investor age group bucket | 08_investor_transactions.csv |
| gender | Text | Investor gender | 08_investor_transactions.csv |
| annual_income_lakh | Real | Investor annual income in lakhs | 08_investor_transactions.csv |
| payment_mode | Text | Payment mode used | 08_investor_transactions.csv |
| kyc_status | Text | KYC verification status | 08_investor_transactions.csv |

### `data/processed/cleaned_investor_transactions.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| investor_id | Text | Unique investor identifier | 08_investor_transactions.csv |
| transaction_date | Date | Parsed transaction date | 08_investor_transactions.csv |
| amfi_code | Integer | AMFI scheme identifier | 08_investor_transactions.csv |
| transaction_type | Text | Standardized transaction type | 08_investor_transactions.csv |
| amount_inr | Real | Validated transaction amount | 08_investor_transactions.csv |
| state | Text | Investor state | 08_investor_transactions.csv |
| city | Text | Investor city | 08_investor_transactions.csv |
| city_tier | Text | City tier classification | 08_investor_transactions.csv |
| age_group | Text | Investor age bucket | 08_investor_transactions.csv |
| gender | Text | Investor gender | 08_investor_transactions.csv |
| annual_income_lakh | Real | Investor annual income in lakhs | 08_investor_transactions.csv |
| payment_mode | Text | Payment mode used | 08_investor_transactions.csv |
| kyc_status | Text | Validated KYC status | 08_investor_transactions.csv |

### `data/raw/07_scheme_performance.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Unique AMFI scheme identifier | 07_scheme_performance.csv |
| scheme_name | Text | Scheme display name | 07_scheme_performance.csv |
| fund_house | Text | Asset management company name | 07_scheme_performance.csv |
| category | Text | Primary fund category | 07_scheme_performance.csv |
| plan | Text | Plan type (Regular, Direct) | 07_scheme_performance.csv |
| return_1yr_pct | Real | One-year scheme return percent | 07_scheme_performance.csv |
| return_3yr_pct | Real | Three-year scheme return percent | 07_scheme_performance.csv |
| return_5yr_pct | Real | Five-year scheme return percent | 07_scheme_performance.csv |
| benchmark_3yr_pct | Real | Three-year benchmark return percent | 07_scheme_performance.csv |
| alpha | Real | Fund alpha | 07_scheme_performance.csv |
| beta | Real | Fund beta | 07_scheme_performance.csv |
| sharpe_ratio | Real | Sharpe ratio | 07_scheme_performance.csv |
| sortino_ratio | Real | Sortino ratio | 07_scheme_performance.csv |
| std_dev_ann_pct | Real | Annualized standard deviation percent | 07_scheme_performance.csv |
| max_drawdown_pct | Real | Maximum drawdown percent | 07_scheme_performance.csv |
| aum_crore | Real | Assets under management in crore INR | 07_scheme_performance.csv |
| expense_ratio_pct | Real | Expense ratio percent | 07_scheme_performance.csv |
| morningstar_rating | Integer | Morningstar star rating | 07_scheme_performance.csv |
| risk_grade | Text | Risk classification | 07_scheme_performance.csv |

### `data/processed/cleaned_scheme_performance.csv`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Unique AMFI scheme identifier | 07_scheme_performance.csv |
| scheme_name | Text | Scheme display name | 07_scheme_performance.csv |
| fund_house | Text | Asset management company name | 07_scheme_performance.csv |
| category | Text | Primary fund category | 07_scheme_performance.csv |
| plan | Text | Plan type | 07_scheme_performance.csv |
| return_1yr_pct | Real | One-year return percent | 07_scheme_performance.csv |
| return_3yr_pct | Real | Three-year return percent | 07_scheme_performance.csv |
| return_5yr_pct | Real | Five-year return percent | 07_scheme_performance.csv |
| benchmark_3yr_pct | Real | Three-year benchmark return percent | 07_scheme_performance.csv |
| alpha | Real | Alpha value | 07_scheme_performance.csv |
| beta | Real | Beta value | 07_scheme_performance.csv |
| sharpe_ratio | Real | Sharpe ratio | 07_scheme_performance.csv |
| sortino_ratio | Real | Sortino ratio | 07_scheme_performance.csv |
| std_dev_ann_pct | Real | Annualized volatility percent | 07_scheme_performance.csv |
| max_drawdown_pct | Real | Maximum drawdown percent | 07_scheme_performance.csv |
| aum_crore | Real | AUM in crore INR | 07_scheme_performance.csv |
| expense_ratio_pct | Real | Expense ratio percent | 07_scheme_performance.csv |
| morningstar_rating | Integer | Morningstar rating | 07_scheme_performance.csv |
| risk_grade | Text | Risk classification | 07_scheme_performance.csv |

## Star Schema Tables

### `dim_fund`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Primary fund identifier | 01_fund_master.csv |
| fund_house | Text | Fund house / AMC name | 01_fund_master.csv |
| scheme_name | Text | Scheme display name | 01_fund_master.csv |
| category | Text | Fund category | 01_fund_master.csv |
| sub_category | Text | Fund sub-category | 01_fund_master.csv |
| plan | Text | Plan type | 01_fund_master.csv |
| launch_date | Text | Scheme launch date | 01_fund_master.csv |
| benchmark | Text | Benchmark index name | 01_fund_master.csv |
| expense_ratio_pct | Real | Scheme expense ratio | 01_fund_master.csv |
| exit_load_pct | Real | Exit load percent | 01_fund_master.csv |
| min_sip_amount | Integer | Minimum SIP amount | 01_fund_master.csv |
| min_lumpsum_amount | Integer | Minimum lumpsum amount | 01_fund_master.csv |
| fund_manager | Text | Name of fund manager | 01_fund_master.csv |
| risk_category | Text | Risk classification | 01_fund_master.csv |
| sebi_category_code | Text | SEBI category code | 01_fund_master.csv |

### `dim_date`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| date | Text | Calendar date key | generated from data ranges |
| year | Integer | Calendar year | generated from data ranges |
| quarter | Integer | Calendar quarter | generated from data ranges |
| month | Integer | Calendar month | generated from data ranges |
| day | Integer | Day of month | generated from data ranges |
| weekday | Text | Day of week name | generated from data ranges |

### `fact_nav`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| amfi_code | Integer | Foreign key to fund dimension | cleaned_nav_history.csv |
| date | Text | Foreign key to date dimension | cleaned_nav_history.csv |
| nav | Real | Scheme NAV value | cleaned_nav_history.csv |

### `fact_transactions`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| transaction_id | Integer | Fact table surrogate key | generated during SQLite load |
| investor_id | Text | Unique investor identifier | cleaned_investor_transactions.csv |
| amfi_code | Integer | Foreign key to fund dimension | cleaned_investor_transactions.csv |
| transaction_date | Text | Foreign key to date dimension | cleaned_investor_transactions.csv |
| transaction_type | Text | Transaction category | cleaned_investor_transactions.csv |
| amount_inr | Real | Transaction amount in INR | cleaned_investor_transactions.csv |
| state | Text | Investor state | cleaned_investor_transactions.csv |
| city | Text | Investor city | cleaned_investor_transactions.csv |
| city_tier | Text | City tier | cleaned_investor_transactions.csv |
| age_group | Text | Age bucket | cleaned_investor_transactions.csv |
| gender | Text | Investor gender | cleaned_investor_transactions.csv |
| annual_income_lakh | Real | Annual income in lakhs | cleaned_investor_transactions.csv |
| payment_mode | Text | Payment mode | cleaned_investor_transactions.csv |
| kyc_status | Text | KYC status | cleaned_investor_transactions.csv |

### `fact_performance`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| performance_id | Integer | Fact table surrogate key | generated during SQLite load |
| amfi_code | Integer | Foreign key to fund dimension | cleaned_scheme_performance.csv |
| load_date | Text | ETL load date to date dimension | generated during SQLite load |
| return_1yr_pct | Real | One-year return percent | cleaned_scheme_performance.csv |
| return_3yr_pct | Real | Three-year return percent | cleaned_scheme_performance.csv |
| return_5yr_pct | Real | Five-year return percent | cleaned_scheme_performance.csv |
| benchmark_3yr_pct | Real | Benchmark return percent | cleaned_scheme_performance.csv |
| alpha | Real | Alpha metric | cleaned_scheme_performance.csv |
| beta | Real | Beta metric | cleaned_scheme_performance.csv |
| sharpe_ratio | Real | Sharpe ratio | cleaned_scheme_performance.csv |
| sortino_ratio | Real | Sortino ratio | cleaned_scheme_performance.csv |
| std_dev_ann_pct | Real | Annualized volatility percent | cleaned_scheme_performance.csv |
| max_drawdown_pct | Real | Maximum drawdown percent | cleaned_scheme_performance.csv |
| aum_crore | Real | AUM in crore INR | cleaned_scheme_performance.csv |
| expense_ratio_pct | Real | Expense ratio percent | cleaned_scheme_performance.csv |
| morningstar_rating | Integer | Morningstar rating | cleaned_scheme_performance.csv |
| risk_grade | Text | Risk grade | cleaned_scheme_performance.csv |

### `fact_aum`
| Column | Data Type | Business Definition | Source Dataset |
|---|---|---|---|
| aum_id | Integer | Fact table surrogate key | generated during SQLite load |
| date | Text | Foreign key to date dimension | 03_aum_by_fund_house.csv |
| fund_house | Text | Fund house name | 03_aum_by_fund_house.csv |
| aum_lakh_crore | Real | AUM in lakh crore | 03_aum_by_fund_house.csv |
| aum_crore | Real | AUM in crore | 03_aum_by_fund_house.csv |
| num_schemes | Integer | Number of schemes reported | 03_aum_by_fund_house.csv |
