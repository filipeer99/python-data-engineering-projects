"""Data quality checks run between pipeline stages."""

import pandas as pd

from banks_etl.exceptions import DataValidationError


def validate_banks(df: pd.DataFrame, required_columns: list[str]) -> None:
    """Check schema and values of the banks DataFrame.

    Raises DataValidationError listing every problem found.
    """
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise DataValidationError(f"Missing columns: {missing}")

    problems = []
    if df.empty:
        problems.append("DataFrame is empty")
    if df[required_columns].isna().any().any():
        problems.append("Null values found")
    if df["Name"].duplicated().any():
        problems.append(
            f"Duplicated bank names: {df.loc[df['Name'].duplicated(), 'Name'].tolist()}"
        )

    numeric_cols = [c for c in required_columns if c != "Name"]
    for col in numeric_cols:
        if not pd.api.types.is_numeric_dtype(df[col]):
            problems.append(f"Column '{col}' is not numeric")
        elif (df[col] <= 0).any():
            problems.append(f"Column '{col}' has zero or negative values")

    if problems:
        raise DataValidationError("; ".join(problems))
