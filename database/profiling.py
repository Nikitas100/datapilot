
import re

from database.connection import get_connection


def validate_table_name(table_name: str) -> str:
    """Validate a DuckDB table name before using it in SQL."""

    if not table_name or not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*", table_name
    ):
        raise ValueError("Invalid dataset name.")

    return table_name


def quote_identifier(identifier: str) -> str:
    """Safely quote a database identifier."""
    return '"' + identifier.replace('"', '""') + '"'


def get_dataset_overview(table_name: str) -> dict:
    """
    Return dataset dimensions, schema and missing-value statistics.
    """

    table_name = validate_table_name(table_name)
    connection = get_connection()

    try:
        quoted_table = quote_identifier(table_name)

        # Get dataset schema
        schema_df = connection.execute(
            f"DESCRIBE SELECT * FROM {quoted_table}"
        ).fetchdf()

        columns = schema_df["column_name"].tolist()
        data_types = schema_df["column_type"].tolist()

        # Get total row count
        row_count = connection.execute(
            f"SELECT COUNT(*) FROM {quoted_table}"
        ).fetchone()[0]

        # Calculate missing values across all columns
        if columns:
            missing_expressions = []

            for index, column in enumerate(columns):
                quoted_column = quote_identifier(column)

                missing_expressions.append(
                    f"COALESCE(SUM(CASE WHEN {quoted_column} IS NULL "
                    f"THEN 1 ELSE 0 END), 0) AS missing_{index}"
                )

            missing_query = (
                f"SELECT {', '.join(missing_expressions)} "
                f"FROM {quoted_table}"
            )

            missing_counts = connection.execute(
                missing_query
            ).fetchone()
        else:
            missing_counts = []

        column_details = []

        for index, (column, data_type) in enumerate(
            zip(columns, data_types)
        ):
            missing = int(missing_counts[index]) if missing_counts else 0

            missing_percentage = (
                round((missing / row_count) * 100, 2)
                if row_count > 0
                else 0.0
            )

            column_details.append({
                "column_name": column,
                "data_type": data_type,
                "missing_values": missing,
                "missing_percentage": missing_percentage,
            })

        return {
            "dataset": table_name,
            "row_count": row_count,
            "column_count": len(columns),
            "columns": column_details,
        }

    finally:
        connection.close()


def get_dataset_preview(
    table_name: str,
    limit: int = 10,
):
    """Return a preview of the dataset as a Pandas DataFrame."""

    table_name = validate_table_name(table_name)

    if not 1 <= limit <= 100:
        raise ValueError("Preview limit must be between 1 and 100.")

    connection = get_connection()

    try:
        quoted_table = quote_identifier(table_name)

        dataframe = connection.execute(
            f"SELECT * FROM {quoted_table} LIMIT {limit}"
        ).fetchdf()

        return dataframe

    finally:
        connection.close()
