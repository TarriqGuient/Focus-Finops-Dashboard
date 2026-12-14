"""
Normalize AWS CUR, Azure Cost Management, and GCP BigQuery billing
exports (sample data) to FOCUS 1.1.

Usage:
    python src/focus_normalizer.py [--output data/focus/focus-sample.csv]

Outputs:
    data/focus/focus-sample.csv
    data/focus/focus-sample.parquet  (if pyarrow is installed)

Rules:
- BilledCost is the source of truth. Totals must tie to the source files.
- EffectiveCost = BilledCost in v1 (no amortization yet — see docs/focus-mapping.md).
- No credentials, no cloud API calls. Sample data only.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DIR = ROOT / "data" / "sample"
OUT_DIR = ROOT / "data" / "focus"

FOCUS_COLUMNS = [
    "BillingPeriodStart", "BillingPeriodEnd",
    "ChargePeriodStart", "ChargePeriodEnd",
    "ProviderName", "PublisherName", "InvoiceIssuerName",
    "ServiceName", "ServiceCategory",
    "ResourceId", "ResourceName", "ResourceType", "Region",
    "SubAccountId", "SubAccountName",
    "PricingCategory", "PricingQuantity", "PricingUnit",
    "UsageQuantity", "UsageUnit",
    "ListUnitPrice", "ListCost",
    "ContractedUnitPrice", "ContractedCost",
    "BilledCost", "EffectiveCost",
    "ChargeCategory", "ChargeClass", "ChargeDescription", "Tags",
]

AWS_SERVICE_MAP = {
    ("AmazonEC2", "Compute"): ("Amazon Elastic Compute Cloud - Compute", "Compute", "EC2 Instance"),
    ("AmazonEC2", "Storage"): ("Amazon Elastic Block Store", "Storage", "EBS Volume"),
    ("AmazonRDS", "Database"): ("Amazon Relational Database Service", "Database", "RDS Instance"),
    ("AmazonS3", "Storage"): ("Amazon Simple Storage Service", "Storage", "S3 Bucket"),
    ("AmazonVPC", "Networking"): ("Amazon Virtual Private Cloud", "Networking", "NAT Gateway"),
    ("AmazonLambda", "Compute"): ("AWS Lambda", "Compute", "Lambda Function"),
    ("AmazonCloudFront", "Networking"): ("Amazon CloudFront", "Networking", "Distribution"),
}

AZURE_CATEGORY_MAP = {
    "Virtual Machines": "Compute",
    "SQL Database": "Database",
    "Storage": "Storage",
    "App Service": "Compute",
    "Networking": "Networking",
}

GCP_CATEGORY_MAP = {
    "Compute Engine": "Compute",
    "Cloud SQL": "Database",
    "Cloud Storage": "Storage",
    "BigQuery": "Data Analytics",
    "Kubernetes Engine": "Compute",
}


def _base_row() -> dict:
    return {
        "BillingPeriodStart": "2026-11-01",
        "BillingPeriodEnd": "2026-11-30",
        "ChargePeriodStart": "2026-11-01",
        "ChargePeriodEnd": "2026-11-30",
        "ChargeCategory": "Usage",
        "ChargeClass": "Regular",
    }


def normalize_aws(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    rows = []
    for _, r in df.iterrows():
        service_name, category, rtype = AWS_SERVICE_MAP.get(
            (r["line_item_product_code"], r["product_service_name"]),
            (r["line_item_product_code"], r["product_service_name"], r["product_service_name"]),
        )
        billed = float(r["line_item_unblended_cost"])
        list_cost = float(r["pricing_public_on_demand_cost"])
        row = _base_row()
        row.update({
            "ProviderName": "AWS",
            "PublisherName": "AWS",
            "InvoiceIssuerName": "Amazon Web Services, Inc.",
            "ServiceName": service_name,
            "ServiceCategory": category,
            "ResourceId": r["line_item_resource_id"],
            "ResourceName": r["line_item_resource_id"],
            "ResourceType": rtype,
            "Region": r["region"],
            "SubAccountId": r["sub_account_id"],
            "SubAccountName": r["sub_account_id"],
            "PricingCategory": "Committed" if r["line_item_line_item_type"] == "SavingsPlanCoveredUsage" else "Standard",
            "PricingQuantity": float(r["line_item_usage_amount"]),
            "PricingUnit": r["pricing_unit"],
            "UsageQuantity": float(r["line_item_usage_amount"]),
            "UsageUnit": r["pricing_unit"],
            "ListUnitPrice": list_cost / float(r["line_item_usage_amount"]) if float(r["line_item_usage_amount"]) else list_cost,
            "ListCost": list_cost,
            "ContractedUnitPrice": billed / float(r["line_item_usage_amount"]) if float(r["line_item_usage_amount"]) else billed,
            "ContractedCost": billed,
            "BilledCost": billed,
            "EffectiveCost": billed,
            "ChargeDescription": f"{service_name} — {r['line_item_usage_type']}",
            "Tags": f"Environment={r['resource_tags_environment']};CostCenter={r['resource_tags_cost_center']};Owner={r['resource_tags_owner']}",
        })
        rows.append(row)
    return pd.DataFrame(rows, columns=FOCUS_COLUMNS)


def normalize_azure(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    rows = []
    for _, r in df.iterrows():
        qty = float(r["quantity"])
        unit_price = float(r["unit_price"])
        billed = float(r["cost_in_billing_currency"])
        row = _base_row()
        row.update({
            "ProviderName": "Microsoft",
            "PublisherName": "Microsoft",
            "InvoiceIssuerName": "Microsoft Corporation",
            "ServiceName": r["meter_category"],
            "ServiceCategory": AZURE_CATEGORY_MAP.get(r["meter_category"], r["meter_category"]),
            "ResourceId": r["resource_id"],
            "ResourceName": r["resource_id"].split("/")[-1],
            "ResourceType": r["meter_sub_category"],
            "Region": r["resource_location"],
            "SubAccountId": r["subscription_id"],
            "SubAccountName": r["subscription_id"],
            "PricingCategory": "Committed" if r["pricing_model"] == "Reservation" else "Standard",
            "PricingQuantity": qty,
            "PricingUnit": "Hours" if qty == 730 else "Units",
            "UsageQuantity": qty,
            "UsageUnit": "Hours" if qty == 730 else "Units",
            "ListUnitPrice": unit_price,
            "ListCost": round(unit_price * qty, 2),
            "ContractedUnitPrice": unit_price,
            "ContractedCost": billed,
            "BilledCost": billed,
            "EffectiveCost": billed,
            "ChargeDescription": f"{r['meter_category']} — {r['meter_sub_category']}",
            "Tags": r["tags"],
        })
        rows.append(row)
    return pd.DataFrame(rows, columns=FOCUS_COLUMNS)


def normalize_gcp(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    rows = []
    for _, r in df.iterrows():
        billed = float(r["cost"])
        row = _base_row()
        row.update({
            "ProviderName": "Google Cloud",
            "PublisherName": "Google Cloud",
            "InvoiceIssuerName": "Google LLC",
            "ServiceName": r["service_description"],
            "ServiceCategory": GCP_CATEGORY_MAP.get(r["service_description"], r["service_description"]),
            "ResourceId": r["resource_name"],
            "ResourceName": r["resource_name"],
            "ResourceType": r["service_description"],
            "Region": r["region"],
            "SubAccountId": r["project_id"],
            "SubAccountName": r["project_id"],
            "PricingCategory": "Standard",
            "PricingQuantity": float(r["usage_amount"]),
            "PricingUnit": r["usage_unit"],
            "UsageQuantity": float(r["usage_amount"]),
            "UsageUnit": r["usage_unit"],
            "ListUnitPrice": billed / float(r["usage_amount"]) if float(r["usage_amount"]) else billed,
            "ListCost": billed,
            "ContractedUnitPrice": billed / float(r["usage_amount"]) if float(r["usage_amount"]) else billed,
            "ContractedCost": billed,
            "BilledCost": billed,
            "EffectiveCost": billed,
            "ChargeDescription": r["sku_description"],
            "Tags": r["labels"],
        })
        rows.append(row)
    return pd.DataFrame(rows, columns=FOCUS_COLUMNS)


def main() -> int:
    parser = argparse.ArgumentParser(description="Normalize sample billing exports to FOCUS 1.1")
    parser.add_argument("--output", default=str(OUT_DIR / "focus-sample.csv"))
    args = parser.parse_args()

    frames = [
        normalize_aws(SAMPLE_DIR / "aws-cur-sample.csv"),
        normalize_azure(SAMPLE_DIR / "azure-sample.csv"),
        normalize_gcp(SAMPLE_DIR / "gcp-sample.csv"),
    ]
    focus = pd.concat(frames, ignore_index=True)[FOCUS_COLUMNS]

    # Validation — totals must tie to source, no drops, no negatives
    assert len(focus) == 20, f"expected 20 rows, got {len(focus)}"
    assert (focus["BilledCost"] >= 0).all(), "negative BilledCost found"
    assert focus["Tags"].notna().all(), "missing Tags found"
    total = round(float(focus["BilledCost"].sum()), 2)
    assert total == 19500.00, f"expected total $19,500.00, got ${total:,.2f}"

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    focus.to_csv(out, index=False)
    # Also copy to examples/ for the README
    (ROOT / "examples" / "focus-sample.csv").parent.mkdir(parents=True, exist_ok=True)
    focus.to_csv(ROOT / "examples" / "focus-sample.csv", index=False)

    try:
        focus.to_parquet(out.with_suffix(".parquet"), index=False)
        parquet_msg = " + focus-sample.parquet"
    except Exception as e:  # pyarrow not installed
        parquet_msg = f" (parquet skipped: {e})"

    by_provider = focus.groupby("ProviderName")["BilledCost"].sum().round(2).to_dict()
    print(f"Normalized {len(focus)} rows, total BilledCost ${total:,.2f}{parquet_msg}")
    print(f"By provider: {json.dumps(by_provider)}")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
