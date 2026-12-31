"""Smoke tests for package imports and DuckDB connectivity."""

from src.db import get_connection


def test_duckdb_connection_works() -> None:
    """In-memory DuckDB connection should execute basic SQL."""
    conn = get_connection()
    result = conn.execute("SELECT 42 AS answer").fetchone()
    assert result == (42,)
