import os

import requests
import streamlit as st

# Where the backend lives (set by Docker Compose later)
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="BERN-EASY", page_icon="🛰️", layout="wide")

st.title("🛰️ BERN-EASY")
st.caption("AI assistant for BERNESE – prototype")

st.subheader("System status")
try:
    r = requests.get(f"{BACKEND_URL}/health", timeout=3)
    r.raise_for_status()
    st.success(f"Backend is running ({BACKEND_URL})")
except requests.RequestException:
    st.error(f"Backend not reachable at {BACKEND_URL}")