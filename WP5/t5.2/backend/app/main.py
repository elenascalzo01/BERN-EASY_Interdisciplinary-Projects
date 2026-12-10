import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI(title="BERN-EASY backend", version="0.2.0")

# Mock data (Elena's T2.1 example) until the real modules are connected
MOCK_DIR = Path(__file__).parent / "mock_data"


def load_task(task_id: str) -> dict:
    """Read a mock task from mock_data/<task_id>.json, or 404."""
    path = MOCK_DIR / f"{task_id}.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return json.loads(path.read_text(encoding="utf-8"))


@app.get("/health")
def health():
    """Simple check that the backend is alive."""
    return {"status": "ok"}


@app.get("/tasks/{task_id}")
def get_task(task_id: str):
    """Whole task record (TaskRecord): request, files, state."""
    return load_task(task_id)


@app.get("/tasks/{task_id}/report")
def get_report(task_id: str):
    """Validation report (ValidationReport) of a task."""
    return load_task(task_id)["validation"]