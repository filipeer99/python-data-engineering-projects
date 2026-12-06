"""Run the full ETL: extract -> transform -> load -> queries."""

import logging
import sqlite3
from contextlib import closing
from pathlib import Path

from banks_etl import config
from banks_etl.extract import extract
from banks_etl.load import load_to_csv, load_to_db, run_queries
from banks_etl.transform import transform
from banks_etl.validate import validate_banks

logger = logging.getLogger(__name__)


def run(
    output_dir: Path = config.OUTPUT_DIR,
    exchange_rate_csv: Path = config.EXCHANGE_RATE_CSV,
    run_analysis: bool = True,
) -> None:
    """Extract, transform and load the banks data, then run the SQL queries."""
    logger.info("Preliminaries complete. Initiating ETL process")

    # Extract
    df = extract(config.URL, config.TABLE_ATTRIBS)
    validate_banks(df, config.TABLE_ATTRIBS)
    logger.info("Data extraction complete. Initiating Transformation process")

    # Transform
    df = transform(df, exchange_rate_csv, config.TARGET_CURRENCIES)
    output_columns = config.TABLE_ATTRIBS + [
        f"MC_{cur}_Billion" for cur in config.TARGET_CURRENCIES
    ]
    validate_banks(df, output_columns)
    logger.info("Data transformation complete. Initiating Loading process")

    # Load
    output_dir.mkdir(parents=True, exist_ok=True)
    load_to_csv(df, output_dir / config.OUTPUT_CSV_NAME)
    logger.info("Data saved to CSV file")

    # closing() guarantees the connection is closed even if an error happens
    with closing(sqlite3.connect(output_dir / config.DB_NAME)) as connection:
        logger.info("SQL Connection initiated")

        load_to_db(df, connection, config.TABLE_NAME)
        logger.info("Data loaded to Database as a table, Executing queries")

        if run_analysis:
            run_queries(config.SQL_DIR, connection)
        logger.info("Process Complete")

    logger.info("Server Connection closed")
