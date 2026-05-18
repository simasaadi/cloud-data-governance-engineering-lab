# Informatica-Style ETL Mapping Design

## Mapping Name

`m_cloud_governance_customer_transaction_pipeline`

## Design Pattern

This design follows a typical Informatica mapping pattern:

```text
Source
  -> Expression Transformation
  -> Lookup Transformation
  -> Router Transformation
  -> Aggregator Transformation
  -> Target
  -> Exception Target
Informatica-Style Components
ComponentInformatica EquivalentPurpose
Bronze source tables/filesSource transformationRead raw customer and transaction extracts
Standardization logicExpression transformationTrim fields, cast data types, standardize formats
Reference validationLookup transformationValidate customer IDs and controlled values
Rule-based routingRouter transformationSplit valid and invalid records
Summary metricsAggregator transformationProduce customer-level reporting totals
Curated tablesTarget transformationLoad clean records into silver/gold layers
Exception tablesReject targetStore failed records with rule ID and issue reason
Mapping Flow
bronze_customers
  -> exp_standardize_customer
  -> rtr_customer_quality_rules
  -> silver_customers
  -> customer_exception_records

bronze_transactions
  -> exp_standardize_transaction
  -> lkp_customer_reference
  -> rtr_transaction_quality_rules
  -> silver_transactions
  -> transaction_exception_records

silver_customers + silver_transactions
  -> agg_customer_activity
  -> gold_customer_activity
  -> reconciliation_summary
Transformation Rules
Rule IDTransformation AreaLogic
CUST_001Customer keycustomer_id must not be null
CUST_002Customer emailemail must be lowercase and match valid email pattern
CUST_003Customer provinceprovince must match approved Canadian province codes
TXN_001Transaction keytransaction_id must not be null and must be unique
TXN_002Customer lookuptransaction customer_id must exist in silver_customers
TXN_003Transaction amountamount must be greater than or equal to zero
TXN_004Transaction datetransaction_date must be valid and not future-dated
TXN_005Transaction typetransaction_type must match approved business values
Exception Handling

Records that fail critical rules should be routed to exception outputs with:

source system
source record identifier
failed rule ID
failed rule description
severity
load timestamp
recommended steward action
Audit Evidence

Each pipeline run should produce:

source row counts
target row counts
rejected record counts
rule-level pass/fail results
reconciliation summary
timestamped run log
