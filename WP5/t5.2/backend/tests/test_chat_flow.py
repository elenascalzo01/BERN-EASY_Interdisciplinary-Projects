from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

MESSAGE = "Process MEDI on 2026-02-26 with GPS and Galileo, 30 s"


def new_task(message: str = MESSAGE) -> dict:
    response = client.post("/tasks", json={"message": message})
    assert response.status_code == 201
    return response.json()


def test_create_task_extracts_parameters():
    task = new_task()
    assert task["state"] == "DRAFT"
    draft = task["request_draft"]
    assert draft["stations"] == ["MEDI"]
    assert draft["start_date"] == "2026-02-26"
    assert draft["gnss_systems"] == ["G", "E"]
    assert draft["sampling_interval_s"] == 30.0
    # strategy is missing -> the assistant must ask for it
    assert draft["strategy"] is None
    assert len(draft["follow_up_questions"]) == 1


def test_message_fills_missing_field():
    task = new_task()
    response = client.post(f"/tasks/{task['task_id']}/messages",
                           json={"message": "daily baseline please"})
    draft = response.json()["request_draft"]
    assert draft["strategy"] == "baseline_daily"
    assert draft["follow_up_questions"] == []
    assert draft["stations"] == ["MEDI"]  # earlier answer is kept


def test_confirm_changes_state_once():
    task = new_task()
    body = {**{k: v for k, v in task["request_draft"].items() if k != "follow_up_questions"},
            "strategy": "baseline_daily", "confirmed_by_user": True}
    url = f"/tasks/{task['task_id']}/confirm"

    first = client.post(url, json=body)
    assert first.status_code == 200
    assert first.json()["state"] == "CONFIRMED"
    assert first.json()["history"][-1]["to_state"] == "CONFIRMED"

    second = client.post(url, json=body)
    assert second.status_code == 409


def test_confirm_needs_the_user():
    task = new_task()
    body = {**{k: v for k, v in task["request_draft"].items() if k != "follow_up_questions"},
            "strategy": "baseline_daily", "confirmed_by_user": False}
    response = client.post(f"/tasks/{task['task_id']}/confirm", json=body)
    assert response.status_code == 422


def test_upload_files_updates_inventory():
    task = new_task()
    files = [
        ("files", ("MEDI00ITA_R_20260570000_01D_30S_MO.crx.gz", b"rinex", "application/gzip")),
        ("files", ("COD0OPSFIN_20260570000_01D_05M_ORB.SP3.gz", b"orbit", "application/gzip")),
    ]
    response = client.post(f"/tasks/{task['task_id']}/files", files=files)
    assert response.status_code == 200
    entries = response.json()["files"]
    assert [f["file_type"] for f in entries] == ["rinex_observation", "precise_orbit"]
    assert entries[0]["station"] == "MEDI00ITA"
    assert entries[0]["day"] == "2026-02-26"