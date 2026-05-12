"""
Build the bronze, silver, and gold layers for the Cloud Data Governance Engineering Lab.

This script creates:
- DuckDB database
- bronze raw tables
- silver validated tables
- gold governance-ready tables
- data quality results
- audit evidence exports
"""

from pathlib import Path
from datetime import datetime

import duckdb
import pandas as pd


RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")
EVIDENCE_DIR = Path("reports/evidence")

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = PROCESSED_DIR / "governance_lab.duckdb"


def load_raw_csvs() -> dict[str, pd.DataFrame]:
    return {
        "customers": pd.read_csv(RAW_DIR / "customers.csv"),
        "accounts": pd.read_csv(RAW_DIR / "accounts.csv"),
        "transactions": pd.read_csv(RAW_DIR / "transactions.csv"),
        "service_requests": pd.read_csv(RAW_DIR / "service_requests.csv"),
    }


def create_bronze_layer(con: duckdb.DuckDBPyConnection, dataframes: dict[str, pd.DataFrame]) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS bronze")

    for table_name, df in dataframes.items():
        con.register(f"{table_name}_df", df)
        con.execute(f"CREATE OR REPLACE TABLE bronze.{table_name} AS SELECT * FROM {table_name}_df")


def create_silver_layer(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS silver")

    con.execute("""
        CREATE OR REPLACE TABLE silver.customers AS
        WITH ranked AS (
            SELECT
                *,
                ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY record_created_at) AS duplicate_rank
            FROM bronze.customers
        )
        SELECT
            customer_id,
            first_name,
            last_name,
            email,
            province,
            date_of_birth,
            risk_segment,
            marketing_consent,
            source_system,
            record_created_at
        FROM ranked
        WHERE duplicate_rank = 1
          AND customer_id IS NOT NULL
          AND email IS NOT NULL
          AND province IN ('ON', 'BC', 'AB', 'QC', 'NS', 'MB', 'SK')
          AND risk_segment IN ('Low', 'Medium', 'High')
    """)

    con.execute("""
        CREATE OR REPLACE TABLE silver.accounts AS
        SELECT
            a.account_id,
            a.customer_id,
            a.product_type,
            a.account_status,
            a.open_date,
            a.current_balance,
            a.source_system
        FROM bronze.accounts a
        INNER JOIN silver.customers c
            ON a.customer_id = c.customer_id
        WHERE a.account_id IS NOT NULL
          AND a.customer_id IS NOT NULL
          AND a.account_status IN ('Active', 'Closed', 'Suspended', 'PendingReview')
          AND a.current_balance >= 0
    """)

    con.execute("""
        CREATE OR REPLACE TABLE silver.transactions AS
        SELECT
            t.transaction_id,
            t.account_id,
            t.transaction_type,
            t.transaction_amount,
            t.transaction_date,
            t.channel,
            t.source_system
        FROM bronze.transactions t
        INNER JOIN silver.accounts a
            ON t.account_id = a.account_id
        WHERE t.transaction_id IS NOT NULL
          AND t.account_id IS NOT NULL
          AND t.transaction_amount IS NOT NULL
          AND t.transaction_amount > 0
          AND t.transaction_type IN ('Payment', 'Withdrawal', 'Deposit', 'ClaimPayment', 'Adjustment')
    """)

    con.execute("""
        CREATE OR REPLACE TABLE silver.service_requests AS
        SELECT
            r.request_id,
            r.customer_id,
            r.request_type,
            r.request_status,
            r.priority,
            r.created_date,
            r.assigned_steward_group,
            r.contains_sensitive_data
        FROM bronze.service_requests r
        INNER JOIN silver.customers c
            ON r.customer_id = c.customer_id
        WHERE r.request_id IS NOT NULL
          AND r.customer_id IS NOT NULL
          AND r.request_status IN ('Open', 'InProgress', 'Resolved', 'Closed', 'Escalated')
          AND r.priority IN ('Low', 'Medium', 'High', 'Critical')
    """)


def create_gold_layer(con: duckdb.DuckDBPyConnection) -> None:
    con.execute("CREATE SCHEMA IF NOT EXISTS gold")

    con.execute("""
        CREATE OR REPLACE TABLE gold.customer_360 AS
        SELECT
            c.customer_id,
            c.province,
            c.risk_segment,
            c.marketing_consent,
            COUNT(DISTINCT a.account_id) AS account_count,
            ROUND(COALESCE(SUM(a.current_balance), 0), 2) AS total_balance,
            COUNT(DISTINCT t.transaction_id) AS transaction_count,
            ROUND(COALESCE(SUM(t.transaction_amount), 0), 2) AS transaction_value,
            COUNT(DISTINCT r.request_id) AS service_request_count,
            SUM(CASE WHEN r.request_status IN ('Open', 'InProgress', 'Escalated') THEN 1 ELSE 0 END) AS open_service_request_count,
            MAX(CASE WHEN r.contains_sensitive_data = 'Y' THEN 1 ELSE 0 END) AS has_sensitive_request
        FROM silver.customers c
        LEFT JOIN silver.accounts a
            ON c.customer_id = a.customer_id
        LEFT JOIN silver.transactions t
            ON a.account_id = t.account_id
        LEFT JOIN silver.service_requests r
            ON c.customer_id = r.customer_id
        GROUP BY
            c.customer_id,
            c.province,
            c.risk_segment,
            c.marketing_consent
    """)

    con.execute("""
        CREATE OR REPLACE TABLE gold.governance_risk_summary AS
        SELECT
            province,
            risk_segment,
            COUNT(*) AS customer_count,
            ROUND(AVG(account_count), 2) AS avg_accounts_per_customer,
            ROUND(SUM(total_balance), 2) AS total_balance,
            SUM(open_service_request_count) AS open_service_requests,
            SUM(has_sensitive_request) AS customers_with_sensitive_requests
        FROM gold.customer_360
        GROUP BY province, risk_segment
        ORDER BY province, risk_segment
    """)


def run_quality_checks(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    checks = []

    def add_check(rule_id: str, layer: str, table_name: str, dimension: str, rule_description: str, failed_records: int, total_records: int) -> None:
        checks.append(
            {
                "run_timestamp": datetime.now().isoformat(timespec="seconds"),
                "rule_id": rule_id,
                "layer": layer,
                "table_name": table_name,
                "quality_dimension": dimension,
                "rule_description": rule_description,
                "failed_records": failed_records,
                "total_records": total_records,
                "status": "PASS" if failed_records == 0 else "FAIL",
            }
        )

    def scalar(sql: str) -> int:
        return int(con.execute(sql).fetchone()[0])

    add_check(
        "BRZ-001",
        "bronze",
        "customers",
        "Completeness",
        "Raw customer file must contain records.",
        0 if scalar("SELECT COUNT(*) FROM bronze.customers") > 0 else 1,
        scalar("SELECT COUNT(*) FROM bronze.customers"),
    )

    add_check(
        "CUS-001",
        "bronze",
        "customers",
        "Uniqueness",
        "Customer ID must be unique.",
        scalar("SELECT COUNT(*) - COUNT(DISTINCT customer_id) FROM bronze.customers"),
        scalar("SELECT COUNT(*) FROM bronze.customers"),
    )

    add_check(
        "CUS-002",
        "bronze",
        "customers",
        "Completeness",
        "Customer email must not be missing.",
        scalar("SELECT COUNT(*) FROM bronze.customers WHERE email IS NULL"),
        scalar("SELECT COUNT(*) FROM bronze.customers"),
    )

    add_check(
        "CUS-003",
        "bronze",
        "customers",
        "Validity",
        "Province must use an approved Canadian province code in scope.",
        scalar("SELECT COUNT(*) FROM bronze.customers WHERE province NOT IN ('ON', 'BC', 'AB', 'QC', 'NS', 'MB', 'SK')"),
        scalar("SELECT COUNT(*) FROM bronze.customers"),
    )

    add_check(
        "CUS-004",
        "bronze",
        "customers",
        "Validity",
        "Risk segment must be Low, Medium, or High.",
        scalar("SELECT COUNT(*) FROM bronze.customers WHERE risk_segment NOT IN ('Low', 'Medium', 'High')"),
        scalar("SELECT COUNT(*) FROM bronze.customers"),
    )

    add_check(
        "ACC-001",
        "bronze",
        "accounts",
        "Referential integrity",
        "Account customer_id must exist in the validated customer table.",
        scalar("""
            SELECT COUNT(*)
            FROM bronze.accounts a
            LEFT JOIN silver.customers c
                ON a.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
        """),
        scalar("SELECT COUNT(*) FROM bronze.accounts"),
    )

    add_check(
        "ACC-002",
        "bronze",
        "accounts",
        "Validity",
        "Current balance must not be negative.",
        scalar("SELECT COUNT(*) FROM bronze.accounts WHERE current_balance < 0"),
        scalar("SELECT COUNT(*) FROM bronze.accounts"),
    )

    add_check(
        "TXN-001",
        "bronze",
        "transactions",
        "Referential integrity",
        "Transaction account_id must exist in the validated account table.",
        scalar("""
            SELECT COUNT(*)
            FROM bronze.transactions t
            LEFT JOIN silver.accounts a
                ON t.account_id = a.account_id
            WHERE a.account_id IS NULL
        """),
        scalar("SELECT COUNT(*) FROM bronze.transactions"),
    )

    add_check(
        "TXN-002",
        "bronze",
        "transactions",
        "Completeness",
        "Transaction amount must not be missing.",
        scalar("SELECT COUNT(*) FROM bronze.transactions WHERE transaction_amount IS NULL"),
        scalar("SELECT COUNT(*) FROM bronze.transactions"),
    )

    add_check(
        "TXN-003",
        "bronze",
        "transactions",
        "Validity",
        "Transaction type must use an approved value.",
        scalar("""
            SELECT COUNT(*)
            FROM bronze.transactions
            WHERE transaction_type NOT IN ('Payment', 'Withdrawal', 'Deposit', 'ClaimPayment', 'Adjustment')
        """),
        scalar("SELECT COUNT(*) FROM bronze.transactions"),
    )

    add_check(
        "REQ-001",
        "bronze",
        "service_requests",
        "Referential integrity",
        "Service request customer_id must exist in the validated customer table.",
        scalar("""
            SELECT COUNT(*)
            FROM bronze.service_requests r
            LEFT JOIN silver.customers c
                ON r.customer_id = c.customer_id
            WHERE c.customer_id IS NULL
        """),
        scalar("SELECT COUNT(*) FROM bronze.service_requests"),
    )

    add_check(
        "REQ-002",
        "bronze",
        "service_requests",
        "Validity",
        "Request priority must use an approved value.",
        scalar("SELECT COUNT(*) FROM bronze.service_requests WHERE priority NOT IN ('Low', 'Medium', 'High', 'Critical')"),
        scalar("SELECT COUNT(*) FROM bronze.service_requests"),
    )

    quality_df = pd.DataFrame(checks)

    con.execute("CREATE SCHEMA IF NOT EXISTS governance")
    con.register("quality_results_df", quality_df)
    con.execute("CREATE OR REPLACE TABLE governance.data_quality_results AS SELECT * FROM quality_results_df")

    quality_df.to_csv(EVIDENCE_DIR / "data_quality_results.csv", index=False)

    return quality_df


def export_evidence(con: duckdb.DuckDBPyConnection, quality_df: pd.DataFrame) -> None:
    customer_360 = con.execute("SELECT * FROM gold.customer_360").fetchdf()
    risk_summary = con.execute("SELECT * FROM gold.governance_risk_summary").fetchdf()

    customer_360.to_csv(PROCESSED_DIR / "gold_customer_360.csv", index=False)
    risk_summary.to_csv(PROCESSED_DIR / "gold_governance_risk_summary.csv", index=False)

    passed = int((quality_df["status"] == "PASS").sum())
    failed = int((quality_df["status"] == "FAIL").sum())
    total = len(quality_df)

    row_counts = {
        "bronze.customers": con.execute("SELECT COUNT(*) FROM bronze.customers").fetchone()[0],
        "silver.customers": con.execute("SELECT COUNT(*) FROM silver.customers").fetchone()[0],
        "bronze.accounts": con.execute("SELECT COUNT(*) FROM bronze.accounts").fetchone()[0],
        "silver.accounts": con.execute("SELECT COUNT(*) FROM silver.accounts").fetchone()[0],
        "bronze.transactions": con.execute("SELECT COUNT(*) FROM bronze.transactions").fetchone()[0],
        "silver.transactions": con.execute("SELECT COUNT(*) FROM silver.transactions").fetchone()[0],
        "bronze.service_requests": con.execute("SELECT COUNT(*) FROM bronze.service_requests").fetchone()[0],
        "silver.service_requests": con.execute("SELECT COUNT(*) FROM silver.service_requests").fetchone()[0],
        "gold.customer_360": con.execute("SELECT COUNT(*) FROM gold.customer_360").fetchone()[0],
        "gold.governance_risk_summary": con.execute("SELECT COUNT(*) FROM gold.governance_risk_summary").fetchone()[0],
    }

    report_lines = [
        "# Pipeline Audit Evidence Report",
        "",
        f"Generated at: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "## Build outputs",
        "",
        "- DuckDB database: `data/processed/governance_lab.duckdb`",
        "- Gold customer table: `data/processed/gold_customer_360.csv`",
        "- Governance risk summary: `data/processed/gold_governance_risk_summary.csv`",
        "- Data quality results: `reports/evidence/data_quality_results.csv`",
        "",
        "## Data quality result",
        "",
        f"- Total checks: {total}",
        f"- Passed checks: {passed}",
        f"- Failed checks: {failed}",
        f"- Quality pass rate: {round((passed / total) * 100, 2)}%",
        "",
        "## Row counts by layer",
        "",
        "| Table | Row count |",
        "|---|---:|",
    ]

    for table_name, row_count in row_counts.items():
        report_lines.append(f"| {table_name} | {row_count} |")

    report_lines.extend(
        [
            "",
            "## Governance interpretation",
            "",
            "The raw layer intentionally contains quality issues. The silver layer applies validation, standardization, duplicate handling, and referential-integrity controls. The gold layer provides governance-ready outputs for quality monitoring, risk review, stewardship, and access-control analysis.",
        ]
    )

    (EVIDENCE_DIR / "pipeline_audit_evidence.md").write_text("\n".join(report_lines), encoding="utf-8")


def main() -> None:
    dataframes = load_raw_csvs()

    con = duckdb.connect(str(DB_PATH))

    create_bronze_layer(con, dataframes)
    create_silver_layer(con)
    create_gold_layer(con)

    quality_df = run_quality_checks(con)
    export_evidence(con, quality_df)

    passed = int((quality_df["status"] == "PASS").sum())
    failed = int((quality_df["status"] == "FAIL").sum())

    print("Governance pipeline completed successfully.")
    print(f"Database created: {DB_PATH}")
    print(f"Quality checks passed: {passed}")
    print(f"Quality checks failed: {failed}")
    print("Evidence exported to: reports/evidence")


if __name__ == "__main__":
    main()
