# World's Largest Banks: ETL Pipeline

[![CI](https://github.com/filipeer99/python-data-engineering-projects/actions/workflows/worlds-largest-banks.yml/badge.svg)](https://github.com/filipeer99/python-data-engineering-projects/actions/workflows/worlds-largest-banks.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-blue)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![mypy](https://img.shields.io/badge/mypy-strict-blue)](https://mypy-lang.org/)

This pipeline scrapes the top 10 banks by market capitalization from Wikipedia, converts
their market cap from USD to GBP, EUR and INR, and saves the result to a CSV file and a
SQLite database.

I first built it as the final project of the
[IBM Data Engineering Professional Certificate](https://www.coursera.org/professional-certificates/ibm-data-engineer).
The course version was a single script. Afterwards I reworked it the way I would expect a
pipeline to look in a real team: split into modules, with tests, type checking and CI.

## How it works

```mermaid
flowchart LR
    A[Wikipedia page<br/>archived snapshot] --> B[Extract]
    B --> V1{Validate}
    V1 --> C[Transform]
    R[(exchange_rate.csv)] --> C
    C --> V2{Validate}
    V2 --> D[(CSV)]
    V2 --> E[(SQLite)]
    E --> Q[SQL queries]
```

1. **Extract**: downloads the page and parses the table under the "By market capitalization" heading.
2. **Validate**: checks columns, nulls, duplicates and value ranges. If something is off, the run stops here.
3. **Transform**: converts the USD values using the rates in `data/raw/exchange_rate.csv`.
4. **Validate** again, now with the new columns.
5. **Load**: writes the CSV and the `Largest_banks` table in SQLite.
6. **Query**: runs each file in `sql/` and prints the result.

## What changed from the course version

- Split the script into a package (`src/banks_etl/`) with one module per stage.
- The extract step uses a timeout and retries, and finds the table by its heading instead of `tables[0]`.
- Added data validation between stages and custom exceptions, so a failure says what went wrong.
- Replaced the hand-written log function with Python's `logging` module.
- Moved the SQL queries into `.sql` files.
- Added a CLI (`banks-etl`) with options for paths and log level.
- Wrote 27 tests with pytest. They run offline, using a saved copy of the page.
- Set up ruff, mypy (strict) and a GitHub Actions workflow that runs everything on Python 3.11 to 3.13.

## Running it

You need Python 3.11 or newer.

```bash
cd worlds-largest-banks
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e . --no-deps

banks-etl
```

`python -m banks_etl` works too. Some options:

```bash
banks-etl --help
banks-etl --output-dir /tmp/banks --log-level DEBUG
banks-etl --exchange-rates my_rates.csv --skip-queries
```

The outputs go to `data/output/` and the log to `logs/code_log.txt`.

## Example output

```text
2026-Dec-06-14:39:31 | INFO    | banks_etl.pipeline | Preliminaries complete. Initiating ETL process
2026-Dec-06-14:39:33 | INFO    | banks_etl.extract | Extracted 10 rows
2026-Dec-06-14:39:33 | INFO    | banks_etl.transform | Converted market cap to GBP, EUR, INR
2026-Dec-06-14:39:33 | INFO    | banks_etl.load | Wrote 10 rows to table 'Largest_banks'
...

[02_avg_market_cap_gbp.sql]
SELECT AVG(MC_GBP_Billion) AS avg_mc_gbp_billion FROM Largest_banks;
   avg_mc_gbp_billion
0             151.987
```

First rows of the final table:

| Name | MC_USD_Billion | MC_GBP_Billion | MC_EUR_Billion | MC_INR_Billion |
|---|---:|---:|---:|---:|
| JPMorgan Chase | 432.92 | 346.34 | 402.62 | 35910.71 |
| Bank of America | 231.52 | 185.22 | 215.31 | 19204.58 |
| Industrial and Commercial Bank of China | 194.56 | 155.65 | 180.94 | 16138.75 |

## Project layout

```
worlds-largest-banks/
├── src/banks_etl/
│   ├── cli.py          # command-line entry point
│   ├── pipeline.py     # runs the stages in order
│   ├── extract.py
│   ├── transform.py
│   ├── validate.py
│   ├── load.py
│   ├── logger.py
│   ├── exceptions.py
│   └── config.py       # URL, paths and defaults
├── sql/                # one query per file
├── data/raw/           # exchange rates (input)
├── tests/              # pytest suite and HTML fixture
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

## Tests and checks

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
mypy
pytest
```

CI runs the same commands on every push that touches this folder.

## Notes on some decisions

**Why an archived page?** The live Wikipedia article keeps changing. Using a fixed
[Wayback Machine snapshot](https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks)
keeps the input stable, so the numbers are reproducible.

**Why look for the heading instead of the first table?** If a table is ever added above
this one, `tables[0]` would quietly return the wrong data. Searching under the heading
either finds the right table or fails with a clear error.

**Why isn't numpy pinned?** pandas already depends on it, and the latest numpy doesn't
support Python 3.11. Leaving it to pandas lets pip pick a compatible version for each
Python version. I ran into this when testing on 3.11.

**Why offline tests?** The tests use a 15 KB copy of the relevant part of the page, so they
take under a second and don't break if the site is down.

## Ideas for later

- Schedule it with Airflow or cron.
- Load into PostgreSQL and run everything with Docker Compose.
- Get exchange rates from an API instead of a static file.
- Keep a history of runs instead of replacing the table each time.

## Data

Bank data comes from [Wikipedia's List of largest banks](https://en.wikipedia.org/wiki/List_of_largest_banks)
(snapshot from 2023-09-08), licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The exchange rates are the fixed values provided in the IBM course.
