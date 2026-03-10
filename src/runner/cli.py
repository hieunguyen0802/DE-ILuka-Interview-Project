from __future__ import annotations

import typer
from runner.config import load_config
from runner.pipeline import run_pipeline

app = typer.Typer()


@app.command()
def run(
    config_path: str = typer.Option("config/config.yml"),
    artifact_path: str = typer.Option("logs/run_artifact.json"),
):
    cfg = load_config(config_path)
    code = run_pipeline(cfg, artifact_path=artifact_path)
    raise typer.Exit(code=code)


if __name__ == "__main__":
    app()