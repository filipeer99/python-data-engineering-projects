import pandas as pd
import pytest

from banks_etl.exceptions import DataValidationError
from banks_etl.validate import validate_banks

COLUMNS = ["Name", "MC_USD_Billion"]


def test_valid_data_passes(banks_df):
    validate_banks(banks_df, COLUMNS)  # no exception


@pytest.mark.parametrize(
    ("data", "message"),
    [
        ({"Name": [], "MC_USD_Billion": []}, "empty"),
        ({"Name": ["A", "B"], "MC_USD_Billion": [1.0, None]}, "Null values"),
        ({"Name": ["A", "A"], "MC_USD_Billion": [1.0, 2.0]}, "Duplicated"),
        ({"Name": ["A", "B"], "MC_USD_Billion": [1.0, -5.0]}, "zero or negative"),
        ({"Name": ["A", "B"], "MC_USD_Billion": ["1", "2"]}, "not numeric"),
    ],
)
def test_invalid_data(data, message):
    with pytest.raises(DataValidationError, match=message):
        validate_banks(pd.DataFrame(data), COLUMNS)


def test_missing_column(banks_df):
    with pytest.raises(DataValidationError, match="Missing columns"):
        validate_banks(banks_df, COLUMNS + ["MC_GBP_Billion"])
