"""Allow running the pipeline with `python -m banks_etl`."""

import logging
import sys

from banks_etl.extract import ExtractionError
from banks_etl.pipeline import run

if __name__ == "__main__":
    try:
        run()
    except ExtractionError as exc:
        logging.getLogger("banks_etl").error("Extraction failed: %s", exc)
        sys.exit(1)
