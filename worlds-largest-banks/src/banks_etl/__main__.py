"""Allow running the pipeline with `python -m banks_etl`."""

import logging
import sys

from banks_etl.exceptions import BanksETLError
from banks_etl.pipeline import run

if __name__ == "__main__":
    try:
        run()
    except BanksETLError as exc:
        logging.getLogger("banks_etl").error("Pipeline failed: %s: %s", type(exc).__name__, exc)
        sys.exit(1)
