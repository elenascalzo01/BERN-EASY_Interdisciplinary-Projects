import json
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.mock_extract import follow_ups, mock_extract
from app.mock_files import describe_file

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


class TaskRequest(BaseModel):
    """Same shape as Elena's TaskRequest (only the fields we use now)."""
    task_id: str | None = None
    message: str


def now() -> str:
    """Current time in the same format as the mock data."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@app.post("/tasks", status_code=201)
def create_task(req: TaskRequest):
    """New task from a chat message: state DRAFT + extracted parameters."""
    task_id = f"task_{len(TASKS) + 1:04d}"
    task = {
        "task_id": task_id,
        "user_id": "user_01",
        "state": "DRAFT",
        "failed_step": None,
        "request_draft": mock_extract(req.message),
        "request": None,
        "inventory": {"task_id": task_id, "files": [], "complete": False},
        "validation": None,
        "package": None,
        "job": None,
        "error": None,
        "history": [],
        "created_at": now(),
    }
    TASKS[task_id] = task
    return task



@app.post("/tasks/{task_id}/messages")
def add_message(task_id: str, req: TaskRequest):
    """Continue the chat: the new message fills the fields still missing."""
    task = load_task(task_id)
    if task["state"] != "DRAFT":
        raise HTTPException(status_code=409, detail="Task is already confirmed")
    draft = task["request_draft"]
    new = mock_extract(req.message)
    for field, value in new.items():
        if field != "follow_up_questions" and value and not draft.get(field):
            draft[field] = value
    draft["follow_up_questions"] = follow_ups(draft)
    return task


class ProcessingRequest(BaseModel):
    """Same fields as Elena's ProcessingRequest (what the user confirms)."""
    stations: list[str] = Field(min_length=1)
    start_date: str
    end_date: str
    gnss_systems: list[str] = Field(min_length=1)
    sampling_interval_s: float = Field(gt=0)
    strategy: str = Field(min_length=1)
    confirmed_by_user: bool


@app.post("/tasks/{task_id}/confirm")
def confirm_task(task_id: str, req: ProcessingRequest):
    """User clicked Confirm: DRAFT -> CONFIRMED (never without the user)."""
    task = load_task(task_id)
    if task["state"] != "DRAFT":
        raise HTTPException(status_code=409, detail="Task is already confirmed")
    if not req.confirmed_by_user:
        raise HTTPException(status_code=422, detail="confirmed_by_user must be true")
    task["request"] = {**req.model_dump(), "confirmed_at": now()}
    task["state"] = "CONFIRMED"
    task["history"].append(
        {"at": now(), "from_state": "DRAFT", "to_state": "CONFIRMED",
         "reason": "user confirmed request"}
    )
    return task


@app.post("/tasks/{task_id}/files")
async def upload_files(task_id: str, files: list[UploadFile] = File(...)):
    """User attached files in the chat: add them to the inventory."""
    task = load_task(task_id)
    inventory = task["inventory"]
    for upload in files:
        content = await upload.read()
        file_id = f"F{len(inventory['files']) + 1:04d}"
        inventory["files"].append(describe_file(file_id, upload.filename, content))
    return inventory