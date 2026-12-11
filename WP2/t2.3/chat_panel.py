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
    return _summary(task["request_draft"])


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
    history = st.container(height=520, border=False)  # fixed height, scrolls inside
    for m in messages:
        history.chat_message(m["role"], avatar=AVATAR[m["role"]]).markdown(m["content"])

    prompt = st.chat_input("Message the assistant…", accept_file="multiple")
    if prompt:
        names = [f.name for f in prompt.files]
        shown = prompt.text or ""
        if names:
            shown += ("\n\n" if shown else "") + "Attached: " + ", ".join(names)
        messages.append({"role": "user", "content": shown})

        reply = _send_text(prompt.text) if prompt.text else ""
        if names:
            reply += ("\n\n" if reply else "") + (
                f"Received {len(names)} file(s). *(Upload to the backend comes in the next step.)*"
            )
        messages.append({"role": "assistant", "content": reply})
        st.rerun()


def page_layout():
    """Page content on the left, assistant on the right. Returns the left column."""
    main, side = st.columns([5, 3], gap="large")
    with side:
        chat_panel()
    return main