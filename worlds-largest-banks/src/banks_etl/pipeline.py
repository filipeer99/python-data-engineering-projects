"""Run the full ETL: extract -> transform -> load -> queries."""

import logging
import sqlite3
from contextlib import closing

from banks_etl import config
from banks_etl.extract import extract
from banks_etl.load import load_to_csv, load_to_db, run_queries
from banks_etl.logger import setup_logging
from banks_etl.transform import transform
from banks_etl.validate import validate_banks

logger = logging.getLogger(__name__)


def run():
    setup_logging()
    logger.info("Preliminaries complete. Initiating ETL process")

    # Extract
    df = extract(config.URL, config.TABLE_ATTRIBS)
    validate_banks(df, config.TABLE_ATTRIBS)
    logger.info("Data extraction complete. Initiating Transformation process")

    # Transform
    df = transform(df, config.EXCHANGE_RATE_CSV, config.TARGET_CURRENCIES)
    output_columns = config.TABLE_ATTRIBS + [f"MC_{cur}_Billion" for cur in config.TARGET_CURRENCIES]
    validate_banks(df, output_columns)
    logger.info("Data transformation complete. Initiating Loading process")

    # Load
    load_to_csv(df, config.OUTPUT_CSV)
    logger.info("Data saved to CSV file")

    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # closing() guarantees the connection is closed even if an error happens
    with closing(sqlite3.connect(config.DB_PATH)) as connection:
        logger.info("SQL Connection initiated")

        load_to_db(df, connection, config.TABLE_NAME)
        logger.info("Data loaded to Database as a table, Executing queries")

        run_queries(config.SQL_DIR, connection)
        logger.info("Process Complete")

    logger.info("Server Connection closed")
