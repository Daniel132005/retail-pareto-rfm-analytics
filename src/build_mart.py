"""Build the sanitized line-item analytical mart in data/processed/retail_mart.parquet."""

from pathlib import Path
import pandas as pd

from src.db import PROCESSED_DATA_DIR, PROJECT_ROOT, RAW_DATA_DIR, get_connection
from src.download_data import RAW_CSV_FILENAME


SQL_FILE = PROJECT_ROOT / "sql" / "build_retail_mart.sql"
RAW_CSV_PATH = RAW_DATA_DIR / RAW_CSV_FILENAME
MART_OUTPUT_PATH = PROCESSED_DATA_DIR / "retail_mart.parquet"


def build_retail_mart(
    raw_csv_path: Path = RAW_CSV_PATH,
    output_path: Path = MART_OUTPUT_PATH,
) -> pd.DataFrame:
    """Execute SQL sanitization pipeline with DuckDB and export to Parquet."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    query = SQL_FILE.read_text(encoding="utf-8").replace("__RAW_CSV__", str(raw_csv_path))

    conn = get_connection()
    df = conn.execute(query).df()
    df.to_parquet(output_path, index=False)
    return df


if __name__ == "__main__":
    mart_df = build_retail_mart()
    gross = mart_df["gross_amount"].sum()
    cancelled = mart_df["cancelled_amount"].sum()
    net = mart_df["line_amount"].sum()
    cancel_pct = (cancelled / gross) * 100 if gross > 0 else 0.0
    print(f"Saved {len(mart_df):,} clean line items to {MART_OUTPUT_PATH}")
    print(
        f"Gross: £{gross:,.2f} | Cancelled: £{cancelled:,.2f} ({cancel_pct:.2f}%) | Net: £{net:,.2f}"
    )
