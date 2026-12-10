"""Assistant panel shown on the right of every page."""
import streamlit as st

import ui

WELCOME = (
    "Hello. I can help you prepare a Bernese processing campaign. "
    "Tell me which stations and dates you want to process, or attach your RINEX files."
)
AVATAR = {"assistant": ":material/smart_toy:", "user": ":material/person:"}


def _mock_reply(text: str, file_names: list[str]) -> str:
    """Placeholder answer until the T2.2 LLM assistant is connected."""
    parts = []
    if file_names:
        parts.append(f"Received {len(file_names)} file(s): {', '.join(file_names)}.")
    if text:
        parts.append(f'Your message: "{text}".')
    parts.append("*Prototype – answers from the T2.2 assistant will appear here.*")
    return " ".join(parts)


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
        messages.append({"role": "assistant", "content": _mock_reply(prompt.text, names)})
        st.rerun()


def page_layout():
    """Page content on the left, assistant on the right. Returns the left column."""
    main, side = st.columns([5, 3], gap="large")
    with side:
        chat_panel()
    return main
