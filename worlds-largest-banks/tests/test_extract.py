import pytest
import requests

from banks_etl import extract as extract_module
from banks_etl.exceptions import ExtractionError
from banks_etl.extract import extract, fetch_html, parse_table
from conftest import TOP_10_BANKS

COLUMNS = ["Name", "MC_USD_Billion"]


def test_parse_table_returns_top_10_banks(page_html):
    df = parse_table(page_html, COLUMNS)

    assert list(df.columns) == COLUMNS
    assert df["Name"].tolist() == TOP_10_BANKS
    assert df.loc[0, "MC_USD_Billion"] == 432.92
    assert df["MC_USD_Billion"].dtype == float


def test_parse_table_picks_table_under_heading_not_the_next_one(page_html):
    # The snippet also contains the start of the "By total assets" table.
    df = parse_table(page_html, COLUMNS)
    assert len(df) == 10


def test_parse_table_handles_thousands_separator():
    html = """<h2>By market capitalization</h2><table>
    <tr><td>1</td><td>Big Bank</td><td>1,234.50\n</td></tr></table>"""
    assert parse_table(html, COLUMNS).loc[0, "MC_USD_Billion"] == 1234.5


@pytest.mark.parametrize(
    ("html", "message"),
    [
        ("<h2>Other section</h2><table></table>", "not found"),
        ("<h2>By market capitalization</h2><table><tr><th>Rank</th></tr></table>", "no data rows"),
        (
            "<h2>By market capitalization</h2><table><tr><td>1</td><td>X</td><td>n/a</td></tr></table>",
            "Invalid market cap",
        ),
    ],
)
def test_parse_table_errors(html, message):
    with pytest.raises(ExtractionError, match=message):
        parse_table(html, COLUMNS)


def test_extract_uses_downloaded_html(monkeypatch, page_html):
    monkeypatch.setattr(extract_module, "fetch_html", lambda url: page_html)
    df = extract("https://example.com", COLUMNS)
    assert len(df) == 10


def test_fetch_html_wraps_network_errors(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.ConnectionError("network down")

    monkeypatch.setattr(requests.Session, "get", fail)
    with pytest.raises(ExtractionError, match="Could not download"):
        fetch_html("https://example.com")
