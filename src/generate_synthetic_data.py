"""
Generate synthetic regulated-sector data for the Cloud Data Governance Engineering Lab.

The data is intentionally realistic enough to support data governance engineering examples:
- customer/account data
- transactions
- service requests
- sensitive fields
- data quality issues
- governance-relevant attributes

Outputs are written to data/raw/.
"""

from pathlib import Path
import random
import numpy as np
import pandas as pd


RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)


def generate_customers(n: int = 500) -> pd.DataFrame:
    provinces = ["ON", "BC", "AB", "QC", "NS", "MB", "SK", "INVALID"]
    risk_segments = ["Low", "Medium", "High"]
    consent_flags = ["Y", "N", None]

    customers = []

    for i in range(1, n + 1):
        customer_id = f"CUST-{i:05d}"

        customers.append(
            {
                "customer_id": customer_id,
                "first_name": random.choice(
                    ["Ava", "Maya", "Noah", "Liam", "Sara", "Omar", "Nina", "Leo"]
                ),
                "last_name": random.choice(
                    ["Smith", "Patel", "Chen", "Singh", "Brown", "Wilson", "Saadi", "Ali"]
                ),
                "email": f"user{i}@example.com",
                "province": random.choices(provinces, weights=[55, 10, 10, 10, 4, 4, 4, 3])[0],
                "date_of_birth": pd.Timestamp("1950-01-01")
                + pd.to_timedelta(random.randint(7000, 23000), unit="D"),
                "risk_segment": random.choices(risk_segments, weights=[70, 22, 8])[0],
                "marketing_consent": random.choices(consent_flags, weights=[70, 25, 5])[0],
                "source_system": random.choice(["CRM", "PolicyAdmin", "CustomerPortal"]),
                "record_created_at": pd.Timestamp("2024-01-01")
                + pd.to_timedelta(random.randint(0, 365), unit="D"),
            }
        )

    df = pd.DataFrame(customers)

    # Intentional data quality issues
    df.loc[5, "email"] = None
    df.loc[25, "province"] = "XX"
    df.loc[40, "customer_id"] = df.loc[39, "customer_id"]
    df.loc[75, "risk_segment"] = "Unknown"

    return df


def generate_accounts(customers: pd.DataFrame, n: int = 650) -> pd.DataFrame:
    product_types = ["Chequing", "Savings", "InsurancePolicy", "UtilityAccount", "Investment"]
    statuses = ["Active", "Closed", "Suspended", "PendingReview"]

    rows = []

    for i in range(1, n + 1):
        rows.append(
            {
                "account_id": f"ACCT-{i:05d}",
                "customer_id": random.choice(customers["customer_id"].tolist()),
                "product_type": random.choice(product_types),
                "account_status": random.choices(statuses, weights=[75, 12, 8, 5])[0],
                "open_date": pd.Timestamp("2019-01-01")
                + pd.to_timedelta(random.randint(0, 2200), unit="D"),
                "current_balance": round(np.random.normal(8500, 5000), 2),
                "source_system": random.choice(["CoreBanking", "PolicyAdmin", "UtilityBilling"]),
            }
        )

    df = pd.DataFrame(rows)

    # Intentional data quality issues
    df.loc[10, "customer_id"] = "CUST-99999"
    df.loc[30, "current_balance"] = -5000
    df.loc[50, "account_status"] = None

    return df


def generate_transactions(accounts: pd.DataFrame, n: int = 3000) -> pd.DataFrame:
    transaction_types = ["Payment", "Withdrawal", "Deposit", "ClaimPayment", "Adjustment"]
    channels = ["Online", "Branch", "Mobile", "Batch", "API"]

    rows = []

    for i in range(1, n + 1):
        rows.append(
            {
                "transaction_id": f"TXN-{i:07d}",
                "account_id": random.choice(accounts["account_id"].tolist()),
                "transaction_type": random.choice(transaction_types),
                "transaction_amount": round(abs(np.random.normal(250, 150)), 2),
                "transaction_date": pd.Timestamp("2025-01-01")
                + pd.to_timedelta(random.randint(0, 300), unit="D"),
                "channel": random.choice(channels),
                "source_system": random.choice(["CoreBanking", "ClaimsSystem", "PaymentGateway"]),
            }
        )

    df = pd.DataFrame(rows)

    # Intentional data quality issues
    df.loc[15, "transaction_amount"] = None
    df.loc[45, "account_id"] = "ACCT-99999"
    df.loc[80, "transaction_type"] = "InvalidType"

    return df


def generate_service_requests(customers: pd.DataFrame, n: int = 350) -> pd.DataFrame:
    request_types = ["AccessChange", "DataCorrection", "Complaint", "ConsentUpdate", "ServiceIssue"]
    statuses = ["Open", "InProgress", "Resolved", "Closed", "Escalated"]

    rows = []

    for i in range(1, n + 1):
        rows.append(
            {
                "request_id": f"REQ-{i:05d}",
                "customer_id": random.choice(customers["customer_id"].tolist()),
                "request_type": random.choice(request_types),
                "request_status": random.choices(statuses, weights=[15, 20, 35, 25, 5])[0],
                "priority": random.choice(["Low", "Medium", "High", "Critical"]),
                "created_date": pd.Timestamp("2025-01-01")
                + pd.to_timedelta(random.randint(0, 300), unit="D"),
                "assigned_steward_group": random.choice(
                    ["Customer Data Stewardship", "Finance Data Stewardship", "Privacy Office", "Operations"]
                ),
                "contains_sensitive_data": random.choice(["Y", "N"]),
            }
        )

    df = pd.DataFrame(rows)

    # Intentional data quality issues
    df.loc[12, "request_status"] = None
    df.loc[35, "priority"] = "Urgent"
    df.loc[60, "customer_id"] = "CUST-88888"

    return df


def main() -> None:
    customers = generate_customers()
    accounts = generate_accounts(customers)
    transactions = generate_transactions(accounts)
    service_requests = generate_service_requests(customers)

    customers.to_csv(RAW_DIR / "customers.csv", index=False)
    accounts.to_csv(RAW_DIR / "accounts.csv", index=False)
    transactions.to_csv(RAW_DIR / "transactions.csv", index=False)
    service_requests.to_csv(RAW_DIR / "service_requests.csv", index=False)

    print("Synthetic raw data generated successfully.")
    print(f"Customers: {len(customers)}")
    print(f"Accounts: {len(accounts)}")
    print(f"Transactions: {len(transactions)}")
    print(f"Service requests: {len(service_requests)}")


if __name__ == "__main__":
    main()
