"""Logging setup: console output plus a persistent log file."""

import logging
from pathlib import Path

from banks_etl.config import LOG_FILE

DATE_FORMAT = "%Y-%b-%d-%H:%M:%S"  # e.g. 2026-Dec-06-14:30:00


def setup_logging(log_file: Path = LOG_FILE, level: int = logging.INFO) -> None:
    """Configure the root logger to write to the console and to a log file.

    The file keeps the original '<timestamp> : <message>' format and is
    appended to on every run, so it keeps the history of all executions.
    """
    log_file.parent.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("%(asctime)s : %(message)s", DATE_FORMAT))

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)-7s | %(name)s | %(message)s", DATE_FORMAT)
    )

    root = logging.getLogger()
    root.setLevel(level)
    root.handlers.clear()  # avoid duplicated lines if called more than once
    root.addHandler(file_handler)
    root.addHandler(console_handler)
