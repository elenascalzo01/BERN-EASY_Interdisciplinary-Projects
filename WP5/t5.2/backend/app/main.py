import json
from pathlib import Path

from fastapi import FastAPI, HTTPException

app = FastAPI(title="BERN-EASY backend", version="0.3.0")

# Mock data (Elena's T2.1 example) until the real modules are connected
MOCK_DIR = Path(__file__).parent / "mock_data"

# In-memory task store: task_id -> TaskRecord (dict).
# Starts with the mock example(s); POST /tasks will add new ones.
# Everything is lost when the backend restarts - fine for a prototype.
TASKS: dict[str, dict] = {}
for path in MOCK_DIR.glob("*.json"):
    TASKS[path.stem] = json.loads(path.read_text(encoding="utf-8"))


def load_task(task_id: str) -> dict:
    """Return a task from the in-memory store, or 404."""
    if task_id not in TASKS:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return TASKS[task_id]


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