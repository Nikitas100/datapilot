
from pathlib import Path

import duckdb


# Find the root directory of the DataPilot project.
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Store the database inside the project's data directory.
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "datapilot.duckdb"


def get_connection() -> duckdb.DuckDBPyConnection:
    """
    Create and return a connection to the persistent DuckDB database.

    Creates the data directory if it does not already exist.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(database=str(DB_PATH))

    return connection
