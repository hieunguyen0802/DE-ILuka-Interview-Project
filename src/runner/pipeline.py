from __future__ import annotations

import uuid

from rich.console import Console

from runner.anomaly import check_rowcount_drop, update_history
from runner.artifacts import RunArtifact, utcnow_iso, write_artifact
from runner.io import load_input
from runner.staging import write_staging
from runner.validate import validate_df

console = Console()


def run_pipeline(cfg: dict, artifact_path: str = "logs/run_artifact.json") -> int:
    run_id = str(uuid.uuid4())
    artifact = RunArtifact(run_id=run_id, started_at=utcnow_iso())
    artifact.input_format = cfg["input"]["format"]
    artifact.input_path = cfg["input"]["path"]

    anom_cfg = cfg.get("validation", {}).get("anomaly", {})
    history_file = anom_cfg.get("history_file")

    try:
        df = load_input(cfg["input"]["path"], cfg["input"]["format"])
        df.columns = [c.strip().lower() for c in df.columns]
        artifact.rows = int(len(df))

        v = validate_df(df, cfg.get("validation", {}))
        if not v.ok:
            artifact.status = "failed"
            artifact.errors.extend(v.errors)
            artifact.finished_at = utcnow_iso()
            write_artifact(artifact_path, artifact)
            console.print("[red]Validation failed[/red]")
            for e in v.errors:
                console.print(f"- {e}")
            return 2

        if anom_cfg.get("enabled", False) and history_file:
            ok, msg = check_rowcount_drop(
                history_path=history_file,
                current_rows=int(len(df)),
                max_drop_ratio=float(anom_cfg["max_drop_ratio"]),
            )
            if not ok:
                artifact.status = "failed"
                artifact.errors.append(msg or "Rowcount anomaly detected.")
                artifact.finished_at = utcnow_iso()
                write_artifact(artifact_path, artifact)
                console.print("[red]Anomaly check failed[/red]")
                console.print(msg)
                update_history(history_file, int(len(df)), ok=False)
                return 4

        stg_cfg = cfg.get("staging", {})
        if stg_cfg.get("enabled", True):
            artifact.staging = write_staging(
                df,
                out_dir=stg_cfg["out_dir"],
                out_format=stg_cfg.get("out_format", "parquet"),
            )

        artifact.status = "success"
        artifact.finished_at = utcnow_iso()
        write_artifact(artifact_path, artifact)

        if anom_cfg.get("enabled", False) and history_file:
            update_history(history_file, int(len(df)), ok=True)

        console.print("[green]Pipeline success[/green]")
        console.print(f"Artifact: {artifact_path}")
        return 0

    except Exception as e:
        artifact.status = "failed"
        artifact.errors.append(f"Unhandled exception: {type(e).__name__}: {e}")
        artifact.finished_at = utcnow_iso()
        write_artifact(artifact_path, artifact)
        console.print("[red]Pipeline crashed[/red]")
        console.print(str(e))
        return 10