"""Transform step: convert market cap from USD to other currencies."""

import numpy as np
import pandas as pd


def transform(df, csv_path):
    """Add MC_GBP_Billion, MC_EUR_Billion and MC_INR_Billion columns."""
    exchange_df = pd.read_csv(csv_path)
    exchange_rate = exchange_df.set_index("Currency").to_dict()["Rate"]

    gbp_rate = float(exchange_rate["GBP"])
    eur_rate = float(exchange_rate["EUR"])
    inr_rate = float(exchange_rate["INR"])

    df["MC_GBP_Billion"] = [np.round(x * gbp_rate, 2) for x in df["MC_USD_Billion"]]
    df["MC_EUR_Billion"] = [np.round(x * eur_rate, 2) for x in df["MC_USD_Billion"]]
    df["MC_INR_Billion"] = [np.round(x * inr_rate, 2) for x in df["MC_USD_Billion"]]

    return df
