"""Run the full ETL: extract -> transform -> load -> queries."""

import logging
import sqlite3

from banks_etl import config
from banks_etl.extract import extract
from banks_etl.load import load_to_csv, load_to_db, run_query
from banks_etl.logger import setup_logging
from banks_etl.transform import transform
from banks_etl.validate import validate_banks

logger = logging.getLogger(__name__)


def run():
    setup_logging()
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("Preliminaries complete. Initiating ETL process")

    df = extract(config.URL, config.TABLE_ATTRIBS)
    validate_banks(df, config.TABLE_ATTRIBS)
    logger.info("Data extraction complete. Initiating Transformation process")

    df = transform(df, config.EXCHANGE_RATE_CSV, config.TARGET_CURRENCIES)
    output_columns = config.TABLE_ATTRIBS + [f"MC_{cur}_Billion" for cur in config.TARGET_CURRENCIES]
    validate_banks(df, output_columns)
    logger.info("Data transformation complete. Initiating Loading process")

    load_to_csv(df, config.OUTPUT_CSV)
    logger.info("Data saved to CSV file")

    sql_connection = sqlite3.connect(config.DB_PATH)
    logger.info("SQL Connection initiated")

    load_to_db(df, sql_connection, config.TABLE_NAME)
    logger.info("Data loaded to Database as a table, Executing queries")

    table = config.TABLE_NAME
    run_query(f"SELECT * FROM {table}", sql_connection)
    run_query(f"SELECT AVG(MC_GBP_Billion) FROM {table}", sql_connection)
    run_query(f"SELECT Name FROM {table} LIMIT 5", sql_connection)
    logger.info("Process Complete")

    sql_connection.close()
    logger.info("Server Connection closed")
