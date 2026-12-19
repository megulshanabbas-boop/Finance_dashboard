
-- Query 1: Total Income and Expenses for a User in a Month

SELECT
    user_id,
    strftime('%m', date) AS month,
    strftime('%Y', date) AS year,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            ELSE 0
        END
    ) AS total_income,

    SUM(
        CASE
            WHEN transaction_type = 'expense'
            THEN amount
            ELSE 0
        END
    ) AS total_expenses

FROM tracker_transaction

WHERE user_id = 1
  AND strftime('%m', date) = '12'
  AND strftime('%Y', date) = '2026'

GROUP BY user_id, month, year;


-- Query 2: Calculate Total Balance of a User

SELECT
    user_id,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            ELSE 0
        END
    ) AS total_income,

    SUM(
        CASE
            WHEN transaction_type = 'expense'
            THEN amount
            ELSE 0
        END
    ) AS total_expenses,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            WHEN transaction_type = 'expense'
            THEN -amount
            ELSE 0
        END
    ) AS balance

FROM tracker_transaction

WHERE user_id = 1

GROUP BY user_id;


-- Query 2: Calculate Total Balance of a User

SELECT
    user_id,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            ELSE 0
        END
    ) AS total_income,

    SUM(
        CASE
            WHEN transaction_type = 'expense'
            THEN amount
            ELSE 0
        END
    ) AS total_expenses,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            WHEN transaction_type = 'expense'
            THEN -amount
            ELSE 0
        END
    ) AS balance

FROM tracker_transaction

WHERE user_id = 1

GROUP BY user_id;


-- Query 3: Total Spending by Category

SELECT
    category_id,
    SUM(amount) AS total_spending

FROM tracker_transaction

WHERE user_id = 1
  AND transaction_type = 'expense'

GROUP BY category_id

ORDER BY total_spending DESC;


-- Query 4: Monthly Income vs Expense Trend

SELECT
    strftime('%Y', date) AS year,
    strftime('%m', date) AS month,

    SUM(
        CASE
            WHEN transaction_type = 'income'
            THEN amount
            ELSE 0
        END
    ) AS total_income,

    SUM(
        CASE
            WHEN transaction_type = 'expense'
            THEN amount
            ELSE 0
        END
    ) AS total_expenses

FROM tracker_transaction

WHERE user_id = 1

GROUP BY year, month

ORDER BY year, month;


-- Query 5: Budget vs Actual Spending

SELECT
    b.category_id,
    b.month,
    b.year,
    b.monthly_limit,

    COALESCE(SUM(t.amount), 0) AS actual_spending,

    CASE
        WHEN COALESCE(SUM(t.amount), 0) >= b.monthly_limit
        THEN 'Over Budget'
        WHEN COALESCE(SUM(t.amount), 0) >= b.monthly_limit * 0.8
        THEN 'Near Budget Limit'
        ELSE 'Within Budget'
    END AS budget_status

FROM tracker_budget b

LEFT JOIN tracker_transaction t
    ON b.category_id = t.category_id
    AND b.user_id = t.user_id
    AND strftime('%m', t.date) = printf('%02d', b.month)
    AND strftime('%Y', t.date) = CAST(b.year AS TEXT)
    AND t.transaction_type = 'expense'

WHERE b.user_id = 1

GROUP BY
    b.category_id,
    b.month,
    b.year,
    b.monthly_limit

ORDER BY b.year, b.month;


-- Query 6: Search Transactions by Date Range and Category

SELECT
    t.id,
    t.user_id,
    c.name AS category,
    t.transaction_type,
    t.amount,
    t.date,
    t.description

FROM tracker_transaction t

JOIN tracker_category c
    ON t.category_id = c.id

WHERE t.user_id = 1
  AND t.date BETWEEN '2026-12-01' AND '2026-12-31'
  AND c.id = 1

ORDER BY t.date;

