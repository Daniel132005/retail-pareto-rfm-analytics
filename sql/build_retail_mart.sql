-- Build sanitized line-item analytical mart from UCI Online Retail II CSV.
-- Placeholder __RAW_CSV__ is replaced at runtime by src/build_mart.py.

WITH raw_dedup AS (
    SELECT
        TRIM(Invoice) AS invoice_id,
        UPPER(TRIM(StockCode)) AS stock_code,
        COALESCE(NULLIF(TRIM(Description), ''), 'unknown') AS description,
        CAST(Quantity AS INTEGER) AS quantity,
        CAST(InvoiceDate AS TIMESTAMP) AS invoice_date,
        CAST(Price AS DOUBLE) AS unit_price,
        CAST("Customer ID" AS BIGINT) AS customer_id,
        COALESCE(NULLIF(TRIM(Country), ''), 'Unknown') AS country,
        SourceSheet AS source_sheet,
        ROW_NUMBER() OVER (
            PARTITION BY
                TRIM(Invoice),
                UPPER(TRIM(StockCode)),
                COALESCE(NULLIF(TRIM(Description), ''), 'unknown'),
                CAST(Quantity AS INTEGER),
                CAST(InvoiceDate AS TIMESTAMP),
                CAST(Price AS DOUBLE),
                CAST("Customer ID" AS BIGINT),
                COALESCE(NULLIF(TRIM(Country), ''), 'Unknown')
            ORDER BY SourceSheet DESC
        ) AS rn
    FROM read_csv_auto(
        '__RAW_CSV__',
        types={'Invoice': 'VARCHAR', 'StockCode': 'VARCHAR'}
    )
    WHERE Invoice IS NOT NULL
      AND StockCode IS NOT NULL
      AND Quantity IS NOT NULL
      AND Quantity <> 0
      AND Price IS NOT NULL
      AND Price > 0
      AND Invoice NOT LIKE 'A%'
),

enriched AS (
    SELECT
        invoice_id,
        stock_code,
        description,
        quantity,
        invoice_date,
        DATE_TRUNC('month', invoice_date) AS invoice_month,
        unit_price,
        customer_id,
        customer_id IS NOT NULL AS has_customer_id,
        country,
        invoice_id LIKE 'C%' AND quantity < 0 AS is_cancelled,
        regexp_matches(stock_code, '^[0-9]{5}[A-Za-z]*$') AS is_product_sku,
        ROUND(quantity * unit_price, 2) AS line_amount,
        CASE
            WHEN invoice_id NOT LIKE 'C%' AND quantity > 0
                THEN ROUND(quantity * unit_price, 2)
            ELSE 0.0
        END AS gross_amount,
        CASE
            WHEN invoice_id LIKE 'C%' AND quantity < 0
                THEN ROUND(ABS(quantity * unit_price), 2)
            ELSE 0.0
        END AS cancelled_amount
    FROM raw_dedup
    WHERE rn = 1
      AND ((invoice_id LIKE 'C%' AND quantity < 0) OR (invoice_id NOT LIKE 'C%' AND quantity > 0))
)

SELECT
    invoice_id,
    stock_code,
    description,
    quantity,
    invoice_date,
    invoice_month,
    unit_price,
    customer_id,
    has_customer_id,
    country,
    is_cancelled,
    is_product_sku,
    line_amount,
    gross_amount,
    cancelled_amount
FROM enriched;
