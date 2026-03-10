import pandas as pd
from runner.validate import validate_df


def test_validate_ok():
    df = pd.DataFrame(
        [
            {"order_id": 1, "customer_id": 10, "order_date": "2026-03-01", "amount": 1.0},
            {"order_id": 2, "customer_id": 11, "order_date": "2026-03-02", "amount": 2.0},
        ]
    )
    df["order_date"] = pd.to_datetime(df["order_date"])
    rules = {
        "primary_key": "order_id",
        "required_columns": ["order_id", "customer_id", "order_date", "amount"],
        "not_null": ["order_id", "customer_id", "order_date"],
    }
    r = validate_df(df, rules)
    assert r.ok


def test_validate_duplicate_pk_fails():
    df = pd.DataFrame(
        [
            {"order_id": 1, "customer_id": 10, "order_date": "2026-03-01", "amount": 1.0},
            {"order_id": 1, "customer_id": 10, "order_date": "2026-03-01", "amount": 1.0},
        ]
    )
    df["order_date"] = pd.to_datetime(df["order_date"])
    rules = {"primary_key": "order_id", "required_columns": ["order_id", "customer_id", "order_date", "amount"]}
    r = validate_df(df, rules)
    assert not r.ok