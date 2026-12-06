"""Load step: save to CSV and SQLite, and run queries."""

import pandas as pd


def load_to_csv(df, output_path):
    """Save the DataFrame as a CSV file."""
    df.to_csv(output_path)


def load_to_db(df, sql_connection, table_name):
    """Save the DataFrame as a table, replacing it if it already exists."""
    df.to_sql(table_name, sql_connection, if_exists="replace", index=False)


def run_query(query_statement, sql_connection):
    """Print the query and its result."""
    print(query_statement)
    print(pd.read_sql(query_statement, sql_connection))
