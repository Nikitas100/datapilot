
import pytest

from database.query_engine import (
    ingest_csv,
    inspect_table,
    run_query,
)


def test_ingest_csv():
    result = ingest_csv("data/sample/sales.csv", "test_sales")

    assert result["status"] == "success"
    assert result["row_count"] == 12
    assert result["table_name"] == "test_sales"


def test_inspect_table():
    result = inspect_table("test_sales")

    assert result["row_count"] == 12
    assert len(result["schema"]) == 8


def test_run_query():
    result = run_query(
        "SELECT COUNT(*) AS total FROM test_sales"
    )

    assert result.iloc[0]["total"] == 12


def test_reject_unsafe_query():
    with pytest.raises(ValueError):
        run_query("DROP TABLE test_sales")


def test_reject_invalid_table_name():
    with pytest.raises(ValueError):
        ingest_csv("data/sample/sales.csv", "sales; DROP TABLE sales")
