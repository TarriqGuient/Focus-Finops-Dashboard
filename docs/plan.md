# Multi-Cloud FOCUS FinOps Dashboard — Build Plan

## Idea in one line
Normalize AWS, Azure, and GCP billing exports to FOCUS 1.1, query them with one set of SQL, and show the answers in a dashboard a hiring manager can open and understand in 60 seconds.

## Why this project, why now
- **Project #3 of 3 on GitHub:** 1) AI Spend Tracker (AI cost, SMB-simple), 2) AWS Waste Finder (classic AWS waste, read-only CLI), 3) this — multi-cloud + FOCUS + SQL + dashboard.
- **Directly validates the FOCUS Analyst cert.** Practitioner says you know FinOps. FOCUS Analyst says you can work with the actual cost data spec. This repo is the proof.
- **Target roles:** Bright Vision (Cloud FinOps Analyst), New York Life (Senior FinOps Engineer), Procore (Staff FinOps Analyst, Enterprise AI), Fortinet / Microsoft account roles where multi-cloud cost conversations come up.
- **S.Y.T. fit:** the same normalizer + queries become the engine for the 30-day cost optimization assessment for SMBs spending $10k–$100k/mo.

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

## 3-week build plan — 12 sessions, 30–60 min each

Pace: same as Waste Finder — 30–60 min/day, job search first. No session on commissary nights (Mon/Thu/Fri/Sat/Sun 8–11pm) unless it's a light review — sessions are daytime. Start **Mon Dec 14, 2026**, after New York Life + Red Hat go out Fri Dec 11. Flexible over Christmas week — slip a session, don't stack two.

### Week 1 — Data + FOCUS (Dec 14–20): prove the normalization
- **S1 Mon Dec 14 — Repo + sample data:** Create GitHub repo `focus-finops-dashboard`, push starter pack from this plan. Review the 3 sample files, confirm totals: $19,500. Daytime session, before the 8pm commissary shift.
- **S2 Tue Dec 15 — FOCUS mapping:** Fill in `docs/focus-mapping.md` provider-by-provider. Decide the 30 core columns, tag taxonomy (Environment, CostCenter, Owner).
- **S3 Wed Dec 16 — Normalizer, AWS:** `src/focus_normalizer.py` — AWS CUR → FOCUS. Test: AWS total still $12,450 after mapping.
- **S4 Sun Dec 20 — Normalizer, Azure + GCP:** Same script, Azure + GCP paths. Test: grand total $19,500, no rows dropped, no negative costs.

Gate 1: `python src/focus_normalizer.py` runs clean and `examples/focus-sample.csv` totals $19,500.

### Week 2 — SQL + Analysis (Dec 21–27): prove the queries
- **S5 Mon Dec 21 — DuckDB load:** `src/load_to_duckdb.py`, `data/focus.duckdb`. Verify row counts per provider.
- **S6 Tue Dec 22 — Queries 01–03:** Top services, MoM variance, cost by tag. Each query returns a sane, checkable number — hand-check top 3 services against the CSV.
- **S7 Wed Dec 23 — Queries 04–06:** Coverage, waste candidates, unit economics. Write up the findings in `docs/cost-analysis-examples.md`.
- **S8 Sun Dec 27 — Tests:** `tests/test_normalizer.py` — totals preserved, columns present, tags parse. `pytest` green.

Gate 2: All 6 queries run in DuckDB and the worked examples in the docs match the query output to the dollar.

### Week 3 — Dashboard + Terraform + Polish (Dec 28–Jan 3)
- **S9 Mon Dec 28 — Dashboard v1:** `dashboard/app.py` — KPIs, provider bar, service bar, tag breakdown. Run locally, screenshot.
- **S10 Tue Dec 29 — Dashboard polish + screenshots:** MoM chart, waste table, filters (provider, cost center). Save screenshots to `docs/screenshots/`, embed 2 in README.
- **S11 Wed Dec 30 — Terraform:** `terraform/` — S3 + Glue + Athena modules. `terraform plan` only. Document apply/destroy steps in `docs/implementation-guide.md`. No apply against a real account in v1.
- **S12 Sun Jan 3 — README + launch:** Final README pass, LICENSE, .gitignore check (no .duckdb, no .venv, no credentials). Push, pin repo on GitHub, add as LinkedIn Project, add 1 line to Projects on base + tailored resumes — same playbook as AI Spend Tracker / Waste Finder.

Gate 3 (launch): README screenshots render, `streamlit run dashboard/app.py` works from a clean clone, `terraform plan` succeeds, no secrets in repo (`git log` + manual check).

## If time is short
Cut in this order, don't rush: (1) Terraform to plan-only stub, (2) Query 06 unit economics to v1.1, (3) Dashboard to 3 charts instead of 5. Never cut: FOCUS mapping doc, totals test, README screenshots.

## Priority
Long-term portfolio build, alongside other work. Full-time job search first. S.Y.T. closes the $1,550/mo income-target gap now. This project is capped at the sessions above — a working, honest v1 beats a rushed, over-claimed one.
