"""Tests for the FOCUS normalizer — totals must tie, columns must be present."""
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "data" / "sample"

import sys
sys.path.insert(0, str(ROOT / "src"))
from focus_normalizer import FOCUS_COLUMNS, normalize_aws, normalize_azure, normalize_gcp


def test_aws_total():
    df = normalize_aws(SAMPLE / "aws-cur-sample.csv")
    assert round(df["BilledCost"].sum(), 2) == 12450.00
    assert len(df) == 9


def test_azure_total():
    df = normalize_azure(SAMPLE / "azure-sample.csv")
    assert round(df["BilledCost"].sum(), 2) == 4200.00
    assert len(df) == 6


def test_gcp_total():
    df = normalize_gcp(SAMPLE / "gcp-sample.csv")
    assert round(df["BilledCost"].sum(), 2) == 2850.00
    assert len(df) == 5


def test_focus_columns_and_no_negatives():
    frames = [
        normalize_aws(SAMPLE / "aws-cur-sample.csv"),
        normalize_azure(SAMPLE / "azure-sample.csv"),
        normalize_gcp(SAMPLE / "gcp-sample.csv"),
    ]
    focus = pd.concat(frames, ignore_index=True)
    assert list(focus.columns) == FOCUS_COLUMNS
    assert (focus["BilledCost"] >= 0).all()
    assert focus["Tags"].notna().all()
    assert round(focus["BilledCost"].sum(), 2) == 19500.00
