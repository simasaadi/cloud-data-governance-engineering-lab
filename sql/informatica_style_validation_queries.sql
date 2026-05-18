-- Informatica-style SQL validation examples
-- These checks document the validation logic that would support ETL mapping and reconciliation.

-- 1. Required customer key
SELECT *
FROM bronze_customers
WHERE customer_id IS NULL
   OR TRIM(customer_id) = '';

-- 2. Duplicate customer key
SELECT customer_id, COUNT(*) AS record_count
FROM bronze_customers
GROUP BY customer_id
HAVING COUNT(*) > 1;

-- 3. Invalid email pattern
SELECT *
FROM bronze_customers
WHERE email IS NULL
   OR email NOT LIKE '%@%.%';

-- 4. Invalid province values
SELECT *
FROM bronze_customers
WHERE province NOT IN ('AB','BC','MB','NB','NL','NS','NT','NU','ON','PE','QC','SK','YT');

-- 5. Required transaction key
SELECT *
FROM bronze_transactions
WHERE transaction_id IS NULL
   OR TRIM(transaction_id) = '';

-- 6. Transaction customer_id not found in customer reference
SELECT t.*
FROM bronze_transactions t
LEFT JOIN silver_customers c
    ON t.customer_id = c.customer_id
WHERE c.customer_id IS NULL;

-- 7. Invalid transaction amount
SELECT *
FROM bronze_transactions
WHERE amount < 0
   OR amount IS NULL;

-- 8. Future-dated transactions
SELECT *
FROM bronze_transactions
WHERE transaction_date > CURRENT_DATE;

-- 9. Source-to-target reconciliation by row count
SELECT 'bronze_transactions' AS asset_name, COUNT(*) AS row_count
FROM bronze_transactions
UNION ALL
SELECT 'silver_transactions' AS asset_name, COUNT(*) AS row_count
FROM silver_transactions;

-- 10. Source-to-target reconciliation by transaction amount
SELECT SUM(amount) AS source_total_amount
FROM bronze_transactions;

SELECT SUM(transaction_amount) AS target_total_amount
FROM silver_transactions;
