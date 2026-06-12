-- Top 5 funds by AUM
SELECT fund_house, SUM(aum_crore) AS total_aum_crore
FROM fact_aum
GROUP BY fund_house
ORDER BY total_aum_crore DESC
LIMIT 5;

-- Average NAV per month
SELECT substr(date, 1, 7) AS month, AVG(nav) AS avg_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

-- SIP YoY growth
WITH sip_by_year AS (
    SELECT substr(transaction_date, 1, 4) AS year,
           SUM(amount_inr) AS total_sip
    FROM fact_transactions
    WHERE transaction_type = 'SIP'
    GROUP BY year
)
SELECT year,
       total_sip,
       total_sip - LAG(total_sip) OVER (ORDER BY year) AS yoy_growth
FROM sip_by_year
ORDER BY year;

-- Transactions by state
SELECT state,
       COUNT(*) AS transaction_count,
       SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY transaction_count DESC;

-- Funds with expense_ratio < 1%
SELECT fp.amfi_code,
       df.scheme_name,
       df.fund_house,
       fp.expense_ratio_pct
FROM fact_performance fp
JOIN dim_fund df ON fp.amfi_code = df.amfi_code
WHERE fp.expense_ratio_pct < 1.0
ORDER BY fp.expense_ratio_pct ASC;

-- Top fund houses by average return
SELECT df.fund_house,
       AVG(fp.return_1yr_pct) AS avg_return_1yr
FROM fact_performance fp
JOIN dim_fund df ON fp.amfi_code = df.amfi_code
GROUP BY df.fund_house
ORDER BY avg_return_1yr DESC
LIMIT 10;

-- Highest Sharpe ratio funds
SELECT df.amfi_code,
       df.scheme_name,
       df.fund_house,
       fp.sharpe_ratio
FROM fact_performance fp
JOIN dim_fund df ON fp.amfi_code = df.amfi_code
ORDER BY fp.sharpe_ratio DESC
LIMIT 10;

-- Monthly transaction volume
SELECT substr(transaction_date, 1, 7) AS month,
       COUNT(*) AS transaction_count,
       SUM(amount_inr) AS total_transaction_amount
FROM fact_transactions
GROUP BY month
ORDER BY month;

-- State-wise SIP contribution
SELECT state,
       SUM(amount_inr) AS sip_amount_inr
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY state
ORDER BY sip_amount_inr DESC;

-- Most popular fund categories
SELECT df.category,
       COUNT(ft.transaction_id) AS transaction_count
FROM fact_transactions ft
JOIN dim_fund df ON ft.amfi_code = df.amfi_code
GROUP BY df.category
ORDER BY transaction_count DESC
LIMIT 10;
