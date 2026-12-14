# Cost-Analysis Examples — November 2026 Sample Data

All numbers are from the synthetic sample data in `data/sample/`, after FOCUS normalization. Total: **$19,500**.

## 1. Top services — where the money actually goes

`sql/01_top_services_by_billed_cost.sql`

| Rank | Service | Provider | Billed |
|---:|---|---|---:|
| 1 | Amazon Elastic Compute Cloud – Compute | AWS | $7,650 |
| 2 | Amazon Relational Database Service | AWS | $2,100 |
| 3 | Virtual Machines | Azure | $2,180 |
| 4 | Compute Engine | GCP | $1,200 |
| 5 | Amazon Simple Storage Service | AWS | $950 |

EC2 alone is 39% of total spend. Any optimization story starts there — not in the $280 GCP storage line.

## 2. Month-over-month — what moved

`sql/02_month_over_month_variance.sql` — v1 runs against the two-month schema; the worked example below uses the v1.1 October sample ($18,200) as the comparison month.

| Service | Oct | Nov | Change |
|---|---|---:|---:|
| EC2 Compute | $7,100 | $7,650 | +$550 (+7.7%) — prod-api-02 scaled up |
| RDS | $2,100 | $2,100 | $0 |
| Azure VMs | $2,050 | $2,180 | +$130 (+6.3%) |

Rule used in the query: flag any service moving **>20% MoM or >$500** for review. In Nov, nothing trips the 20% flag — the EC2 move trips the $500 dollar flag and gets a one-line explanation, not an alert.

## 3. Cost by tag / cost center — chargeback

`sql/03_cost_by_tag_cost_center.sql`

| CostCenter | Billed | Share |
|---|---:|---:|
| eng | $11,400 | 58% |
| platform | $5,100 | 26% |
| data | $3,000 | 15% |

Every row in the sample is tagged `Environment` + `CostCenter` + `Owner`. Untagged spend is $0 in v1 — in a real account, untagged is usually the first finding.

## 4. Commitment coverage

`sql/04_savings_plan_coverage.sql`

- EC2 prod-web-01 ($4,200): `Committed` — Savings Plan covered, effective rate already applied.
- EC2 prod-api-02 ($2,800): `Standard` — on-demand, 730 hours, steady-state. **Candidate for a 1-year Savings Plan.** At ~30% discount, ~$840/mo potential — verify utilization is truly steady before committing.
- Azure prod-app-01 ($1,800): `Standard` — same question, smaller prize (~$450/mo at 25%).

No commitment is recommended in this doc without a 30-day utilization check. The query flags candidates; a human decides.

## 5. Waste candidates

`sql/05_idle_and_waste_candidates.sql`

| Resource | Finding | Monthly cost |
|---|---|---|
| AWS EC2 dev-test-01 | Running, dev tag, low utilization in source notes | $650 |
| AWS EBS vol-unattached-01 | Unattached volume, 400 GB | $400 |
| Azure VM dev-01 | Dev VM running full month | $380 |

**Total flagged: $1,430/mo ($17,160/yr run-rate)** — 7.3% of total spend. This is a flag list, not a deletion list. Confirm with the owner (`Owner` tag) before stopping or deleting anything — same rule as Waste Finder.

## 6. Unit economics

`sql/06_unit_economics.sql`

- Cost per prod environment: $15,900 / month (82% of total)
- Cost per workload: prod-web $4,200, prod-api $2,800, prod-db $2,100 — the top 3 workloads are 47% of spend.
- Next step for a real engagement: divide by a business unit (orders, active users, GB processed) — the sample data has no business denominator, so v1 stops at cost-per-workload and says so.
