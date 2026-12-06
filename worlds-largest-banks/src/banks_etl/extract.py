"""Extract step: download the page and parse the market capitalization table."""

import logging

import pandas as pd
import requests
from bs4 import BeautifulSoup, Tag
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from banks_etl import config

logger = logging.getLogger(__name__)


class ExtractionError(Exception):
    """Raised when the page cannot be downloaded or the table cannot be parsed."""


def fetch_html(url: str) -> str:
    """Download a page, retrying on temporary errors (429 and 5xx)."""
    retry = Retry(
        total=config.MAX_RETRIES,
        backoff_factor=1,  # waits 1s, 2s, 4s between attempts
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        session.headers["User-Agent"] = config.USER_AGENT
        try:
            response = session.get(url, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ExtractionError(f"Could not download {url}: {exc}") from exc

    logger.info("Downloaded %s (%d bytes)", url, len(response.content))
    return response.text


def find_table(soup: BeautifulSoup, heading: str) -> Tag:
    """Return the first <table> after the heading whose text matches `heading`."""
    for tag in soup.find_all(["h2", "h3"]):
        if heading.lower() in tag.get_text(" ", strip=True).lower():
            table = tag.find_next("table")
            if table is not None:
                return table
    raise ExtractionError(f"Table under heading '{heading}' not found")


def parse_table(html: str, table_attribs: list[str], heading: str = config.TABLE_HEADING) -> pd.DataFrame:
    """Parse the bank name and market cap (USD billion) from the page HTML."""
    soup = BeautifulSoup(html, "lxml")
    table = find_table(soup, heading)

    records = []
    for row in table.find_all("tr"):
        cols = row.find_all("td")
        if len(cols) < 3:  # header row (only <th>) or malformed row
            continue
        bank_name = cols[1].get_text(strip=True)
        raw_value = cols[2].get_text(strip=True).replace(",", "")
        try:
            market_cap = float(raw_value)
        except ValueError as exc:
            raise ExtractionError(f"Invalid market cap '{raw_value}' for '{bank_name}'") from exc
        records.append({table_attribs[0]: bank_name, table_attribs[1]: market_cap})

    if not records:
        raise ExtractionError("Table found but no data rows were parsed")

    return pd.DataFrame(records, columns=table_attribs)


def extract(url: str, table_attribs: list[str]) -> pd.DataFrame:
    """Download the page and return the market capitalization table."""
    df = parse_table(fetch_html(url), table_attribs)

    if len(df) != config.EXPECTED_ROWS:
        logger.warning("Expected %d rows, got %d", config.EXPECTED_ROWS, len(df))
    logger.info("Extracted %d rows", len(df))
    return df
