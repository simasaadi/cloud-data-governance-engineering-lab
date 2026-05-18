# Data Quality Validation Matrix

| Rule ID | Dataset | Field | DQ Dimension | Rule Logic | Severity | Steward Action |
|---|---|---|---|---|---|---|
| CUST_001 | customers | customer_id | Completeness | customer_id must not be null | Critical | Reject record and investigate source extract |
| CUST_002 | customers | customer_id | Uniqueness | customer_id must be unique | Critical | Route duplicate records to steward review |
| CUST_003 | customers | email | Validity | email must match standard email format | High | Flag for correction before trusted reporting |
| CUST_004 | customers | province | Validity | province must match approved province code list | Medium | Standardize or confirm with source owner |
| TXN_001 | transactions | transaction_id | Completeness | transaction_id must not be null | Critical | Reject record |
| TXN_002 | transactions | transaction_id | Uniqueness | transaction_id must be unique | Critical | Investigate duplicate transaction |
| TXN_003 | transactions | customer_id | Consistency | customer_id must exist in customer table | Critical | Route to exception table |
| TXN_004 | transactions | amount | Validity | amount must be greater than or equal to zero | High | Review source transaction |
| TXN_005 | transactions | transaction_date | Timeliness | transaction_date must not be future-dated | High | Validate date entry or extract logic |
| TXN_006 | transactions | transaction_type | Validity | transaction_type must match approved values | Medium | Map to standard transaction category |

## Reporting Readiness Rule

A reporting output should not be marked trusted if any critical data quality rule fails without documented business approval or remediation.
