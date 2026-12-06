"""Transform step: convert market cap from USD to other currencies."""

import logging
from pathlib import Path

import pandas as pd

from banks_etl.exceptions import DataValidationError

logger = logging.getLogger(__name__)


def load_exchange_rates(csv_path: Path) -> dict[str, float]:
    """Read the exchange rate CSV into {currency: rate}, validating its content."""
    rates_df = pd.read_csv(csv_path)

    if list(rates_df.columns) != ["Currency", "Rate"]:
        found = list(rates_df.columns)
        raise DataValidationError(
            f"Exchange rate file must have columns ['Currency', 'Rate'], got {found}"
        )
    rates = {
        str(cur): float(rate)
        for cur, rate in zip(rates_df["Currency"], rates_df["Rate"], strict=True)
    }

    invalid = {cur: rate for cur, rate in rates.items() if rate <= 0}
    if invalid:
        raise DataValidationError(f"Exchange rates must be positive: {invalid}")
    return rates


def transform(df: pd.DataFrame, csv_path: Path, currencies: list[str]) -> pd.DataFrame:
    """Add one MC_<CUR>_Billion column per currency, rounded to 2 decimals.

    Returns a new DataFrame; the input is not modified.
    """
    rates = load_exchange_rates(csv_path)

    missing = [cur for cur in currencies if cur not in rates]
    if missing:
        raise DataValidationError(f"No exchange rate for: {missing}")

    df = df.copy()
    for cur in currencies:
        df[f"MC_{cur}_Billion"] = (df["MC_USD_Billion"] * rates[cur]).round(2)

    logger.info("Converted market cap to %s", ", ".join(currencies))
    return df
