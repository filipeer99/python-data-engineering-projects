"""Load step: save to CSV and SQLite, and run queries."""

import pandas as pd


def load_to_csv(df, output_path):
    """Save the DataFrame as a CSV file."""
    df.to_csv(output_path)


def load_to_db(df, sql_connection, table_name):
    """Save the DataFrame as a table, replacing it if it already exists."""
    df.to_sql(table_name, sql_connection, if_exists="replace", index=False)


def run_query(query_statement, sql_connection):
    """Run a query and print the statement and its result.

    Query results are program output, so they go to the terminal with
    print(); the log file only records the pipeline stages.
    """
    result = pd.read_sql(query_statement, sql_connection)
    print(f"\n{query_statement}\n{result.to_string()}")
