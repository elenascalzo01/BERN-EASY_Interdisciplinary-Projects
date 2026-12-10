"""BERN-EASY web UI (B1) – entry point.

Sets the page style, the logo and the top navigation, then runs the selected page.
Pages live in views/; the assistant panel (chat_panel.py) is shown on every page.
"""
import streamlit as st

import ui

st.set_page_config(page_title="BERN-EASY", page_icon=":material/satellite_alt:", layout="wide")
st.logo("assets/logo.svg", size="large")
ui.inject_css()

pages = [
    st.Page("views/overview.py", title="Task overview", icon=":material/dashboard:", default=True),
    st.Page("views/report.py", title="Validation report", icon=":material/fact_check:"),
]
st.navigation(pages, position="top").run()
