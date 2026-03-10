from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def write_staging(df: pd.DataFrame, out_dir: str, out_format: str = "parquet") -> dict[str, Any]:
    Path(out_dir).mkdir(parents=True, exist_ok=True)

    if out_format.lower() == "parquet":
        out_path = str(Path(out_dir) / "data.parquet")
        df.to_parquet(out_path, index=False)
    elif out_format.lower() == "csv":
        out_path = str(Path(out_dir) / "data.csv")
        df.to_csv(out_path, index=False)
    else:
        raise ValueError(f"Unsupported staging format: {out_format}")

    manifest = {"path": out_path, "rows": int(len(df)), "columns": list(df.columns)}
    Path(out_dir, "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest