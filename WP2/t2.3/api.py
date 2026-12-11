"""Shared helpers: every page talks to the backend only through these."""
import os

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
DEFAULT_TASK_ID = "task_0001"  # mock task until task creation exists


def current_task_id() -> str:
    """The task the user is working on (kept between pages)."""
    return st.session_state.setdefault("task_id", DEFAULT_TASK_ID)


def backend_ok() -> bool:
    try:
        return requests.get(f"{BACKEND_URL}/health", timeout=3).ok
    except requests.RequestException:
        return False


def fetch(path: str) -> dict:
    """GET a backend path; on any error show a message and stop the page."""
    try:
        r = requests.get(f"{BACKEND_URL}{path}", timeout=5)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        st.error(f"Backend error on {path}: {e}")
        st.stop()


def post(path: str, **kwargs) -> dict | None:
    """POST to a backend path. Returns the JSON answer, or None on any error."""
    try:
        r = requests.post(f"{BACKEND_URL}{path}", timeout=30, **kwargs)
        r.raise_for_status()
        return r.json()
    except requests.RequestException:
        return None