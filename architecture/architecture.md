# Architecture — Multi-Cloud FOCUS FinOps Dashboard

## Diagram
See `architecture-diagram.mmd` (Mermaid). Render it on GitHub or at mermaid.live.

```
Raw exports ──► S3 raw (Terraform) ──► Normalizer (Python) ──► FOCUS Parquet (S3 curated / local)
                                                                      │
                                              ┌───────────────────────┴───────────────────────┐
                                              ▼                                               ▼
                                        DuckDB (local)                                  Athena (AWS)
                                              │                                               │
                                              └─────────────── SQL (sql/01–06) ───────────────┘
                                                                              │
                                                                              ▼
                                                                 Streamlit dashboard
                                                                              │
                                                                              ▼
                                                              Decisions: cut / commit / right-size
```

## Design decisions

1. **FOCUS is the contract, not the dashboard.** If the normalizer is right, any tool can read the output — DuckDB today, Athena tomorrow, Power BI next quarter. The dashboard is a view, not the system.
2. **Two paths, one schema.** Local path (DuckDB + Parquet, $0) and AWS path (S3 + Glue + Athena) use the same FOCUS columns and the same SQL files. A hiring manager can run the local path; an enterprise team can run the AWS path.
3. **Sample data first, live data later.** v1 never touches a real CUR, Cost Management export, or BigQuery export. That keeps the repo credential-free and the build unblocked by org SCPs, IAM, or billing-export setup — the exact blocker that stalled Waste Finder Session 1.
4. **Parquet, not CSV, for the curated layer.** Columnar, typed, compressible. CSV stays as the human-readable interchange in `examples/`.
5. **Terraform is plan-first.** Modules create buckets, a Glue database, and an Athena workgroup only. No QuickSight, no Lambda, no scheduled jobs in v1 — those are v1.2, and each one adds cost and IAM surface to review.
6. **No writes, no deletes.** The normalizer reads sample CSVs and writes new files. It never modifies source data, never calls a cloud API in v1.

## Components

| Component | Local (v1) | AWS (production path) |
|---|---|---|
| Raw storage | `data/sample/*.csv` | S3 `raw/` — Terraform `modules/s3_cur_bucket` |
| Normalizer | `src/focus_normalizer.py` (pandas) | Same script, run in Glue / Lambda in v1.2 |
| Curated storage | `data/focus/*.parquet` | S3 `curated/` — same bucket, different prefix |
| Query engine | DuckDB (`src/load_to_duckdb.py`) | Athena workgroup — Terraform `modules/athena` |
| Catalog | — | Glue database `focus_curated` |
| Dashboard | Streamlit (`dashboard/app.py`) | Streamlit on EC2 / ECS in v1.2, or QuickSight |
| Tests | pytest (`tests/`) | Same, in CI in v1.2 |

## Data flow (v1, step by step)
1. Three synthetic exports land in `data/sample/` — one per provider, Nov 2026.
2. `focus_normalizer.py` maps each provider's columns to FOCUS 1.1 (see `docs/focus-mapping.md`), validates totals, writes `data/focus/focus-sample.csv` + `.parquet`.
3. `load_to_duckdb.py` loads the Parquet into `data/focus.duckdb`, table `focus`.
4. `sql/01–06` run against that table — same SQL runs in Athena.
5. `dashboard/app.py` reads DuckDB and renders KPIs + charts.

## Security
- No credentials in repo, in code, or in sample data. `.gitignore` blocks `*.duckdb`, `.venv/`, `*.pem`, `*.tfvars`, `.env`.
- Terraform IAM in v1 is read-only for Athena queries; the S3 write role is documented but not applied in v1.
- Sample account / subscription / project IDs are fake (`123456789012` style placeholders are avoided — use clearly synthetic values like `aws-acct-sample-01`).

## Cost
- Local: $0.
- AWS (if applied in a sandbox): S3 storage for <10 MB sample data — pennies; Athena — $5 per TB scanned, sample queries scan MBs. `terraform destroy` after the demo.
