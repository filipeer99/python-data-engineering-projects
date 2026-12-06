"""Allow running the pipeline with `python -m banks_etl`."""

import sys

from banks_etl.cli import main

if __name__ == "__main__":
    sys.exit(main())
