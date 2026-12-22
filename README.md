# TPC-H Global Business Analytics Pipeline on Snowflake

![Snowflake](https://img.shields.io/badge/Snowflake-29B5E8?style=for-the-badge&logo=snowflake&logoColor=white)
![Python](https://img.shields.io/badge/Snowpark_Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-CC2927?style=for-the-badge&logo=databricks&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit_in_Snowflake-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)

An end-to-end **Cloud Data Warehouse & Analytics Engineering** pipeline built on **Snowflake Data Cloud** using the **TPC-H SF1 benchmark dataset** (**7.6M+ records**: 6M line items, 1.5M orders, 150K customers).

The project demonstrates production-oriented Data Engineering practices: **4-tier RBAC governance**, **Medallion Architecture (Bronze → Silver → Gold)**, automated **incremental CDC (Streams & Task DAGs)**, a **dynamic Data Quality framework**, query performance profiling (`EXPLAIN` & Query Profile), **Snowpark Python** analytics, **SQL/Python UDFs**, and a real-time **Streamlit in Snowflake** dashboard.

---

## Architecture Overview

![Medallion Data Pipeline Architecture](docs/architecture_diagram.png)

```mermaid
flowchart LR
    Files["TPC-H CSV / GZIP Files"] --> Stage["Internal Stage (@TPCH_DATA_STAGE)"]
    Stage -->|COPY INTO| Bronze["Bronze Layer (STAGING)<br/>8 Raw Tables (7.6M+ rows)"]

    Bronze -.->|CDC Tracking| Streams["Snowflake Streams<br/>ORDERS / CUSTOMER / LINEITEM"]
    Streams -->|SYSTEM$STREAM_HAS_DATA| RootTask["Root Task (5 min)<br/>SP_TRANSFORM_BRONZE_TO_SILVER"]
    RootTask -->|MERGE Upsert/Delete| Silver["Silver Layer (ANALYTICS)<br/>Cleaned & Enriched Tables"]

    Silver --> ChildTask["Child Task (DAG)<br/>SP_CALCULATE_GOLD_METRICS"]
    ChildTask -->|Aggregations| Gold["Gold Layer (REPORTS)<br/>DAILY_SALES_SUMMARY, CUSTOMER_LTV"]

    Silver --> Snowpark["Snowpark Python<br/>RFM & Monthly Trends"]
    Snowpark --> Gold
    Gold --> BI["Streamlit in Snowflake & Executive Report"]
```

---

## Key Engineering Highlights

| Pillar | Implementation Details |
| :--- | :--- |
| **Governance & Cost Control** | 4-tier **RBAC hierarchy** (`TPCH_VIEWER → TPCH_ANALYST → TPCH_DEVELOPER → TPCH_ADMIN → SYSADMIN`) with schema-level & `FUTURE TABLES` grants; X-Small Virtual Warehouse with `AUTO_SUSPEND = 60s`. |
| **Medallion Data Modeling** | **Bronze (`STAGING`)**: 8 raw TPC-H tables ingested via `COPY INTO`.<br>**Silver (`ANALYTICS`)**: Enriched `ORDERS_SILVER`, `CUSTOMER_SILVER`, `LINEITEM_SILVER` with derived date parts, priority ranks, net/final pricing, and shipping delay metrics.<br>**Gold (`REPORTS`)**: `DAILY_SALES_SUMMARY`, `CUSTOMER_LTV`, `CUSTOMER_RFM_SCORES`, `MONTHLY_SALES_TREND`. |
| **Incremental CDC & Orchestration** | **Snowflake Streams** capture row-level `INSERT`, `UPDATE`, and `DELETE` changes (`METADATA$ACTION`, `METADATA$ISUPDATE`). **Task DAG** (`TASK_TRANSFORM_BRONZE_TO_SILVER` → `TASK_CALCULATE_SILVER_TO_GOLD`) triggers only when `SYSTEM$STREAM_HAS_DATA()` evaluates to true, avoiding idle compute spend. |
| **Data Quality & Performance** | Dynamic SQL validation suite checking primary key nulls, composite key uniqueness, referential integrity (orphan records), and business rules (positive quantities, discount range, `RECEIPTDATE >= SHIPDATE`). Analyzed multi-table joins via `EXPLAIN`, Query Profile, and `INFORMATION_SCHEMA.QUERY_HISTORY`. |
| **Snowpark Python & UDFs** | Push-down **Snowpark DataFrame API** for customer **RFM segmentation** (anchored to dataset `MAX(O_ORDERDATE)`) and monthly revenue trends; reusable **SQL & Python UDFs** (`FN_CUSTOMER_TIER`, `FN_VALIDATE_PHONE`, `FN_VALIDATE_EMAIL`, `FN_PY_CALCULATE_DISCOUNT_SAVINGS`). |
| **Serving & BI** | Interactive **Streamlit in Snowflake** dashboard reading directly from Gold marts, plus an automated 2-page PDF executive summary. |

---

## Repository Structure

```text
tpch-snowflake-analytics/
├── src/
│   ├── 01_database_stage_roles.sql              # Warehouse, 4-tier RBAC, Schemas, Stage & Bronze ingestion
│   ├── 02_medallion_data_pipeline_automation.sql# Silver/Gold DDL, Streams, MERGE Procedures & Task DAG
│   ├── 03_data_quality_check.sql                # Data Profiling, Dynamic DQ Suite, EXPLAIN & Query History
│   ├── 04_udfs.sql                              # SQL & Python UDFs + role grants + validation queries
│   └── 04_snowpark.py                           # Snowpark Python RFM segmentation & monthly sales trend
├── dashboard/
│   ├── streamlit_app.py                         # Streamlit in Snowflake executive dashboard
│   └── executive_report.pdf                     # 2-page visual executive BI summary
├── scripts/
│   ├── generate_diagram.py                      # Reproducible architecture diagram generator
│   └── generate_executive_report.py             # Reproducible PDF report generator
├── docs/
│   ├── architecture_diagram.png                 # High-resolution Medallion pipeline diagram
│   └── screenshots/                             # Snowflake execution & query profile verification captures
├── .gitignore
└── README.md
```

---

## How to Run

### Prerequisites
- A **Snowflake** account with `ACCOUNTADMIN` (for initial RBAC/Warehouse setup) and access to `SNOWFLAKE_SAMPLE_DATA.TPCH_SF1`.

### Execution Order

1. **Environment, RBAC & Bronze Ingestion**
   Run [`src/01_database_stage_roles.sql`](src/01_database_stage_roles.sql) in a Snowflake SQL Worksheet to provision `TPCH_WH`, RBAC roles, `TPCH_ANALYTICS_DB`, `@TPCH_DATA_STAGE`, and load all 8 raw TPC-H tables (~7.6M rows).

2. **Medallion Pipeline & CDC Automation**
   Run [`src/02_medallion_data_pipeline_automation.sql`](src/02_medallion_data_pipeline_automation.sql) to create Silver/Gold tables, attach Streams on Bronze, deploy `MERGE` Stored Procedures, perform initial load, resume the Task DAG, and run incremental CDC verification tests.

3. **Data Quality & Performance Profiling**
   Run [`src/03_data_quality_check.sql`](src/03_data_quality_check.sql) under `TPCH_ANALYST` to execute business profiling, dynamic DQ checks, `EXPLAIN` plans, and `QUERY_HISTORY` metrics.

4. **UDFs & Snowpark Python Analytics**
   - Run [`src/04_udfs.sql`](src/04_udfs.sql) to deploy and test SQL & Python UDFs in `TPCH_ANALYTICS_DB.UDFS`.
   - Run [`src/04_snowpark.py`](src/04_snowpark.py) in a Snowflake Python Worksheet to generate `REPORTS.CUSTOMER_RFM_SCORES` and `REPORTS.MONTHLY_SALES_TREND`.

5. **Streamlit Dashboard**
   In Snowsight (`Projects → Streamlit → + Streamlit App`), create an app targeting `TPCH_ANALYTICS_DB.REPORTS` with warehouse `TPCH_WH` and paste [`dashboard/streamlit_app.py`](dashboard/streamlit_app.py).

---

## Key Business Insights (TPC-H SF1)

- **Scale & Revenue:** Processed **1,500,000 orders**, **150,000 customers**, and **6,001,215 line items**, totaling **$1.74B+ in cumulative revenue** with an average order value (AOV) of **$1,162.59**.
- **Customer Concentration:** **4,821 VIP customers** (lifetime spend >= $500K) contribute **28%+** of global revenue; **ASIA** and **AMERICA** lead regional revenue ($350M+ each).
- **Logistics Performance:** Air shipping modes (`REG AIR`, `AIR`) show the highest late-delivery rate (~42%), whereas ocean freight (`SHIP`) delivers the strongest on-time commitment consistency.

---

## Scalability & Future Enhancements

- **External Cloud Ingestion:** Replace Internal Stage unload with **AWS S3 External Stage + Snowpipe** for event-driven ingestion.
- **Incremental Gold Refresh:** Migrate `SP_CALCULATE_GOLD_METRICS` to **Snowflake Dynamic Tables** or incremental Silver Streams + Clustering Keys (`O_ORDERDATE`) for billion-row scale.
- **Analytics Engineering & CI/CD:** Port SQL transformations to **dbt Core** with automated `dbt test` and **GitHub Actions** SQL linting (`SQLFluff`).
