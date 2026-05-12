"""
Streamlit dashboard for the Cloud Data Governance Engineering Lab.

Shows:
- pipeline output summary
- data quality results
- governance risk summary
- metadata/catalog coverage
- lineage
- access control model
- stewardship assignments
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]

QUALITY_PATH = ROOT / "reports" / "evidence" / "data_quality_results.csv"
RISK_SUMMARY_PATH = ROOT / "data" / "processed" / "gold_governance_risk_summary.csv"
CATALOG_PATH = ROOT / "metadata" / "data_catalog.csv"
GLOSSARY_PATH = ROOT / "metadata" / "business_glossary.csv"
CLASSIFICATION_PATH = ROOT / "metadata" / "data_classification_policy.csv"
ACCESS_PATH = ROOT / "metadata" / "access_control_matrix.csv"
STEWARDSHIP_PATH = ROOT / "metadata" / "stewardship_model.csv"
LINEAGE_PATH = ROOT / "metadata" / "data_lineage.csv"
CONTRACTS_PATH = ROOT / "metadata" / "data_contracts.csv"


st.set_page_config(
    page_title="Cloud Data Governance Engineering Lab",
    page_icon="???",
    layout="wide",
)


@st.cache_data
def load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


quality_df = load_csv(QUALITY_PATH)
risk_df = load_csv(RISK_SUMMARY_PATH)
catalog_df = load_csv(CATALOG_PATH)
glossary_df = load_csv(GLOSSARY_PATH)
classification_df = load_csv(CLASSIFICATION_PATH)
access_df = load_csv(ACCESS_PATH)
stewardship_df = load_csv(STEWARDSHIP_PATH)
lineage_df = load_csv(LINEAGE_PATH)
contracts_df = load_csv(CONTRACTS_PATH)


st.title("Cloud Data Governance Engineering Lab")
st.caption(
    "A working governance engineering lab showing how data quality, metadata, lineage, "
    "access controls, stewardship, and audit evidence can be embedded into a cloud-style analytics platform."
)


total_checks = len(quality_df)
passed_checks = int((quality_df["status"] == "PASS").sum())
failed_checks = int((quality_df["status"] == "FAIL").sum())
pass_rate = round((passed_checks / total_checks) * 100, 2)

catalog_assets = len(catalog_df)
glossary_terms = len(glossary_df)
lineage_records = len(lineage_df)
data_contracts = len(contracts_df)


st.subheader("Executive control panel")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Quality checks", total_checks)
col2.metric("Pass rate", f"{pass_rate}%")
col3.metric("Failed checks detected", failed_checks)
col4.metric("Catalogued data assets", catalog_assets)

col5, col6, col7, col8 = st.columns(4)
col5.metric("Glossary terms", glossary_terms)
col6.metric("Lineage records", lineage_records)
col7.metric("Access roles", len(access_df))
col8.metric("Data contracts", data_contracts)


st.divider()

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "Data Quality",
        "Governance Risk",
        "Catalog & Glossary",
        "Lineage",
        "Access Controls",
        "Stewardship & Contracts",
    ]
)


with tab1:
    st.subheader("Data quality results")

    status_counts = quality_df["status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]

    fig_status = px.bar(
        status_counts,
        x="status",
        y="count",
        title="Quality check status",
        text="count",
    )
    st.plotly_chart(fig_status, use_container_width=True)

    dimension_counts = (
        quality_df.groupby(["quality_dimension", "status"])
        .size()
        .reset_index(name="count")
    )

    fig_dimension = px.bar(
        dimension_counts,
        x="quality_dimension",
        y="count",
        color="status",
        title="Quality checks by dimension",
        barmode="group",
    )
    st.plotly_chart(fig_dimension, use_container_width=True)

    st.write("Detailed quality rules")
    st.dataframe(quality_df, use_container_width=True)


with tab2:
    st.subheader("Governance risk summary")

    st.write(
        "This gold-layer output aggregates customer, account, transaction, and service request signals "
        "into a governance-ready risk summary."
    )

    fig_balance = px.bar(
        risk_df,
        x="province",
        y="total_balance",
        color="risk_segment",
        title="Total balance by province and risk segment",
    )
    st.plotly_chart(fig_balance, use_container_width=True)

    fig_requests = px.bar(
        risk_df,
        x="province",
        y="open_service_requests",
        color="risk_segment",
        title="Open service requests by province and risk segment",
    )
    st.plotly_chart(fig_requests, use_container_width=True)

    st.dataframe(risk_df, use_container_width=True)


with tab3:
    st.subheader("Data catalog")

    catalog_summary = (
        catalog_df.groupby(["layer", "classification", "contains_pii"])
        .size()
        .reset_index(name="asset_count")
    )

    fig_catalog = px.bar(
        catalog_summary,
        x="layer",
        y="asset_count",
        color="classification",
        title="Catalogued assets by layer and classification",
        barmode="group",
    )
    st.plotly_chart(fig_catalog, use_container_width=True)

    st.dataframe(catalog_df, use_container_width=True)

    st.subheader("Business glossary")
    st.dataframe(glossary_df, use_container_width=True)

    st.subheader("Classification policy")
    st.dataframe(classification_df, use_container_width=True)


with tab4:
    st.subheader("Data lineage")

    st.write(
        "This lineage table documents how raw assets move through bronze, silver, and gold layers, "
        "including the governance control applied at each transformation point."
    )

    st.dataframe(lineage_df, use_container_width=True)

    lineage_counts = lineage_df["target_layer"].value_counts().reset_index()
    lineage_counts.columns = ["target_layer", "lineage_steps"]

    fig_lineage = px.bar(
        lineage_counts,
        x="target_layer",
        y="lineage_steps",
        title="Lineage records by target layer",
        text="lineage_steps",
    )
    st.plotly_chart(fig_lineage, use_container_width=True)


with tab5:
    st.subheader("Access control matrix")

    st.write(
        "The access model applies classification, role, PII, approval, and minimum-necessary logic."
    )

    st.dataframe(access_df, use_container_width=True)

    access_summary = (
        access_df.groupby(["pii_access", "approval_required"])
        .size()
        .reset_index(name="role_count")
    )

    fig_access = px.bar(
        access_summary,
        x="pii_access",
        y="role_count",
        color="approval_required",
        title="Access roles by PII access and approval requirement",
        barmode="group",
    )
    st.plotly_chart(fig_access, use_container_width=True)


with tab6:
    st.subheader("Stewardship model")

    st.dataframe(stewardship_df, use_container_width=True)

    st.subheader("Data contracts")

    st.write(
        "Data contracts define required fields, primary keys, freshness expectations, quality rules, "
        "and ownership for critical source assets."
    )

    st.dataframe(contracts_df, use_container_width=True)


st.divider()

st.subheader("What this project proves")

st.write(
    """
This lab shows a working governance engineering pattern:

1. Synthetic raw data is generated with intentional quality issues.
2. A governed pipeline loads raw data into bronze tables.
3. Silver tables apply validation, standardization, duplicate handling, and referential integrity checks.
4. Gold tables produce governance-ready outputs.
5. Quality results, metadata, lineage, access controls, stewardship assignments, and data contracts are exported as evidence.
6. This dashboard makes the governance controls visible for technical and executive review.
"""
)
