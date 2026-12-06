"""Run the full ETL: extract -> transform -> load -> queries."""

import sqlite3

from banks_etl import config
from banks_etl.extract import extract
from banks_etl.load import load_to_csv, load_to_db, run_query
from banks_etl.logger import log_progress
from banks_etl.transform import transform


def run():
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    log_progress("Preliminaries complete. Initiating ETL process")

    df = extract(config.URL, config.TABLE_ATTRIBS)
    log_progress("Data extraction complete. Initiating Transformation process")

    df = transform(df, config.EXCHANGE_RATE_CSV)
    print(df)
    log_progress("Data transformation complete. Initiating Loading process")

    load_to_csv(df, config.OUTPUT_CSV)
    log_progress("Data saved to CSV file")

    sql_connection = sqlite3.connect(config.DB_PATH)
    log_progress("SQL Connection initiated")

    load_to_db(df, sql_connection, config.TABLE_NAME)
    log_progress("Data loaded to Database as a table, Executing queries")

    table = config.TABLE_NAME
    run_query(f"SELECT * FROM {table}", sql_connection)
    run_query(f"SELECT AVG(MC_GBP_Billion) FROM {table}", sql_connection)
    run_query(f"SELECT Name FROM {table} LIMIT 5", sql_connection)
    log_progress("Process Complete")

    sql_connection.close()
    log_progress("Server Connection closed")
