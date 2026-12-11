"""Assistant panel shown on the right of every page."""
import streamlit as st

import ui
from api import post

WELCOME = (
    "Hello. I can help you prepare a Bernese processing campaign. "
    "Tell me which stations and dates you want to process, or attach your RINEX files."
)
AVATAR = {"assistant": ":material/smart_toy:", "user": ":material/person:"}
GNSS_NAMES = {"G": "GPS", "R": "GLONASS", "E": "Galileo", "C": "BeiDou", "J": "QZSS"}


def _summary(draft: dict) -> str:
    """Turn the backend's request_draft into a readable chat answer."""
    start, end = draft.get("start_date"), draft.get("end_date")
    period = "–" if not start else (start if start == end else f"{start} – {end}")
    sampling = draft.get("sampling_interval_s")
    lines = [
        "Here is what I understood:",
        f"- **Stations:** {', '.join(draft.get('stations') or []) or '–'}",
        f"- **Period:** {period}",
        f"- **GNSS:** {', '.join(GNSS_NAMES.get(g, g) for g in draft.get('gnss_systems') or []) or '–'}",
        f"- **Sampling:** {f'{sampling:g} s' if sampling else '–'}",
        f"- **Strategy:** {(draft.get('strategy') or '–').replace('_', ' ')}",
    ]
    questions = draft.get("follow_up_questions") or []
    if questions:
        lines += ["", "To complete the request:"] + [f"- {q}" for q in questions]
    else:
        lines += ["", "The request is complete. Please check it on the left."]
    return "\n".join(lines)


def _send_text(text: str) -> str:
    """Send the message to the backend: continue the draft task, or start a new one."""
    draft_id = st.session_state.get("draft_task_id")
    task = post(f"/tasks/{draft_id}/messages", json={"message": text}) if draft_id else None
    if task is None:  # no draft yet (or it is gone): create a new task
        task = post("/tasks", json={"message": text})
    if task is None:
        return "Sorry, the backend did not answer. Please try again."
    st.session_state["draft_task_id"] = task["task_id"]
    st.session_state["task_id"] = task["task_id"]  # the pages on the left show this task
    st.session_state["draft"] = task["request_draft"]  # needed by the Confirm button
    return _summary(task["request_draft"])


def _send_files(files) -> str:
    """Upload the attached files to the draft task (create one if needed)."""
    if not st.session_state.get("draft_task_id"):
        _send_text("")  # empty message = new task with no parameters yet
    draft_id = st.session_state.get("draft_task_id")
    if not draft_id:
        return "Sorry, the backend did not answer. Please try again."
    upload = [("files", (f.name, f.getvalue(), f.type or "application/octet-stream")) for f in files]
    inventory = post(f"/tasks/{draft_id}/files", files=upload)
    if inventory is None:
        return "Sorry, the files could not be uploaded."
    added = inventory["files"][-len(files):]
    lines = [f"Added {len(added)} file(s) to {draft_id}:"]
    lines += [f"- `{f['original_name']}` – {f['file_type'].replace('_', ' ')}" for f in added]
    return "\n".join(lines)


def _confirm() -> str:
    """The user clicked Confirm: send the draft to POST /tasks/{id}/confirm."""
    draft_id = st.session_state["draft_task_id"]
    body = {k: v for k, v in st.session_state["draft"].items() if k != "follow_up_questions"}
    task = post(f"/tasks/{draft_id}/confirm", json={**body, "confirmed_by_user": True})
    if task is None:
        return "Sorry, the request could not be confirmed. Please try again."
    del st.session_state["draft_task_id"], st.session_state["draft"]  # next message = new task
    return f"Request confirmed. {draft_id} is now **{task['state']}**."


def chat_panel() -> None:
    ui.show("""
    <div class="be-chat-head">
      <div><div class="be-chat-title">Assistant</div>
      <div class="be-chat-sub">Ask about your task or attach files</div></div>
      <span class="be-online">Online</span>
    </div>""")

    messages = st.session_state.setdefault(
        "messages", [{"role": "assistant", "content": WELCOME}]
    )
    history = st.container(height=520, border=False, key="chat_history")  # scrolls inside; height set in ui.py CSS
    for m in messages:
        history.chat_message(m["role"], avatar=AVATAR[m["role"]]).markdown(m["content"])

    draft = st.session_state.get("draft")
    if draft and not draft.get("follow_up_questions"):
        if st.button("Confirm request", type="primary", icon=":material/check:", width="stretch"):
            messages.append({"role": "assistant", "content": _confirm()})
            st.rerun()

    prompt = st.chat_input("Message the assistant…", accept_file="multiple")
    if prompt:
        names = [f.name for f in prompt.files]
        shown = prompt.text or ""
        if names:
            shown += ("\n\n" if shown else "") + "Attached: " + ", ".join(names)
        messages.append({"role": "user", "content": shown})

        reply = _send_text(prompt.text) if prompt.text else ""
        if names:
            reply += ("\n\n" if reply else "") + _send_files(prompt.files)
        messages.append({"role": "assistant", "content": reply})
        st.rerun()


def page_layout():
    """Page content on the left, assistant on the right. Returns the left column."""
    main, side = st.columns([5, 3], gap="large")
    with side:
        chat_panel()
    return main