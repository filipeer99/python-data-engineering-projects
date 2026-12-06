"""Project settings: source URL, file paths and table names."""

from pathlib import Path

# Project root = worlds-largest-banks/ (this file lives in src/banks_etl/)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = DATA_DIR / "output"
LOG_DIR = PROJECT_ROOT / "logs"

# Archived snapshot, so the table layout never changes
URL = (
    "https://web.archive.org/web/20230908091635/"
    "https://en.wikipedia.org/wiki/List_of_largest_banks"
)
TABLE_ATTRIBS = ["Name", "MC_USD_Billion"]

EXCHANGE_RATE_CSV = DATA_DIR / "raw" / "exchange_rate.csv"
OUTPUT_CSV = OUTPUT_DIR / "Largest_banks_data.csv"
DB_PATH = OUTPUT_DIR / "Banks.db"
TABLE_NAME = "Largest_banks"
LOG_FILE = LOG_DIR / "code_log.txt"
