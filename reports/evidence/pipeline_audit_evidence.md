# Pipeline Audit Evidence Report

Generated at: 2026-05-12T18:20:22

## Build outputs

- DuckDB database: `data/processed/governance_lab.duckdb`
- Gold customer table: `data/processed/gold_customer_360.csv`
- Governance risk summary: `data/processed/gold_governance_risk_summary.csv`
- Data quality results: `reports/evidence/data_quality_results.csv`

## Data quality result

- Total checks: 12
- Passed checks: 1
- Failed checks: 11
- Quality pass rate: 8.33%

## Row counts by layer

| Table | Row count |
|---|---:|
| bronze.customers | 500 |
| silver.customers | 485 |
| bronze.accounts | 650 |
| silver.accounts | 611 |
| bronze.transactions | 3000 |
| silver.transactions | 2814 |
| bronze.service_requests | 350 |
| silver.service_requests | 337 |
| gold.customer_360 | 485 |
| gold.governance_risk_summary | 20 |

## Governance interpretation

The raw layer intentionally contains quality issues. The silver layer applies validation, standardization, duplicate handling, and referential-integrity controls. The gold layer provides governance-ready outputs for quality monitoring, risk review, stewardship, and access-control analysis.