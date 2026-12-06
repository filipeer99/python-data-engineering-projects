"""Load step: save to CSV and SQLite, and run the analysis queries."""

import logging
import sqlite3
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def load_to_csv(df: pd.DataFrame, output_path: Path) -> None:
    """Save the DataFrame as a CSV file (without the pandas index)."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info("Wrote %d rows to %s", len(df), output_path)


def load_to_db(df: pd.DataFrame, connection: sqlite3.Connection, table_name: str) -> None:
    """Save the DataFrame as a table, replacing it if it already exists.

    Runs inside a transaction: if anything fails, nothing is written.
    """
    with connection:
        df.to_sql(table_name, connection, if_exists="replace", index=False)
    logger.info("Wrote %d rows to table '%s'", len(df), table_name)


def run_query(query: str, connection: sqlite3.Connection) -> pd.DataFrame:
    """Run a query and return the result as a DataFrame."""
    return pd.read_sql(query, connection)


def run_queries(sql_dir: Path, connection: sqlite3.Connection) -> None:
    """Run every .sql file in `sql_dir` (in name order) and print the results.

    Query results are program output, so they go to the terminal with
    print(); the log file only records the pipeline stages.
    """
    for sql_file in sorted(sql_dir.glob("*.sql")):
        query = sql_file.read_text().strip()
        result = run_query(query, connection)
        print(f"\n[{sql_file.name}]\n{query}\n{result.to_string()}")
