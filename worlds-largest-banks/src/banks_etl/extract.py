"""Extract step: scrape the market capitalization table."""

import pandas as pd
import requests
from bs4 import BeautifulSoup


def extract(url, table_attribs):
    """Scrape the 'By market capitalization' table into a DataFrame."""
    page = requests.get(url).text
    data = BeautifulSoup(page, "lxml")

    # First table on the page = "By market capitalization"
    rows = data.find_all("tbody")[0].find_all("tr")

    records = []
    for row in rows:
        col = row.find_all("td")
        if len(col) != 0:  # header row only has <th>, so it is skipped
            bank_name = col[1].get_text(strip=True)
            market_cap = float(col[2].contents[0][:-1])  # drop trailing '\n'
            records.append({table_attribs[0]: bank_name, table_attribs[1]: market_cap})

    return pd.DataFrame(records, columns=table_attribs)
