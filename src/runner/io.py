from __future__ import annotations

import pandas as pd


def load_input(path: str, fmt: str) -> pd.DataFrame:
    fmt = fmt.lower()
    if fmt == "csv":
        return pd.read_csv(path, parse_dates=["order_date"])
    if fmt == "parquet":
        df = pd.read_parquet(path)
        if "order_date" in df.columns:
            df["order_date"] = pd.to_datetime(df["order_date"])
        return df
    raise ValueError(f"Unsupported input format: {fmt}")