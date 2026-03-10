from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

import pandas as pd
from pydantic import BaseModel, Field, ValidationError


class OrderRow(BaseModel):
    order_id: int = Field(gt=0)
    customer_id: int = Field(gt=0)
    order_date: date
    amount: float = Field(ge=0)


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str]


def validate_df(df: pd.DataFrame, rules: dict[str, Any]) -> ValidationResult:
    errors: list[str] = []

    required_cols = set(rules.get("required_columns", []))
    missing = required_cols - set(df.columns)
    if missing:
        errors.append(f"Missing columns: {sorted(missing)}")
        return ValidationResult(ok=False, errors=errors)

    for col in rules.get("not_null", []):
        if df[col].isna().any():
            errors.append(f"Nulls found in column: {col}")

    pk = rules.get("primary_key")
    if pk:
        dupes = int(df[pk].duplicated().sum())
        if dupes > 0:
            errors.append(f"Duplicate primary key '{pk}' rows: {dupes}")

    # Optional row-level validation for the demo dataset
    row_errors = 0
    if {"order_id", "customer_id", "order_date", "amount"}.issubset(set(df.columns)):
        for i, rec in enumerate(df[["order_id", "customer_id", "order_date", "amount"]].to_dict("records")):
            try:
                OrderRow(**rec)
            except ValidationError as e:
                row_errors += 1
                if row_errors <= 5:
                    errors.append(f"Row {i} invalid: {e.errors()}")

        if row_errors > 5:
            errors.append(f"{row_errors} rows failed schema validation (showing first 5).")

    return ValidationResult(ok=(len(errors) == 0), errors=errors)