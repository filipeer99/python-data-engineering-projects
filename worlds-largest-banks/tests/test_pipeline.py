"""End-to-end test of the CLI, using the offline HTML instead of the network."""

import sqlite3
from contextlib import closing

import pytest

from banks_etl import extract as extract_module
from banks_etl.cli import main

COURSE_LOG_MESSAGES = [
    "Preliminaries complete. Initiating ETL process",
    "Data extraction complete. Initiating Transformation process",
    "Data transformation complete. Initiating Loading process",
    "Data saved to CSV file",
    "SQL Connection initiated",
    "Data loaded to Database as a table, Executing queries",
    "Process Complete",
    "Server Connection closed",
]


@pytest.fixture
def offline(monkeypatch, page_html):
    monkeypatch.setattr(extract_module, "fetch_html", lambda url: page_html)


def test_full_pipeline(offline, tmp_path):
    out_dir, log_file = tmp_path / "output", tmp_path / "etl.log"

    exit_code = main(["--output-dir", str(out_dir), "--log-file", str(log_file)])

    assert exit_code == 0
    assert (out_dir / "Largest_banks_data.csv").exists()

    with closing(sqlite3.connect(out_dir / "Banks.db")) as conn:
        rows, avg_gbp = conn.execute(
            "SELECT COUNT(*), ROUND(AVG(MC_GBP_Billion), 3) FROM Largest_banks"
        ).fetchone()
    assert rows == 10
    assert avg_gbp == 151.987

    log = log_file.read_text()
    positions = [log.index(msg) for msg in COURSE_LOG_MESSAGES]
    assert positions == sorted(positions), "log stages are out of order"


def test_pipeline_returns_1_on_failure(offline, tmp_path):
    bad_rates = tmp_path / "rates.csv"
    bad_rates.write_text("Currency,Rate\nEUR,0.93\n")  # GBP and INR missing

    exit_code = main(
        [
            "--output-dir",
            str(tmp_path / "output"),
            "--log-file",
            str(tmp_path / "etl.log"),
            "--exchange-rates",
            str(bad_rates),
        ]
    )

    assert exit_code == 1
    assert "Pipeline failed: DataValidationError" in (tmp_path / "etl.log").read_text()
