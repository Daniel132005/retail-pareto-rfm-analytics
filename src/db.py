"""Database connection helpers for DuckDB and pandas integration."""

from pathlib import Path
import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
MART_OUTPUT_PATH = PROCESSED_DATA_DIR / "retail_mart.parquet"


def get_connection(db_path: str | Path = ":memory:") -> duckdb.DuckDBPyConnection:
    """Create and return a DuckDB connection."""
    return duckdb.connect(database=str(db_path))
