"""Shared fixtures: offline HTML snippet, sample data and a temp exchange-rate file."""

from pathlib import Path

import pandas as pd
import pytest

FIXTURES = Path(__file__).parent / "fixtures"

TOP_10_BANKS = [
    "JPMorgan Chase",
    "Bank of America",
    "Industrial and Commercial Bank of China",
    "Agricultural Bank of China",
    "HDFC Bank",
    "Wells Fargo",
    "HSBC Holdings PLC",
    "Morgan Stanley",
    "China Construction Bank",
    "Bank of China",
]


@pytest.fixture
def top_10_banks() -> list[str]:
    return TOP_10_BANKS


@pytest.fixture
def page_html() -> str:
    """Trimmed copy of the archived Wikipedia page (no network needed)."""
    return (FIXTURES / "largest_banks_snippet.html").read_text(encoding="utf-8")


@pytest.fixture
def banks_df() -> pd.DataFrame:
    return pd.DataFrame(
        {"Name": ["JPMorgan Chase", "Bank of America"], "MC_USD_Billion": [432.92, 231.52]}
    )


@pytest.fixture
def rates_csv(tmp_path: Path) -> Path:
    path = tmp_path / "exchange_rate.csv"
    path.write_text("Currency,Rate\nEUR,0.93\nGBP,0.8\nINR,82.95\n")
    return path
