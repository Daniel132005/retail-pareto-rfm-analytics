"""Data quality tests for the sanitized Online Retail II mart."""

import pandas as pd
import pytest

from src.build_mart import MART_OUTPUT_PATH, build_retail_mart


@pytest.fixture(scope="module")
def retail_mart() -> pd.DataFrame:
    """Build or load the retail mart once per test module."""
    return build_retail_mart()


def test_mart_not_empty_and_parquet_created(retail_mart: pd.DataFrame) -> None:
    """Mart should contain >1M deduplicated line items and persist to Parquet."""
    assert MART_OUTPUT_PATH.exists()
    assert len(retail_mart) > 1_000_000


def test_unit_price_positive_and_quantities_nonzero(retail_mart: pd.DataFrame) -> None:
    """Unit price must be strictly positive and quantity never zero."""
    assert (retail_mart["unit_price"] > 0).all()
    assert (retail_mart["quantity"] != 0).all()


def test_accounting_identity_gross_minus_cancelled_equals_net(
    retail_mart: pd.DataFrame,
) -> None:
    """Gross minus cancelled amount must equal net line_amount."""
    gross = retail_mart["gross_amount"].sum()
    cancelled = retail_mart["cancelled_amount"].sum()
    net = retail_mart["line_amount"].sum()
    assert abs((gross - cancelled) - net) < 0.01


def test_cancelled_flags_match_sign(retail_mart: pd.DataFrame) -> None:
    """Cancelled rows must have negative quantity and non-cancelled positive."""
    cancelled = retail_mart[retail_mart["is_cancelled"]]
    sales = retail_mart[~retail_mart["is_cancelled"]]
    assert (cancelled["quantity"] < 0).all()
    assert (sales["quantity"] > 0).all()
