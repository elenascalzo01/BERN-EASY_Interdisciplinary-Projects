"""Validation report: findings from the rule engine (B5) and the AI assistant (B3)."""
import streamlit as st

import ui
from api import current_task_id, fetch
from chat_panel import page_layout

ORDER = {"blocking": 0, "warning": 1, "info": 2}

main = page_layout()  # same assistant panel on the right

with main:
    task_id = current_task_id()
    report = fetch(f"/tasks/{task_id}/report")
    if report is None:  # new task: validation has not run yet
        ui.page_header("Validation report", task_id)
        ui.card("Status", '<div class="be-sub">No validation report yet. '
                'It appears here after the input files have been checked.</div>')
        st.stop()
    task = fetch(f"/tasks/{task_id}")
    file_names = {f["file_id"]: f["original_name"] for f in (task.get("inventory") or {}).get("files", [])}

    findings = report.get("findings", [])
    open_findings = [f for f in findings if f.get("result") != "passed"]
    not_done = report.get("checks_not_completed", [])

    ui.page_header(
        "Validation report",
        task_id,
        ui.pill(report.get("catalogue_version", "rule catalogue"), "muted"),
    )

    def count(sev: str) -> int:
        return sum(f.get("severity") == sev for f in open_findings)

    ui.stats([
        ("Blocking", count("blocking"), "#B91C1C"),
        ("Warnings", count("warning"), "#B45309"),
        ("Info", count("info"), "#1D4ED8"),
        ("Checks not completed", len(not_done), "#475569"),
    ])

    choice = st.segmented_control(
        "Filter", ["All", "Blocking", "Warning", "Info"], default="All", label_visibility="collapsed"
    )
    shown = [f for f in findings if choice in (None, "All") or f.get("severity") == choice.lower()]
    for f in sorted(shown, key=lambda f: ORDER.get(f.get("severity"), 9)):
        ui.finding_card(f, file_names)
    if not shown:
        st.caption("No findings in this category.")

    if not_done:
        ui.card(
            "Checks not completed",
            "<div class='be-sub'>These rules could not run, so their result is unknown: "
            + ", ".join(ui.pill(r, "muted") for r in not_done)
            + "</div>",
        )
