from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_history(path: str) -> dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"last_success_rows": None, "runs": []}
    return json.loads(p.read_text())


def update_history(path: str, rows: int, ok: bool) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    hist = load_history(path)
    hist["runs"].append({"rows": rows, "ok": ok})
    if ok:
        hist["last_success_rows"] = rows
    p.write_text(json.dumps(hist, indent=2))


def check_rowcount_drop(history_path: str, current_rows: int, max_drop_ratio: float) -> tuple[bool, str | None]:
    hist = load_history(history_path)
    prev = hist.get("last_success_rows")
    if prev is None or prev == 0:
        return True, None

    drop_ratio = (prev - current_rows) / prev
    if drop_ratio > max_drop_ratio:
        return (
            False,
            f"Rowcount anomaly: previous={prev}, current={current_rows}, drop_ratio={drop_ratio:.2%} > {max_drop_ratio:.2%}",
        )
    return True, None