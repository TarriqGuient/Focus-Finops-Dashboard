# FOCUS 1.1 Mapping — AWS / Azure / GCP → FOCUS

Source spec: FinOps Open Cost and Usage Specification (FOCUS) 1.1.
Rule for every row: **BilledCost is the source of truth.** ListCost, ContractedCost, and EffectiveCost are derived / shown for context, never invented to make totals match.

## Core columns (30) — every normalized row has these

| FOCUS column | Type | Notes |
|---|---|---|
| BillingPeriodStart / BillingPeriodEnd | date | 2026-11-01 / 2026-11-30 for v1 sample |
| ChargePeriodStart / ChargePeriodEnd | date | Same as billing period in v1 (no daily granularity yet) |
| ProviderName | string | `AWS` / `Microsoft` / `Google Cloud` |
| PublisherName | string | Same as ProviderName in v1 |
| InvoiceIssuerName | string | `Amazon Web Services, Inc.` / `Microsoft Corporation` / `Google LLC` |
| ServiceName | string | e.g. `Amazon Elastic Compute Cloud - Compute`, `Virtual Machines`, `Compute Engine` |
| ServiceCategory | string | `Compute`, `Storage`, `Database`, `Networking`, Data Analytics` in v1 sample; `AI / ML` planned` |
| ResourceId | string | Provider resource ID / ARN / resource ID |
| ResourceName | string | Human name, e.g. `prod-web-01` |
| ResourceType | string | e.g. `EC2 Instance`, `Virtual Machine`, `VM Instance` |
| Region | string | `us-east-1`, `eastus`, `us-central1` — provider-native, not normalized in v1 |
| SubAccountId / SubAccountName | string | AWS account / Azure subscription / GCP project |
| PricingCategory | string | `Standard` / `Committed` (Savings Plan / RI / CUD) |
| PricingQuantity / PricingUnit | number / string | e.g. 730 / `Hours` |
| UsageQuantity / UsageUnit | number / string | e.g. 730 / `Hours`, 500 / `GB-Mo` |
| ListUnitPrice / ListCost | number | On-demand list price × quantity |
| ContractedUnitPrice / ContractedCost | number | Price after commitment discount, if any |
| BilledCost | number | **What was actually billed. Totals must tie to source.** |
| EffectiveCost | number | BilledCost in v1 (no amortization yet — documented limitation) |
| ChargeCategory | string | `Usage` / `Purchase` / `Tax` / `Credit` |
| ChargeClass | string | `Regular` in v1 |
| ChargeDescription | string | Short description from source line item |
| Tags | string | JSON-ish: `Environment=prod;CostCenter=eng;Owner=platform` |

## Provider-by-provider source fields

### AWS — Cost and Usage Report (CUR), sample
| CUR field | → FOCUS |
|---|---|
| `bill/BillingPeriodStartDate` | BillingPeriodStart |
| `lineItem/ProductCode` | ServiceName (via product-code map in normalizer) |
| `product/serviceName` | ServiceCategory (Compute / Storage / Database) |
| `lineItem/ResourceId` | ResourceId |
| `lineItem/UsageType` | PricingUnit / UsageUnit |
| `lineItem/UnblendedCost` | BilledCost |
| `pricing/publicOnDemandCost` | ListCost |
| `lineItem/UsageAmount` | UsageQuantity |
| `resourceTags/user:Environment` etc. | Tags |
| `lineItem/LineItemType` = `SavingsPlanCoveredUsage` | PricingCategory = `Committed` |

### Azure — Cost Management export, sample
| Azure field | → FOCUS |
|---|---|
| `BillingPeriodStartDate` | BillingPeriodStart |
| `MeterCategory` + `MeterSubCategory` | ServiceName / ServiceCategory |
| `ResourceId` | ResourceId |
| `ResourceLocation` | Region |
| `CostInBillingCurrency` | BilledCost |
| `UnitPrice` × `Quantity` | ListCost |
| `PricingModel` = `Reservation` | PricingCategory = `Committed` |
| `Tags` | Tags (parsed as-is) |

### GCP — BigQuery billing export, sample
| GCP field | → FOCUS |
|---|---|
| `billing_account_id` | SubAccountId (project in v1 sample) |
| `service.description` | ServiceName |
| `sku.description` | ChargeDescription |
| `location.region` | Region |
| `cost` | BilledCost |
| `usage.amount` / `usage.unit` | UsageQuantity / UsageUnit |
| `labels` | Tags |
| `cost_type` = `regular` | ChargeCategory = `Usage` |

## Tag taxonomy (v1 — keep it small, keep it consistent)
- `Environment`: `prod` / `staging` / `dev`
- `CostCenter`: `eng` / `platform` / `data` / `support`
- `Owner`: `platform` / `data-team` / `web-team`

Every sample row has all three tags. A row with a missing tag is a data-quality finding, not a silent default — the normalizer logs it.

## Known limitations (say them in the README, don't hide them)
1. EffectiveCost = BilledCost in v1. No amortization of upfront commitment purchases yet.
2. Region is provider-native, not normalized to a common list.
3. Charge period is monthly in v1. No daily FOCUS rows yet.
4. Currency is USD only in v1.
5. Sample data is synthetic. Totals are internally consistent, not a real bill.
6. Azure ListCost uses rounded sample unit prices and may differ from BilledCost by a few dollars; BilledCost is authoritative.
