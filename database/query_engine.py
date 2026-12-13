
import re
from pathlib import Path

import pandas as pd

from database.connection import get_connection


def validate_table_name(table_name: str) -> str:
    """Validate a SQL table name."""
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", table_name):
        raise ValueError("Invalid table name.")

    return table_name


def ingest_csv(
    csv_path: str | Path,
    table_name: str = "sales",
) -> dict:
    """Load a CSV file into a persistent DuckDB table."""

    csv_path = Path(csv_path)

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    table_name = validate_table_name(table_name)

    dataframe = pd.read_csv(csv_path)

    if dataframe.empty:
        raise ValueError("The CSV file contains no data rows.")

    if len(dataframe.columns) == 0:
        raise ValueError("The CSV file contains no columns.")

    connection = get_connection()

    try:
        connection.register("incoming_dataframe", dataframe)

        connection.execute(
            f'''
            CREATE OR REPLACE TABLE "{table_name}"
            AS SELECT * FROM incoming_dataframe
            '''
        ).fetchall()

        row_result = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()

        row_count = row_result[0]

        # Consume the result before closing the connection.
        return {
            "table_name": table_name,
            "row_count": row_count,
            "columns": dataframe.columns.tolist(),
            "status": "success",
        }

    finally:
        # Closing the connection releases its registered objects too.
        connection.close()


def inspect_table(table_name: str) -> dict:
    """Inspect an existing DuckDB table."""

    table_name = validate_table_name(table_name)

    connection = get_connection()

    try:
        schema = connection.execute(
            f'DESCRIBE "{table_name}"'
        ).fetchall()

        columns = [
            {
                "column_name": row[0],
                "column_type": row[1],
            }
            for row in schema
        ]

        row_count = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        ).fetchone()[0]

        return {
            "table_name": table_name,
            "row_count": row_count,
            "schema": columns,
        }

    finally:
        connection.close()


    
def run_query(sql: str, max_rows: int = 1000) -> pd.DataFrame:
    """Execute a read-only SQL query and return results as a DataFrame."""

    if not isinstance(sql, str) or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    if not isinstance(max_rows, int) or not 1 <= max_rows <= 10000:
        raise ValueError("max_rows must be between 1 and 10000.")

    # Remove basic SQL comments before validation.
    cleaned_sql = re.sub(r"--[^\n]*|/\*.*?\*/", "", sql, flags=re.DOTALL).strip()

    # Allow only SELECT statements and CTEs.
    if not re.match(r"^(SELECT|WITH)\b", cleaned_sql, flags=re.IGNORECASE):
        raise ValueError("Only SELECT queries are allowed.")

    # Reject multiple statements.
    if ";" in cleaned_sql.rstrip(";"):
        raise ValueError("Only one SQL statement is allowed.")

    # Block common write or administrative commands.
    blocked = r"\b(CREATE|INSERT|UPDATE|DELETE|DROP|ALTER|COPY|ATTACH|DETACH|EXPORT|IMPORT|INSTALL|LOAD|CALL|PRAGMA|SET|RESET|VACUUM)\b"

    if re.search(blocked, cleaned_sql, flags=re.IGNORECASE):
        raise ValueError("This query contains a restricted SQL operation.")

    cleaned_sql = cleaned_sql.rstrip(";").strip()

    connection = get_connection()

    try:
        limited_sql = (
            f"SELECT * FROM ({cleaned_sql}) AS user_query "
            f"LIMIT {max_rows}"
        )

        result = connection.execute(limited_sql).fetchdf()
        return result

    finally:
        connection.close()

