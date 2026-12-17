# Multi-Cloud FOCUS FinOps Dashboard — Build Plan

## Idea in one line
Normalize AWS, Azure, and GCP billing exports to FOCUS 1.1, query them with one set of SQL, and show the answers in a dashboard that can be opened and understood in 60 seconds.

## Why this project
- Demonstrates working with the FOCUS cost data specification across three cloud providers.
- Shows one SQL query set answering the same cost questions across AWS, Azure, and GCP.
- The normalizer and queries are reusable for cost optimization assessments for small and midsize businesses.

## Scope — v1 (what's in, what's out)

**In:**
- Sample data for all 3 providers, Nov 2026, $19,500 total (AWS $12,450 / Azure $4,200 / GCP $2,850)
- Python normalizer: 3 provider formats → 1 FOCUS CSV + Parquet
- DuckDB load + 6 SQL queries (top services, MoM, by tag, coverage, waste, unit economics)
- Streamlit dashboard: KPIs, cost by provider / service / tag, MoM chart
- Terraform: S3 raw + curated buckets, Glue database, Athena workgroup — plan-ready, no apply in v1
- Architecture diagram, FOCUS mapping doc, implementation guide, cost-analysis examples, polished README
- Tests: normalizer preserves totals, FOCUS columns present, no negative BilledCost

**Out of v1:**
- Real CUR / Azure / GCP connections (sample data only — no credentials, no live bill)
- October sample month (v1.1 — needed for true MoM; v1 MoM query is written against a two-month schema and validated on synthetic Oct rows in tests)
- Anomaly alerting, Slack/email, Savings Plans purchase recommendations
- QuickSight / Power BI (documented as v1.2 option, not built)
- Auto-remediation of any kind

## Stack and costs
- Python 3.11+, pandas, duckdb, pyarrow, streamlit, plotly, pytest
- SQL: DuckDB locally, Athena in AWS (same queries)
- Terraform 1.6+, AWS provider ~> 5.0
- **Cost: $0 locally.** AWS path is S3 + Athena pay-per-query only. `terraform plan` first, sandbox only, `destroy` after.

## Build plan — 12 sessions

### Week 1 — Data + FOCUS: prove the normalization
- **S1 — Repo + sample data:** Create the repo and starter files. Review the 3 sample files, confirm totals: $19,500.
- **S2 — FOCUS mapping:** Fill in `docs/focus-mapping.md` provider-by-provider. Decide the 30 core columns, tag taxonomy (Environment, CostCenter, Owner).
- **S3 — Normalizer, AWS:** `src/focus_normalizer.py` — AWS CUR → FOCUS. Test: AWS total still $12,450 after mapping.
- **S4 — Normalizer, Azure + GCP:** Same script, Azure + GCP paths. Test: grand total $19,500, no rows dropped, no negative costs.

Gate 1: `py src/focus_normalizer.py` runs clean and the normalized sample totals $19,500.

### Week 2 — SQL + Analysis: prove the queries
- **S5 — DuckDB load:** `src/load_to_duckdb.py`, `data/focus.duckdb`. Verify row counts per provider.
- **S6 — Queries 01–03:** Top services, MoM variance, cost by tag. Each query returns a sane, checkable number — hand-check top 3 services against the CSV.
- **S7 — Queries 04–06:** Coverage, waste candidates, unit economics. Write up the findings in `docs/cost-analysis-examples.md`.
- **S8 — Tests:** `tests/test_normalizer.py` — totals preserved, columns present, tags parse. `pytest` green.

Gate 2: All 6 queries run in DuckDB and the worked examples in the docs match the query output to the dollar.

### Week 3 — Dashboard + Terraform + Polish
- **S9 — Dashboard v1:** `dashboard/app.py` — KPIs, provider bar, service bar, tag breakdown. Run locally, screenshot.
- **S10 — Dashboard polish + screenshots:** MoM chart, waste table, filters (provider, cost center). Save screenshots to `docs/screenshots/`, embed 2 in README.
- **S11 — Terraform:** `terraform/` — S3 + Glue + Athena modules. `terraform plan` only. Document apply/destroy steps in `docs/implementation-guide.md`. No apply against a real account in v1.
- **S12 — README + launch:** Final README pass, LICENSE, .gitignore check (no .duckdb, no .venv, no credentials). Document known v1 limitations.

Gate 3 (launch): README screenshots render, `streamlit run dashboard/app.py` works from a clean clone, `terraform plan` succeeds, no secrets in repo.

## If time is short
Cut in this order, don't rush: (1) Terraform to plan-only stub, (2) Query 06 unit economics to v1.1, (3) Dashboard to 3 charts instead of 5. Never cut: FOCUS mapping doc, totals test, README screenshots.

## Priority
A working, honest v1 beats a rushed, over-claimed one.
