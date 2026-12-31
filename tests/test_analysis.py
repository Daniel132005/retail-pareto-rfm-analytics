"""Analytical tests for Pareto 80/20, cancellation impact, and RFM segmentation."""

from src.analysis import (
    get_executive_kpis,
    get_pareto_customers,
    get_pareto_products,
    get_rfm_customers,
    get_rfm_summary,
)


def test_executive_kpis_consistent() -> None:
    """Executive KPIs should satisfy gross - cancelled = net and positive counts."""
    kpis = get_executive_kpis()
    assert kpis["gross_revenue"] > kpis["net_revenue"] > 0
    assert abs((kpis["gross_revenue"] - kpis["cancelled_revenue"]) - kpis["net_revenue"]) < 0.05
    assert kpis["identified_customers"] > 5_000
    assert kpis["product_skus"] > 4_000


def test_pareto_curves_monotonic_and_80_pct_threshold() -> None:
    """Pareto curves must increase monotonically to 100% and isolate <50% for 80% revenue."""
    cust_pareto = get_pareto_customers()
    prod_pareto = get_pareto_products()

    assert cust_pareto["cum_revenue_pct"].is_monotonic_increasing
    assert prod_pareto["cum_revenue_pct"].is_monotonic_increasing
    assert cust_pareto["cum_revenue_pct"].iloc[-1] == 100.0
    assert prod_pareto["cum_revenue_pct"].iloc[-1] == 100.0

    top_cust_pct = cust_pareto["is_top_80"].mean() * 100
    top_prod_pct = prod_pareto["is_top_80"].mean() * 100
    assert 10.0 < top_cust_pct < 40.0
    assert 10.0 < top_prod_pct < 40.0


def test_rfm_scores_and_segments_complete() -> None:
    """Every RFM customer should have 1-5 scores and a non-empty segment."""
    rfm_df = get_rfm_customers()
    summary_df = get_rfm_summary()

    assert rfm_df["customer_id"].is_unique
    assert rfm_df["r_score"].between(1, 5).all()
    assert rfm_df["f_score"].between(1, 5).all()
    assert rfm_df["m_score"].between(1, 5).all()
    assert rfm_df["segment"].notna().all()
    assert abs(summary_df["revenue_pct"].sum() - 100.0) < 0.1
