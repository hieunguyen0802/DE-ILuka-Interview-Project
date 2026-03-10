from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class RunArtifact:
    run_id: str
    started_at: str
    finished_at: str | None = None
    status: str = "started"
    input_path: str | None = None
    input_format: str | None = None
    rows: int | None = None
    errors: list[str] = None  # type: ignore
    staging: dict[str, Any] | None = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def write_artifact(path: str, artifact: RunArtifact) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(artifact.to_dict(), indent=2))