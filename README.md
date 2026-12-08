# Wealdmere Group People Analytics — GCP Medallion Lakehouse (DataDNA Dec 2026)

An end-to-end **Batch Data Engineering & Analytics Engineering** pipeline built on **Google Cloud Platform (BigQuery)**, **Polars (Parquet)**, **dbt Core**, **Terraform**, **Apache Airflow**, and **GitHub Actions CI** to evaluate Wealdmere Group's April 2025 **Store Rota & Pay Reset** and inform the **2027 People Plan**.

> **Attribution:** *Synthetic data, DataDNA December 2026 challenge.* (Wealdmere Group is a fictional UK home and living retailer; dataset spans Jan 2024 – Sep 2026 across 9 tables / 94,223 monthly headcount snapshots.)

---

## Architecture

```mermaid
flowchart LR
    A["Raw CSVs (9 tables)"] -->|"01_ingest_bronze.py (SHA-256 manifest)"| B["Bronze Zone (Immutable CSVs)"]
    B -->|"02_transform_silver.py (Polars)"| C["Silver Zone (Snappy Parquet)"]
    C -->|"quality/dq_checks.py (Circuit Breaker)"| D["BigQuery: wealdmere_silver"]
    D -->|"dbt Core (Staging -> Intermediate -> Marts)"| E["BigQuery: wealdmere_gold"]
    E -->|"BI / Reporting"| F["2027 People Plan Insights"]
```

* **Orchestration:** `airflow/dags/wealdmere_elt_dag.py` + `run_pipeline.py` (end-to-end local execution in **129.60s**).
* **Infrastructure as Code:** `infra/` (Terraform HCL provisioning BigQuery datasets & GCS lakehouse).
* **CI/CD:** `.github/workflows/ci.yml` running `ruff` linting, `pytest` unit tests, and `dbt parse` on every push to `main`.

---

## Key Engineering Decisions & Trade-offs

| Decision | Choice Made | Why (Trade-off) |
|---|---|---|
| **Batch vs. Streaming** | Batch ELT | Monthly HR snapshots and periodic surveys have no sub-second SLA; Kafka/streaming would add unnecessary complexity. |
| **Auth Security** | `gcloud` ADC (`oauth`) | Zero static `service_account.json` keys in the repo; prevents accidental credential leaks. |
| **Storage Format** | Snappy Parquet in Silver | Enforces strict schemas (preventing `year_month` & `survey_wave` date-parsing bugs) and shrinks `fact_headcount_monthly` from **8,059.9 KB CSV → 1,513.0 KB Parquet (~5.3x)**. |
| **Chasm Trap Prevention** | Pre-aggregated CTEs in `mart_absence_rates` | Prevents row fan-out when combining `fact_absence` and `fact_headcount_monthly` across `site_type`, `shift`, and `quarter_of_year`. |
| **BigQuery Sandbox** | Clustered unpartitioned loads | Historical 2024–2026 rows expire immediately under BigQuery Sandbox's 60-day time-partition limit; clustering preserves query performance. |
| **Privacy by Design** | `>= 10` response gate in `mart_engagement_enps` | Enforces survey anonymity directly in the warehouse layer rather than relying on BI filters. |

---

## Executive Findings (2027 People Plan)

1. **Store Rota & Pay Reset Worked:** Store annualised voluntary turnover fell **41.81% → 24.43% (-17.38 pp)** and Store eNPS surged **-12.2 → +6.5 (+18.7 pts)**, while Distribution Centres remained flat (**23.32% → 22.88%**) and the Contact Centre stayed high (**33.60%**).
2. **Reallocate Hiring Spend to Employee Referrals:** Cohort hires (Jan 2024 – Sep 2025) from **Job Boards (53.80%)** and **Recruitment Agencies (50.61%)** resign at more than double the rate of **Employee Referrals (20.66%)**.
3. **Fix Technology Hiring Bottlenecks:** **Technology** has the slowest median time to fill (**79.8 days**) and lowest offer acceptance (**72.41%**), vs. Store Operations (**19.0 days**, **80.34%**).
4. **Target Winter Night-Shift Absence:** **Distribution Centre Night Shift** peaks at **7.03% absence in Q1 & Q4**, compared with Contact Centre Day (**4.37%** in Q1).
5. **Gender Pay Gap is Structural, Not Unequal Pay:** Within grades `G1` (`£13.21` F vs `£13.22` M), `G2` (`£14.30` F vs `£14.29` M), `G3`, and `G6`, median base hourly pay is virtually identical. The overall gap stems from grade mix (`G1` is 65% Female; `G2` and `G5–G7` are majority Male). *Note: base hourly pay excludes shift premiums.*

---

## Project Structure

```text
├── .github/workflows/ci.yml   # GitHub Actions CI (ruff, pytest, dbt parse)
├── airflow/dags/              # Apache Airflow DAG definition
├── data/                      # Source CSVs (synthetic DataDNA dataset)
├── dbt_wealdmere/             # dbt Core project (9 staging, 1 intermediate, 6 gold marts, dbt tests)
├── docs/                      # Data dictionary
├── infra/                     # Terraform IaC (BigQuery + GCS)
├── pipeline/                  # Bronze ingestion, Polars Silver Parquet, BigQuery loader
├── quality/                   # Automated PK, FK, and domain-rule circuit breaker
├── tests/                     # pytest unit tests
└── run_pipeline.py            # 1-command end-to-end runner
```

---

## How to Run

```bash
# 1. Authenticate to GCP via ADC
gcloud auth application-default login

# 2. Run unit tests & linter
ruff check pipeline quality tests run_pipeline.py
pytest -v

# 3. Execute full end-to-end pipeline (Bronze -> Silver + DQ -> BigQuery -> dbt run & test)
python run_pipeline.py
```