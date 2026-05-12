"""
Create governance metadata artifacts for the Cloud Data Governance Engineering Lab.

Outputs:
- data catalog
- business glossary
- data classification policy
- access control matrix
- stewardship model
- data lineage map
- data contracts
"""

from pathlib import Path
import pandas as pd


METADATA_DIR = Path("metadata")
METADATA_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    data_catalog = pd.DataFrame(
        [
            {
                "asset_name": "customers",
                "layer": "bronze",
                "asset_type": "raw_table",
                "business_domain": "Customer",
                "description": "Raw customer profile data from source systems.",
                "source_system": "CRM, PolicyAdmin, CustomerPortal",
                "data_owner": "Director, Customer Operations",
                "data_steward": "Customer Data Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Confidential",
                "contains_pii": "Y",
                "critical_data_element": "Y",
                "retention_rule": "7 years after account closure",
            },
            {
                "asset_name": "accounts",
                "layer": "bronze",
                "asset_type": "raw_table",
                "business_domain": "Account",
                "description": "Raw account and product relationship data.",
                "source_system": "CoreBanking, PolicyAdmin, UtilityBilling",
                "data_owner": "Director, Product Operations",
                "data_steward": "Account Data Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Confidential",
                "contains_pii": "Y",
                "critical_data_element": "Y",
                "retention_rule": "7 years after account closure",
            },
            {
                "asset_name": "transactions",
                "layer": "bronze",
                "asset_type": "raw_table",
                "business_domain": "Transaction",
                "description": "Raw transaction records across payment and account activity.",
                "source_system": "CoreBanking, ClaimsSystem, PaymentGateway",
                "data_owner": "Director, Financial Operations",
                "data_steward": "Transaction Data Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Restricted",
                "contains_pii": "Y",
                "critical_data_element": "Y",
                "retention_rule": "7 years for audit and regulatory evidence",
            },
            {
                "asset_name": "service_requests",
                "layer": "bronze",
                "asset_type": "raw_table",
                "business_domain": "Service Management",
                "description": "Customer service, data correction, access change, complaint, and consent requests.",
                "source_system": "ServiceNow-style synthetic service platform",
                "data_owner": "Director, Service Operations",
                "data_steward": "Service Request Data Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Confidential",
                "contains_pii": "Y",
                "critical_data_element": "Y",
                "retention_rule": "5 years after request closure",
            },
            {
                "asset_name": "customer_360",
                "layer": "gold",
                "asset_type": "analytics_mart",
                "business_domain": "Customer Analytics",
                "description": "Governance-ready customer-level view combining customer, account, transaction, and service request indicators.",
                "source_system": "DuckDB governed pipeline",
                "data_owner": "VP, Data and Analytics",
                "data_steward": "Customer Analytics Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Restricted",
                "contains_pii": "Y",
                "critical_data_element": "Y",
                "retention_rule": "Aligned with source-system retention rules",
            },
            {
                "asset_name": "governance_risk_summary",
                "layer": "gold",
                "asset_type": "governance_mart",
                "business_domain": "Governance Risk",
                "description": "Aggregated risk indicators used for data quality, stewardship, and access-control monitoring.",
                "source_system": "DuckDB governed pipeline",
                "data_owner": "Chief Data Office",
                "data_steward": "Governance Reporting Steward",
                "data_custodian": "Data Platform Team",
                "classification": "Internal",
                "contains_pii": "N",
                "critical_data_element": "Y",
                "retention_rule": "7 years for governance evidence",
            },
        ]
    )

    business_glossary = pd.DataFrame(
        [
            {
                "term": "Customer",
                "definition": "A person or organization receiving a product or service.",
                "business_domain": "Customer",
                "approved_owner": "Customer Data Steward",
                "critical_data_element": "Y",
            },
            {
                "term": "Risk Segment",
                "definition": "Business-assigned customer risk grouping: Low, Medium, or High.",
                "business_domain": "Risk",
                "approved_owner": "Risk Data Steward",
                "critical_data_element": "Y",
            },
            {
                "term": "Current Balance",
                "definition": "Latest available account balance after source-system processing.",
                "business_domain": "Account",
                "approved_owner": "Account Data Steward",
                "critical_data_element": "Y",
            },
            {
                "term": "Sensitive Request",
                "definition": "A service request that contains confidential, personal, privacy-relevant, or restricted information.",
                "business_domain": "Service Management",
                "approved_owner": "Privacy Office",
                "critical_data_element": "Y",
            },
            {
                "term": "Governance Risk Summary",
                "definition": "Aggregated view of quality, risk, stewardship, and access-control indicators.",
                "business_domain": "Governance Risk",
                "approved_owner": "Chief Data Office",
                "critical_data_element": "Y",
            },
        ]
    )

    classification_policy = pd.DataFrame(
        [
            {
                "classification": "Public",
                "definition": "Approved for public release.",
                "example": "Published open data summary",
                "access_rule": "Open access",
                "minimum_control": "Source and version must be documented",
            },
            {
                "classification": "Internal",
                "definition": "Business information for internal use.",
                "example": "Aggregated governance risk summary",
                "access_rule": "Employees with business need",
                "minimum_control": "Business owner approval",
            },
            {
                "classification": "Confidential",
                "definition": "Information that may contain personal, operational, or business-sensitive data.",
                "example": "Customer and account records",
                "access_rule": "Role-based access with owner approval",
                "minimum_control": "Steward review and access logging",
            },
            {
                "classification": "Restricted",
                "definition": "Highly sensitive data requiring strict access control.",
                "example": "Customer 360 or transaction-level records",
                "access_rule": "Minimum necessary access only",
                "minimum_control": "Owner approval, steward review, audit trail, periodic recertification",
            },
        ]
    )

    access_control_matrix = pd.DataFrame(
        [
            {
                "role": "Executive Viewer",
                "allowed_layers": "gold",
                "allowed_classifications": "Internal",
                "pii_access": "N",
                "approval_required": "Y",
                "approval_owner": "Chief Data Office",
                "typical_use_case": "Executive governance reporting",
            },
            {
                "role": "Data Steward",
                "allowed_layers": "silver,gold",
                "allowed_classifications": "Internal,Confidential",
                "pii_access": "Y",
                "approval_required": "Y",
                "approval_owner": "Data Owner",
                "typical_use_case": "Quality review, issue triage, definition management",
            },
            {
                "role": "Data Engineer",
                "allowed_layers": "bronze,silver,gold",
                "allowed_classifications": "Internal,Confidential,Restricted",
                "pii_access": "Y",
                "approval_required": "Y",
                "approval_owner": "Data Platform Lead",
                "typical_use_case": "Pipeline maintenance and controlled troubleshooting",
            },
            {
                "role": "BI Analyst",
                "allowed_layers": "gold",
                "allowed_classifications": "Internal,Confidential",
                "pii_access": "Limited",
                "approval_required": "Y",
                "approval_owner": "Analytics Product Owner",
                "typical_use_case": "Dashboard development and governed analysis",
            },
            {
                "role": "External Auditor",
                "allowed_layers": "evidence_exports",
                "allowed_classifications": "Internal",
                "pii_access": "N",
                "approval_required": "Y",
                "approval_owner": "Chief Data Office and Privacy Office",
                "typical_use_case": "Audit evidence review",
            },
        ]
    )

    stewardship_model = pd.DataFrame(
        [
            {
                "business_domain": "Customer",
                "data_owner": "Director, Customer Operations",
                "data_steward": "Customer Data Steward",
                "technical_custodian": "Data Platform Team",
                "escalation_path": "Customer Data Steward > Director, Customer Operations > Chief Data Office",
            },
            {
                "business_domain": "Account",
                "data_owner": "Director, Product Operations",
                "data_steward": "Account Data Steward",
                "technical_custodian": "Data Platform Team",
                "escalation_path": "Account Data Steward > Director, Product Operations > Chief Data Office",
            },
            {
                "business_domain": "Transaction",
                "data_owner": "Director, Financial Operations",
                "data_steward": "Transaction Data Steward",
                "technical_custodian": "Data Platform Team",
                "escalation_path": "Transaction Data Steward > Director, Financial Operations > Chief Data Office",
            },
            {
                "business_domain": "Governance Risk",
                "data_owner": "Chief Data Office",
                "data_steward": "Governance Reporting Steward",
                "technical_custodian": "Data Platform Team",
                "escalation_path": "Governance Reporting Steward > Chief Data Officer",
            },
        ]
    )

    data_lineage = pd.DataFrame(
        [
            {
                "source_asset": "data/raw/customers.csv",
                "source_layer": "raw",
                "target_asset": "bronze.customers",
                "target_layer": "bronze",
                "transformation": "Raw CSV ingestion",
            },
            {
                "source_asset": "bronze.customers",
                "source_layer": "bronze",
                "target_asset": "silver.customers",
                "target_layer": "silver",
                "transformation": "Deduplicate customer_id, remove missing email, validate province and risk segment",
            },
            {
                "source_asset": "bronze.accounts",
                "source_layer": "bronze",
                "target_asset": "silver.accounts",
                "target_layer": "silver",
                "transformation": "Validate customer_id relationship, status values, and non-negative balances",
            },
            {
                "source_asset": "bronze.transactions",
                "source_layer": "bronze",
                "target_asset": "silver.transactions",
                "target_layer": "silver",
                "transformation": "Validate account_id relationship, transaction amount, and approved transaction type",
            },
            {
                "source_asset": "silver.customers + silver.accounts + silver.transactions + silver.service_requests",
                "source_layer": "silver",
                "target_asset": "gold.customer_360",
                "target_layer": "gold",
                "transformation": "Customer-level governed analytical mart",
            },
            {
                "source_asset": "gold.customer_360",
                "source_layer": "gold",
                "target_asset": "gold.governance_risk_summary",
                "target_layer": "gold",
                "transformation": "Aggregated governance risk summary by province and risk segment",
            },
        ]
    )

    data_contracts = pd.DataFrame(
        [
            {
                "contract_id": "CONTRACT-CUSTOMER-001",
                "asset_name": "customers",
                "required_fields": "customer_id,email,province,risk_segment",
                "primary_key": "customer_id",
                "expected_freshness": "Daily",
                "quality_rules": "customer_id unique; email not null; province approved; risk_segment approved",
                "contract_owner": "Customer Data Steward",
            },
            {
                "contract_id": "CONTRACT-ACCOUNT-001",
                "asset_name": "accounts",
                "required_fields": "account_id,customer_id,account_status,current_balance",
                "primary_key": "account_id",
                "expected_freshness": "Daily",
                "quality_rules": "customer_id must exist; account_status approved; balance non-negative",
                "contract_owner": "Account Data Steward",
            },
            {
                "contract_id": "CONTRACT-TRANSACTION-001",
                "asset_name": "transactions",
                "required_fields": "transaction_id,account_id,transaction_type,transaction_amount",
                "primary_key": "transaction_id",
                "expected_freshness": "Daily",
                "quality_rules": "account_id must exist; amount positive; transaction_type approved",
                "contract_owner": "Transaction Data Steward",
            },
        ]
    )

    data_catalog.to_csv(METADATA_DIR / "data_catalog.csv", index=False)
    business_glossary.to_csv(METADATA_DIR / "business_glossary.csv", index=False)
    classification_policy.to_csv(METADATA_DIR / "data_classification_policy.csv", index=False)
    access_control_matrix.to_csv(METADATA_DIR / "access_control_matrix.csv", index=False)
    stewardship_model.to_csv(METADATA_DIR / "stewardship_model.csv", index=False)
    data_lineage.to_csv(METADATA_DIR / "data_lineage.csv", index=False)
    data_contracts.to_csv(METADATA_DIR / "data_contracts.csv", index=False)

    print("Governance metadata artifacts created successfully.")
    print("Catalog assets:", len(data_catalog))
    print("Glossary terms:", len(business_glossary))
    print("Lineage records:", len(data_lineage))
    print("Access roles:", len(access_control_matrix))
    print("Data contracts:", len(data_contracts))


if __name__ == "__main__":
    main()
