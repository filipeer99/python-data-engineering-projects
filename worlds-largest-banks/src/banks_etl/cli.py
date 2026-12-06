"""Command-line interface: `banks-etl` or `python -m banks_etl`."""

import argparse
import logging
from pathlib import Path

from banks_etl import config
from banks_etl.exceptions import BanksETLError
from banks_etl.logger import setup_logging
from banks_etl.pipeline import run

logger = logging.getLogger("banks_etl")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="banks-etl",
        description="ETL pipeline for the world's largest banks by market capitalization.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=config.OUTPUT_DIR,
        help="folder for the CSV and SQLite outputs (default: %(default)s)",
    )
    parser.add_argument(
        "--exchange-rates",
        type=Path,
        default=config.EXCHANGE_RATE_CSV,
        help="CSV file with Currency,Rate columns (default: %(default)s)",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=config.LOG_FILE,
        help="log file, appended on every run (default: %(default)s)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="minimum level shown in the logs (default: %(default)s)",
    )
    parser.add_argument(
        "--skip-queries",
        action="store_true",
        help="load the data but do not run the SQL queries",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Run the pipeline and return the exit code (0 = success, 1 = failure)."""
    args = parse_args(argv)
    setup_logging(args.log_file, getattr(logging, args.log_level))

    try:
        run(
            output_dir=args.output_dir,
            exchange_rate_csv=args.exchange_rates,
            run_analysis=not args.skip_queries,
        )
    except BanksETLError as exc:
        logger.error("Pipeline failed: %s: %s", type(exc).__name__, exc)
        return 1
    return 0
