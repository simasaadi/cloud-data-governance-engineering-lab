# Source-to-Target Mapping

## Mapping Name

`m_cloud_governance_customer_transaction_pipeline`

## Business Purpose

Prepare governed customer and transaction data for reporting, data quality monitoring, access control review, and audit evidence.

## Source-to-Target Mapping Matrix

| Source Layer | Source Field | Target Layer | Target Field | Transformation Logic | Validation Rule |
|---|---|---|---|---|---|
| bronze_customers | customer_id | silver_customers | customer_id | Trim, cast to string | Required, unique |
| bronze_customers | full_name | silver_customers | customer_name | Trim, standardize spacing | Required |
| bronze_customers | email | silver_customers | email | Lowercase, trim | Valid email pattern |
| bronze_customers | province | silver_customers | province | Uppercase, standardize code | Approved province list |
| bronze_transactions | transaction_id | silver_transactions | transaction_id | Trim, cast to string | Required, unique |
| bronze_transactions | customer_id | silver_transactions | customer_id | Lookup against silver_customers | Referential integrity |
| bronze_transactions | transaction_date | silver_transactions | transaction_date | Cast to date | Valid date, not future-dated |
| bronze_transactions | amount | silver_transactions | transaction_amount | Cast to decimal | Must be non-negative |
| bronze_transactions | transaction_type | silver_transactions | transaction_type | Standardize category values | Approved transaction types |
| silver_transactions | transaction_amount | gold_customer_activity | total_transaction_amount | Aggregate by customer | Reconciliation required |
| silver_transactions | transaction_id | gold_customer_activity | transaction_count | Count transactions by customer | Row count reconciliation |

## Critical Controls

| Control | Purpose |
|---|---|
| Completeness checks | Confirm required business keys are populated |
| Validity checks | Confirm values follow expected formats |
| Uniqueness checks | Prevent duplicate customer and transaction keys |
| Referential integrity checks | Confirm transactions connect to valid customers |
| Reconciliation checks | Compare source counts and totals against target outputs |
| Exception handling | Route failed records for review instead of silently loading them |
