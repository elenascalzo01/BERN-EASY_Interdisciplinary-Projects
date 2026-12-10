from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_task_returns_mock_task():
    r = client.get("/tasks/task_0001")
    assert r.status_code == 200
    assert r.json()["task_id"] == "task_0001"


def test_get_report_has_findings():
    r = client.get("/tasks/task_0001/report")
    assert r.status_code == 200
    assert len(r.json()["findings"]) > 0


def test_unknown_task_returns_404():
    r = client.get("/tasks/does_not_exist")
    assert r.status_code == 404