# Multi-Cloud FOCUS FinOps Dashboard

A real enterprise-style FinOps project: take raw billing exports from AWS, Azure, and GCP, normalize them to the **FinOps Open Cost and Usage Specification (FOCUS) 1.1**, and answer the questions a CFO actually asks — where is the money going, what's changing month over month, and what's waste vs. what's working.

Built by Tarriq Guient ([@TarriqGuient](https://github.com/TarriqGuient)) — FinOps Certified Practitioner, **FinOps Certified FOCUS Analyst**, AWS Solutions Architect Associate. Founder of S.Y.T. — See Your Tangibles LLC (sytfinops.com).

## Why this project

Every cloud bills differently. AWS has CUR, Azure has Cost Management exports, GCP has BigQuery billing export. Same spend, three dialects, no common answer.

FOCUS fixes that. One schema, one set of column names, one query that works across all three providers.

This project proves that in public:

- **FOCUS 1.1 normalization** — AWS / Azure / GCP → one FOCUS dataset
- **SQL analytics** — the same queries run unchanged across providers
- **A working dashboard** — Streamlit + DuckDB, from sample data, $0 to run
- **Infrastructure as Code** — Terraform for the S3 + Athena pipeline you'd use in production

No real cloud accounts, no real bills, no credentials in this repo. All data is synthetic sample data, clearly labelled as such.

## What it does

```
data/sample/aws-cur-sample.csv ──┐
data/sample/azure-sample.csv ────┼──► src/focus_normalizer.py ──► data/focus/focus-sample.csv / .parquet
data/sample/gcp-sample.csv ──────┘                                        │
                                                                          ▼
                                                              DuckDB + sql/*.sql
                                                                          │
                                                                          ▼
                                                              dashboard/app.py (Streamlit)
```

Sample month: **November 2026 — $19,500 total**

| Provider | Billed cost | Share |
|---|---:|---:|
| AWS | $12,450 | 64% |
| Azure | $4,200 | 22% |
| GCP | $2,850 | 15% |

## Quickstart — 5 minutes, $0

```bash
git clone https://github.com/TarriqGuient/focus-finops-dashboard.git
cd focus-finops-dashboard
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 1. Normalize the three sample exports to FOCUS
python src/focus_normalizer.py

# 2. Load into DuckDB and run the analysis queries
python src/load_to_duckdb.py
duckdb data/focus.duckdb "SELECT ProviderName, ROUND(SUM(BilledCost),2) AS billed_usd FROM focus GROUP BY 1 ORDER BY 2 DESC;"

# 3. Open the dashboard
streamlit run dashboard/app.py
```

Then open http://localhost:8501

## What you can answer with it

1. **Top services by billed cost** — `sql/01_top_services_by_billed_cost.sql`
2. **Month-over-month variance** — `sql/02_month_over_month_variance.sql` — what moved, and by how much
3. **Cost by tag / cost center** — `sql/03_cost_by_tag_cost_center.sql` — chargeback-ready
4. **Commitment coverage** — `sql/04_savings_plan_coverage.sql` — what's on-demand that shouldn't be
5. **Waste candidates** — `sql/05_idle_and_waste_candidates.sql` — idle, unattached, oversized
6. **Unit economics** — `sql/06_unit_economics.sql` — cost per environment, per team, per workload

Worked examples with real numbers from the sample data are in `docs/cost-analysis-examples.md`.

## Architecture

```
Raw exports (S3, Terraform) → Normalizer (Python) → FOCUS Parquet (S3 / local)
→ DuckDB / Athena (SQL) → Streamlit dashboard → Decisions
```

Full diagram and design decisions: `architecture/architecture.md`
Terraform (optional, plan-only to start): `terraform/`

Production path is S3 + Glue + Athena. Local path is DuckDB + Parquet. Same FOCUS schema, same SQL, both ways.

## FOCUS mapping

Core FOCUS 1.1 columns in this project — see `docs/focus-mapping.md` for the full provider-by-provider map:

`BillingPeriodStart`, `BillingPeriodEnd`, `ChargePeriodStart`, `ChargePeriodEnd`, `ProviderName`, `ServiceName`, `ServiceCategory`, `ResourceId`, `ResourceName`, `ResourceType`, `Region`, `PricingCategory`, `PricingQuantity`, `PricingUnit`, `UsageQuantity`, `UsageUnit`, `ListCost`, `ContractedCost`, `BilledCost`, `EffectiveCost`, `ChargeCategory`, `ChargeClass`, `SubAccountId`, `SubAccountName`, `Tags`

## Tech stack

- **Python 3.11+** — pandas, DuckDB, PyArrow
- **SQL** — DuckDB locally, Athena in AWS
- **Dashboard** — Streamlit + Plotly
- **IaC** — Terraform 1.6+, AWS S3 / Glue / Athena
- **Data** — FOCUS 1.1, Parquet
- **Tests** — pytest, sample-data validation

Cost to run locally: **$0**. Cost to run the Terraform in AWS: S3 + Athena pay-per-query only — run `terraform plan` first, `apply` only in a sandbox, `destroy` when done.

## Repo structure

```
focus-finops-dashboard/
├── README.md
├── LICENSE  (MIT)
├── requirements.txt
├── architecture/
│   ├── architecture.md
│   └── architecture-diagram.mmd
├── data/sample/          # synthetic AWS / Azure / GCP exports, Nov 2026
├── src/
│   ├── focus_normalizer.py
│   ├── load_to_duckdb.py
│   └── analysis.py
├── sql/                  # 01–06, provider-agnostic FOCUS queries
├── dashboard/app.py      # Streamlit
├── terraform/            # S3 + Glue + Athena, modules/s3_cur_bucket, modules/athena
├── docs/
│   ├── plan.md                    # 3-week build plan
│   ├── focus-mapping.md
│   ├── implementation-guide.md
│   └── cost-analysis-examples.md
├── examples/focus-sample.csv
└── tests/test_normalizer.py
```

## Roadmap

- **v1 — Now:** 3-provider sample data, FOCUS normalizer, 6 SQL queries, Streamlit dashboard, Terraform plan-ready
- **v1.1:** October 2026 sample month added, true MoM variance, anomaly flag (>20% MoM on any service)
- **v1.2:** Savings Plans / RI coverage math, chargeback report export (CSV + PDF), QuickSight option

## How it ties to S.Y.T.

This is the analysis engine behind the S.Y.T. 30-day cost optimization assessment:

- Free GitHub project = credibility for FinOps roles + S.Y.T. prospects
- Same FOCUS normalizer, run on a client's real CUR / Cost Management / BigQuery export (with their permission, in their account)
- S.Y.T. assessment = the paid interpretation — what to cut, what to commit to, what to right-size

No published price for the S.Y.T. service in this repo — pricing is discussed after a discovery call, per S.Y.T. policy.

## Safety

- Sample data only. No real account IDs, no real bills, no credentials.
- Terraform is `plan`-first. No `apply` against a production account.
- Never paste AWS / Azure / GCP keys in chat, in issues, or in this repo.
