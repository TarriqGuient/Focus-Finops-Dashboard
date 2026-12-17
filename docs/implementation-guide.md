# Implementation Guide

## Prerequisites
- Python 3.11+
- Git, Terraform 1.6+ (only for the AWS path)
- No cloud account needed for the local path

## Local setup (v1 — do this first)

```bash
git clone https://github.com/TarriqGuient/focus-finops-dashboard.git
cd focus-finops-dashboard
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/focus_normalizer.py
python src/load_to_duckdb.py
pytest
streamlit run dashboard/app.py
```

Expected output:
- `python src/focus_normalizer.py` → `Normalized 20 rows, total BilledCost $19,500.00` (9 AWS + 6 Azure + 5 GCP)
- `pytest` → all tests pass
- Dashboard → http://localhost:8501, total $19,500, AWS 64% / Azure 22% / GCP 15%

If a total doesn't match, stop — the normalizer is wrong, not the data. See `docs/focus-mapping.md`.

## Adding a new month (v1.1 pattern)
1. Add `data/sample/aws-cur-2026-10.csv` (same columns, October dates).
2. Re-run the normalizer — it globs `data/sample/*-sample.csv` by provider prefix, so name files consistently.
3. Re-run the load script. The MoM query (`sql/02_...`) then compares real months instead of the v1 synthetic-Oct rows used in tests.

## Adding a new provider
1. Add a `normalize_<provider>()` function in `src/focus_normalizer.py`.
2. Map every source column to the 30 core FOCUS columns in `docs/focus-mapping.md` first — code second.
3. Add sample rows + a totals test in `tests/test_normalizer.py`.

## AWS path (Terraform — plan-only in v1)

```bash
cd terraform
terraform init
terraform plan -var="project_prefix=focus-demo"
# Do NOT apply against a production account.
# Sandbox only, then: terraform destroy
```

What it creates: two S3 buckets (raw + curated, versioned, SSE-S3), a Glue database `focus_curated`, an Athena workgroup `focus-demo` with results in S3. No QuickSight, no Lambda, no scheduled jobs in v1.

To run the SQL in Athena: upload `data/focus/focus-sample.parquet` to the curated bucket, create the Glue table (DDL in `terraform/modules/athena/`), then run any file in `sql/` unchanged.

## Troubleshooting
- **Totals don't tie:** check `PricingCategory` — a Savings Plan row mapped as `Standard` will inflate ListCost vs BilledCost. BilledCost is the tie-out, always.
- **Dashboard shows $0:** DuckDB file wasn't built — run `load_to_duckdb.py` before `streamlit run`.
- **Terraform plan fails:** check AWS provider version (`~> 5.0`) and that no `*.tfvars` with real account IDs is present. Plan needs no credentials for syntax check with `terraform validate`, but plan does need read-only AWS credentials in a sandbox.
- **Parquet write fails:** PyArrow missing — the normalizer falls back to CSV only and logs a warning. `pip install pyarrow` fixes it.
