import pytest

from banks_etl.exceptions import DataValidationError
from banks_etl.transform import load_exchange_rates, transform


def test_load_exchange_rates(rates_csv):
    assert load_exchange_rates(rates_csv) == {"EUR": 0.93, "GBP": 0.8, "INR": 82.95}


def test_transform_adds_converted_columns(banks_df, rates_csv):
    df = transform(banks_df, rates_csv, ["GBP", "EUR", "INR"])

    assert list(df.columns) == [
        "Name",
        "MC_USD_Billion",
        "MC_GBP_Billion",
        "MC_EUR_Billion",
        "MC_INR_Billion",
    ]
    jpm = df.iloc[0]
    assert jpm["MC_GBP_Billion"] == 346.34
    assert jpm["MC_EUR_Billion"] == 402.62
    assert jpm["MC_INR_Billion"] == 35910.71


def test_transform_does_not_modify_input(banks_df, rates_csv):
    transform(banks_df, rates_csv, ["GBP"])
    assert list(banks_df.columns) == ["Name", "MC_USD_Billion"]


def test_transform_works_with_any_currency_in_the_file(banks_df, tmp_path):
    rates = tmp_path / "rates.csv"
    rates.write_text("Currency,Rate\nJPY,150\n")
    df = transform(banks_df, rates, ["JPY"])
    assert df.loc[0, "MC_JPY_Billion"] == 64938.0


def test_transform_missing_currency(banks_df, rates_csv):
    with pytest.raises(DataValidationError, match="No exchange rate for"):
        transform(banks_df, rates_csv, ["GBP", "JPY"])


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("Currency,Rate\nGBP,-1\n", "must be positive"),
        ("Moeda,Taxa\nGBP,0.8\n", "must have columns"),
    ],
)
def test_invalid_exchange_rate_file(tmp_path, content, message):
    path = tmp_path / "rates.csv"
    path.write_text(content)
    with pytest.raises(DataValidationError, match=message):
        load_exchange_rates(path)
