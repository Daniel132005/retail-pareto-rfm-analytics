"""Analytical queries, Pareto 80/20, cancellation impact, and RFM segmentation."""

from pathlib import Path
import pandas as pd

from src.build_mart import MART_OUTPUT_PATH
from src.db import get_connection


def load_mart(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Load the sanitized retail mart from Parquet."""
    return pd.read_parquet(mart_path)


def get_executive_kpis(mart_path: Path = MART_OUTPUT_PATH) -> dict[str, float | int]:
    """Compute top-level gross, cancelled, net revenue, and coverage KPIs."""
    conn = get_connection()
    row = conn.execute(
        f"""
        SELECT
            COUNT(*) AS total_lines,
            COUNT(DISTINCT invoice_id) FILTER (WHERE NOT is_cancelled) AS sales_invoices,
            COUNT(DISTINCT invoice_id) FILTER (WHERE is_cancelled) AS cancelled_invoices,
            COUNT(DISTINCT customer_id) FILTER (WHERE has_customer_id AND NOT is_cancelled) AS identified_customers,
            COUNT(DISTINCT stock_code) FILTER (WHERE is_product_sku AND NOT is_cancelled) AS product_skus,
            ROUND(SUM(gross_amount), 2) AS gross_revenue,
            ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
            ROUND(SUM(line_amount), 2) AS net_revenue,
            ROUND(SUM(cancelled_amount) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS cancellation_rate_pct,
            ROUND(SUM(gross_amount) FILTER (WHERE NOT has_customer_id) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS anonymous_gross_pct
        FROM read_parquet('{mart_path}')
        """
    ).fetchone()

    keys = [
        "total_lines",
        "sales_invoices",
        "cancelled_invoices",
        "identified_customers",
        "product_skus",
        "gross_revenue",
        "cancelled_revenue",
        "net_revenue",
        "cancellation_rate_pct",
        "anonymous_gross_pct",
    ]
    return dict(zip(keys, row))


def get_pareto_customers(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Compute Pareto 80/20 concentration across identified customers with net > 0."""
    conn = get_connection()
    return conn.execute(
        f"""
        WITH customer_agg AS (
            SELECT
                customer_id,
                ARG_MAX(country, gross_amount) AS country,
                COUNT(DISTINCT invoice_id) FILTER (WHERE NOT is_cancelled) AS orders_count,
                ROUND(SUM(gross_amount), 2) AS gross_revenue,
                ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
                ROUND(SUM(line_amount), 2) AS net_revenue
            FROM read_parquet('{mart_path}')
            WHERE has_customer_id
            GROUP BY customer_id
            HAVING SUM(line_amount) > 0
        ),
        ranked AS (
            SELECT
                *,
                ROW_NUMBER() OVER (ORDER BY net_revenue DESC) AS customer_rank,
                COUNT(*) OVER () AS total_customers,
                SUM(net_revenue) OVER (
                    ORDER BY net_revenue DESC
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ) AS cum_net_revenue,
                SUM(net_revenue) OVER () AS total_net_revenue
            FROM customer_agg
        )
        SELECT
            customer_id,
            country,
            orders_count,
            gross_revenue,
            cancelled_revenue,
            net_revenue,
            customer_rank,
            ROUND(customer_rank * 100.0 / total_customers, 2) AS cum_customers_pct,
            ROUND(cum_net_revenue * 100.0 / total_net_revenue, 2) AS cum_revenue_pct,
            cum_net_revenue <= total_net_revenue * 0.80 AS is_top_80
        FROM ranked
        ORDER BY customer_rank
        """
    ).df()


def get_pareto_products(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Compute Pareto 80/20 concentration across product SKUs with net > 0."""
    conn = get_connection()
    return conn.execute(
        f"""
        WITH product_agg AS (
            SELECT
                stock_code,
                ARG_MAX(description, gross_amount) AS description,
                SUM(quantity) AS net_units,
                ROUND(SUM(gross_amount), 2) AS gross_revenue,
                ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
                ROUND(SUM(line_amount), 2) AS net_revenue,
                ROUND(SUM(cancelled_amount) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS cancellation_rate_pct
            FROM read_parquet('{mart_path}')
            WHERE is_product_sku
            GROUP BY stock_code
            HAVING SUM(line_amount) > 0
        ),
        ranked AS (
            SELECT
                *,
                ROW_NUMBER() OVER (ORDER BY net_revenue DESC) AS product_rank,
                COUNT(*) OVER () AS total_products,
                SUM(net_revenue) OVER (
                    ORDER BY net_revenue DESC
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ) AS cum_net_revenue,
                SUM(net_revenue) OVER () AS total_net_revenue
            FROM product_agg
        )
        SELECT
            stock_code,
            description,
            net_units,
            gross_revenue,
            cancelled_revenue,
            net_revenue,
            cancellation_rate_pct,
            product_rank,
            ROUND(product_rank * 100.0 / total_products, 2) AS cum_products_pct,
            ROUND(cum_net_revenue * 100.0 / total_net_revenue, 2) AS cum_revenue_pct,
            cum_net_revenue <= total_net_revenue * 0.80 AS is_top_80
        FROM ranked
        ORDER BY product_rank
        """
    ).df()


def get_monthly_revenue_trend(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Aggregate monthly gross, cancelled, and net revenue."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            invoice_month,
            COUNT(DISTINCT invoice_id) FILTER (WHERE NOT is_cancelled) AS sales_invoices,
            COUNT(DISTINCT invoice_id) FILTER (WHERE is_cancelled) AS cancelled_invoices,
            ROUND(SUM(gross_amount), 2) AS gross_revenue,
            ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
            ROUND(SUM(line_amount), 2) AS net_revenue,
            ROUND(SUM(cancelled_amount) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS cancellation_rate_pct
        FROM read_parquet('{mart_path}')
        GROUP BY invoice_month
        ORDER BY invoice_month
        """
    ).df()


def get_country_cancellation_impact(
    mart_path: Path = MART_OUTPUT_PATH, min_gross: float = 20_000.0
) -> pd.DataFrame:
    """Aggregate gross, cancelled, and net revenue by country."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            country,
            COUNT(DISTINCT customer_id) FILTER (WHERE has_customer_id AND NOT is_cancelled) AS customers_count,
            COUNT(DISTINCT invoice_id) FILTER (WHERE NOT is_cancelled) AS sales_invoices,
            ROUND(SUM(gross_amount), 2) AS gross_revenue,
            ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
            ROUND(SUM(line_amount), 2) AS net_revenue,
            ROUND(SUM(cancelled_amount) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS cancellation_rate_pct
        FROM read_parquet('{mart_path}')
        GROUP BY country
        HAVING SUM(gross_amount) >= {min_gross}
        ORDER BY net_revenue DESC
        """
    ).df()


def get_top_cancelled_products(
    mart_path: Path = MART_OUTPUT_PATH, top_n: int = 12
) -> pd.DataFrame:
    """Return product SKUs with the highest cancelled revenue."""
    conn = get_connection()
    return conn.execute(
        f"""
        SELECT
            stock_code,
            ARG_MAX(description, gross_amount) AS description,
            ROUND(SUM(gross_amount), 2) AS gross_revenue,
            ROUND(SUM(cancelled_amount), 2) AS cancelled_revenue,
            ROUND(SUM(line_amount), 2) AS net_revenue,
            ROUND(SUM(cancelled_amount) * 100.0 / NULLIF(SUM(gross_amount), 0), 2) AS cancellation_rate_pct
        FROM read_parquet('{mart_path}')
        WHERE is_product_sku
        GROUP BY stock_code
        HAVING SUM(cancelled_amount) > 0
        ORDER BY cancelled_revenue DESC
        LIMIT {top_n}
        """
    ).df()


def get_rfm_customers(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Compute Recency, Frequency, Monetary scores and business segments per customer."""
    conn = get_connection()
    return conn.execute(
        f"""
        WITH ref_date AS (
            SELECT MAX(CAST(invoice_date AS DATE)) + INTERVAL 1 DAY AS snapshot_date
            FROM read_parquet('{mart_path}')
        ),
        customer_metrics AS (
            SELECT
                m.customer_id,
                ARG_MAX(m.country, m.gross_amount) AS country,
                DATE_DIFF('day', MAX(CAST(m.invoice_date AS DATE)), r.snapshot_date) AS recency_days,
                COUNT(DISTINCT m.invoice_id) AS frequency,
                ROUND(SUM(m.gross_amount), 2) AS monetary
            FROM read_parquet('{mart_path}') m
            CROSS JOIN ref_date r
            WHERE m.has_customer_id
              AND NOT m.is_cancelled
              AND m.is_product_sku
            GROUP BY m.customer_id, r.snapshot_date
            HAVING SUM(m.gross_amount) > 0
        ),
        scored AS (
            SELECT
                *,
                NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
                NTILE(5) OVER (ORDER BY frequency ASC, monetary ASC) AS f_score,
                NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
            FROM customer_metrics
        )
        SELECT
            customer_id,
            country,
            recency_days,
            frequency,
            monetary,
            r_score,
            f_score,
            m_score,
            CASE
                WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
                WHEN r_score >= 3 AND f_score >= 4 THEN 'Loyal Customers'
                WHEN r_score >= 4 AND f_score BETWEEN 2 AND 3 THEN 'Potential Loyalists'
                WHEN r_score >= 4 AND f_score = 1 THEN 'New Customers'
                WHEN r_score <= 2 AND f_score >= 4 AND m_score >= 4 THEN 'Cant Lose Them'
                WHEN r_score <= 2 AND f_score >= 2 THEN 'At Risk'
                WHEN r_score = 3 AND f_score <= 3 THEN 'Need Attention'
                ELSE 'Hibernating'
            END AS segment
        FROM scored
        """
    ).df()


def get_rfm_summary(mart_path: Path = MART_OUTPUT_PATH) -> pd.DataFrame:
    """Summarize customer count, revenue share, and median RFM metrics by segment."""
    rfm_df = get_rfm_customers(mart_path)
    summary = (
        rfm_df.groupby("segment", as_index=False)
        .agg(
            customers_count=("customer_id", "count"),
            total_monetary=("monetary", "sum"),
            median_recency=("recency_days", "median"),
            median_frequency=("frequency", "median"),
            median_monetary=("monetary", "median"),
        )
        .sort_values("total_monetary", ascending=False)
        .reset_index(drop=True)
    )
    total_customers = summary["customers_count"].sum()
    total_rev = summary["total_monetary"].sum()
    summary["customers_pct"] = (summary["customers_count"] / total_customers * 100).round(2)
    summary["revenue_pct"] = (summary["total_monetary"] / total_rev * 100).round(2)
    summary["total_monetary"] = summary["total_monetary"].round(2)
    summary["median_monetary"] = summary["median_monetary"].round(2)
    return summary
