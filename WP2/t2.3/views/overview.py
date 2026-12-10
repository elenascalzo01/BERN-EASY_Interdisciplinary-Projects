"""Task overview: pipeline status, request parameters and input files."""
import streamlit as st

import ui
from api import BACKEND_URL, backend_ok, current_task_id, fetch
from chat_panel import page_layout

GNSS_NAMES = {"G": "GPS", "R": "GLONASS", "E": "Galileo", "C": "BeiDou", "J": "QZSS"}

main = page_layout()  # assistant panel on the right

with main:
    if not backend_ok():
        ui.alert(f"<strong>Backend unavailable.</strong> No response from {BACKEND_URL}.")
        st.stop()

    task = fetch(f"/tasks/{current_task_id()}")
    state, failed_step = task["state"], task.get("failed_step")

    ui.page_header("Processing task", task["task_id"], ui.status_pill(state, failed_step))

    # 1. Pipeline
    ui.card("Processing pipeline", ui.stepper(state, failed_step))
    if state == "FAILED":
        ui.alert(
            f"<strong>Processing stopped at {failed_step}.</strong> "
            "Resolve the blocking findings in the validation report, then resume from this step."
        )
        if st.button("Open validation report", type="primary"):
            st.switch_page("views/report.py")

    # 2. Request
    req = task.get("request") or task.get("request_draft") or {}
    start, end = req.get("start_date") or "–", req.get("end_date") or "–"
    ui.card(
        "Request",
        ui.key_values([
            ("Stations", ", ".join(req.get("stations") or []) or "–"),
            ("Period", start if start == end else f"{start} – {end}"),
            ("GNSS", ", ".join(GNSS_NAMES.get(g, g) for g in req.get("gnss_systems") or []) or "–"),
            ("Strategy", (req.get("strategy") or "–").replace("_", " ")),
        ]),
    )

    # 3. Input files
    files = (task.get("inventory") or {}).get("files", [])
    ui.card(f"Input files · {len(files)}", ui.files_table(files))
