
from database.query_engine import run_query, validate_table_name


def get_regional_sales(table_name: str = "sales"):
    """
    Calculate total sales for each region.

    Revenue = quantity * unit_price
    """

    table_name = validate_table_name(table_name)

    sql = f"""
        SELECT
            region,
            SUM(quantity * unit_price) AS total_sales
        FROM {table_name}
        GROUP BY region
        ORDER BY total_sales DESC
    """

    return run_query(sql)


if __name__ == "__main__":
    results = get_regional_sales()

    print("\nREGIONAL SALES")
    print("=" * 40)
    print(results.to_string(index=False))
