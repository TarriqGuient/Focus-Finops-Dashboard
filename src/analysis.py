"""Quick terminal summary from the FOCUS CSV — no dashboard needed.

Usage:
    python src/analysis.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "focus" / "focus-sample.csv"


def main() -> None:
    df = pd.read_csv(CSV)
    total = df["BilledCost"].sum()
    print(f"Total billed (Nov 2026): ${total:,.2f}\n")
    print("By provider:")
    print(df.groupby("ProviderName")["BilledCost"].sum().sort_values(ascending=False).to_string())
    print("\nTop 5 services:")
    print(df.groupby("ServiceName")["BilledCost"].sum().sort_values(ascending=False).head(5).to_string())
    print("\nWaste candidates (dev / unattached flags in sample):")
    waste = df[df["ResourceName"].str.contains("devtest|unattached|dev-01", na=False)]
    print(waste[["ProviderName", "ResourceName", "BilledCost"]].to_string(index=False))
    print(f"\nFlagged waste: ${waste['BilledCost'].sum():,.2f}/mo")


if __name__ == "__main__":
    main()
