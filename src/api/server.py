from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Autonomous Multi-Agent RAG Benchmark API", version="0.1.0")

ARTIFACTS_DIR = Path("data/artifacts/reports")
CHECKPOINTS_DB = Path("data/artifacts/checkpoints.sqlite3")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/runs")
def list_runs() -> dict[str, list[str]]:
    if not ARTIFACTS_DIR.exists():
        return {"runs": []}
    return {"runs": sorted(p.stem for p in ARTIFACTS_DIR.glob("*.json"))}


@app.get("/runs/{run_name}")
def get_run(run_name: str) -> dict:
    path = ARTIFACTS_DIR / f"{run_name}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="run_not_found")
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/checkpoints/{run_name}/{task_id}")
def get_checkpoint(run_name: str, task_id: str) -> dict:
    if not CHECKPOINTS_DB.exists():
        raise HTTPException(status_code=404, detail="checkpoints_db_not_found")
    with sqlite3.connect(CHECKPOINTS_DB) as conn:
        rows = conn.execute(
            "SELECT step, state_json FROM checkpoints WHERE run_name=? AND task_id=? ORDER BY step ASC",
            (run_name, task_id),
        ).fetchall()
    if not rows:
        raise HTTPException(status_code=404, detail="checkpoint_not_found")
    return {
        "run_name": run_name,
        "task_id": task_id,
        "steps": [{"step": step, "state": json.loads(state_json)} for step, state_json in rows],
    }