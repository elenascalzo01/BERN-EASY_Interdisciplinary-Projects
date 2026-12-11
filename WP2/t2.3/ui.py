"""Shared look & feel: one stylesheet and small HTML building blocks.

Every page uses these helpers so the whole app looks consistent.
Values coming from the backend are always escaped before going into HTML.
"""
from html import escape

import streamlit as st

STEPS = ["DRAFT", "CONFIRMED", "PREPARED", "VALIDATED", "GENERATED", "RUNNING", "DONE"]

CSS = """
<style>
.block-container {padding-top: 5rem; padding-bottom: 2rem; max-width: 1440px;}

/* page header */
.be-header {display:flex; align-items:flex-end; justify-content:space-between; gap:16px; margin-bottom:20px;}
.be-eyebrow {font-size:12px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#64748B;}
.be-title {font-size:26px; font-weight:700; color:#0F172A; line-height:1.2; margin-top:4px;}

/* cards */
.be-card {background:#FFFFFF; border:1px solid #E2E8F0; border-radius:10px; padding:20px 24px; margin-bottom:16px;}
.be-label {font-size:12px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:#64748B; margin-bottom:16px;}

/* status pills */
.be-pill {display:inline-flex; align-items:center; gap:6px; padding:3px 10px; border-radius:999px;
          font-size:12px; font-weight:600; white-space:nowrap; line-height:1.6;}
.be-pill::before {content:""; width:6px; height:6px; border-radius:50%; background:currentColor;}
.be-ok   {background:#DCFCE7; color:#166534;}
.be-bad  {background:#FEE2E2; color:#991B1B;}
.be-warn {background:#FEF3C7; color:#92400E;}
.be-info {background:#DBEAFE; color:#1E40AF;}
.be-ai   {background:#EDE9FE; color:#5B21B6;}
.be-muted{background:#F1F5F9; color:#475569;}

/* pipeline stepper */
.be-steps {display:flex; align-items:flex-start;}
.be-step {flex:1; display:flex; flex-direction:column; align-items:center; position:relative; text-align:center;}
.be-step::before {content:""; position:absolute; top:13px; left:-50%; width:100%; height:2px; background:#E2E8F0; z-index:0;}
.be-step:first-child::before {display:none;}
.be-step.done::before, .be-step.current::before, .be-step.failed::before {background:#0B47B5;}
.be-circle {width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center;
            font-size:14px; font-weight:700; line-height:1; background:#FFFFFF; border:2px solid #CBD5E1; color:#94A3B8; position:relative; z-index:1;}
.done .be-circle    {background:#0B47B5; border-color:#0B47B5; color:#FFFFFF;}
.current .be-circle {border-color:#0B47B5; color:#0B47B5;}
.failed .be-circle  {background:#DC2626; border-color:#DC2626; color:#FFFFFF;}
.be-step-name {margin-top:8px; font-size:clamp(8.5px, 0.8vw, 11px); font-weight:600; letter-spacing:.03em; color:#94A3B8;
                white-space:nowrap; max-width:100%; overflow:hidden; text-overflow:ellipsis; padding:0 2px;}
.done .be-step-name, .current .be-step-name {color:#0F172A;}
.failed .be-step-name {color:#B91C1C;}

/* key / value grid */
.be-kv {display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:16px; margin:0;}
.be-kv dt {font-size:12px; color:#64748B; margin-bottom:4px;}
.be-kv dd {margin:0; font-size:15px; font-weight:600; color:#0F172A; word-break:break-word;}

/* tables */
.be-table {width:100%; border-collapse:collapse; font-size:13.5px; border:none !important; margin:0;}
.be-table th, .be-table td {border-left:none !important; border-right:none !important; border-top:none !important;}
.be-table th {text-align:left; font-size:11px; font-weight:600; letter-spacing:.06em; text-transform:uppercase;
              color:#64748B; padding:8px 10px; border-bottom:1px solid #E2E8F0;}
.be-table td {padding:10px; border-bottom:1px solid #F1F5F9; color:#0F172A; vertical-align:top;}
.be-table tr:last-child td {border-bottom:none;}
.be-mono {font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size:12.5px;}
.be-sub {color:#64748B; font-size:12.5px;}

/* alert banner */
.be-alert {padding:14px 16px; border-radius:8px; border:1px solid #FECACA; border-left:4px solid #DC2626;
           background:#FEF2F2; color:#7F1D1D; font-size:14px; margin-bottom:12px;}
.be-alert strong {color:#7F1D1D;}

/* summary numbers */
.be-stats {display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:12px; margin-bottom:16px;}
.be-stat {border:1px solid #E2E8F0; border-radius:10px; padding:14px 16px; background:#FFFFFF;}
.be-stat-num {font-size:26px; font-weight:700; line-height:1.1;}
.be-stat-lbl {font-size:12.5px; color:#64748B; margin-top:4px;}

/* findings */
.be-finding {border:1px solid #E2E8F0; border-left:4px solid #94A3B8; border-radius:8px; padding:16px 20px;
             margin-bottom:12px; background:#FFFFFF;}
.be-finding.blocking {border-left-color:#DC2626;}
.be-finding.warning  {border-left-color:#D97706;}
.be-finding.info     {border-left-color:#2563EB;}
.be-finding-head {display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:10px;}
.be-finding-id {font-weight:700; color:#0F172A; font-size:13px; margin-right:4px;}
.be-finding-msg {font-size:15px; font-weight:600; color:#0F172A; margin-bottom:12px;}
.be-meta {display:grid; grid-template-columns:180px 1fr; gap:6px 12px; font-size:13.5px; margin:0;}
.be-meta dt {color:#64748B;}
.be-meta dd {margin:0; color:#0F172A;}

/* assistant panel (right column) */
div[data-testid="stColumn"]:has(.be-chat-head) {background:#F8FAFC; border:1px solid #E2E8F0;
                                                border-radius:12px; padding:18px 16px;}
.be-chat-head {display:flex; align-items:center; justify-content:space-between; padding-bottom:12px;
               border-bottom:1px solid #E2E8F0; margin-bottom:4px;}
.be-chat-title {font-weight:700; font-size:16px; color:#0F172A;}
.be-chat-sub {font-size:12.5px; color:#64748B;}
.be-online {display:inline-flex; align-items:center; gap:6px; font-size:12px; font-weight:600; color:#15803D;}
.be-online::before {content:""; width:8px; height:8px; border-radius:50%; background:#22C55E;}

/* responsive layout: nothing spills out of its column */
div[data-testid="stColumn"] {min-width:0;}
.be-card {overflow-x:auto;}
.be-table .be-mono {word-break:break-all;}
[data-testid="stChatMessage"] code {word-break:break-all;}

/* assistant panel: stays at the top right while the page scrolls; input box at its bottom */
div[data-testid="stColumn"]:has(.be-chat-head) {align-self:flex-start; position:sticky; top:4.5rem;}
.st-key-chat_history {height:calc(100vh - 290px) !important; min-height:260px;}

/* narrow windows: assistant panel moves below the page content */
@media (max-width: 900px) {
  div[data-testid="stHorizontalBlock"]:has(.be-chat-head) {flex-direction:column;}
  div[data-testid="stHorizontalBlock"]:has(.be-chat-head) > div[data-testid="stColumn"] {width:100% !important; flex:1 1 100% !important;}
  div[data-testid="stColumn"]:has(.be-chat-head) {position:static; align-self:stretch;}
  .st-key-chat_history {height:420px !important;}
}
</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)


def show(html: str) -> None:
    """Render a block of HTML (kept on one line so Markdown leaves it alone)."""
    st.markdown("".join(line.strip() for line in html.splitlines()), unsafe_allow_html=True)


def pill(text: str, kind: str = "muted") -> str:
    return f'<span class="be-pill be-{kind}">{escape(str(text))}</span>'


def page_header(eyebrow: str, title: str, right: str = "") -> None:
    show(f"""
    <div class="be-header">
      <div><div class="be-eyebrow">{escape(eyebrow)}</div><div class="be-title">{escape(title)}</div></div>
      <div>{right}</div>
    </div>""")


def card(label: str, body_html: str) -> None:
    show(f'<div class="be-card"><div class="be-label">{escape(label)}</div>{body_html}</div>')


def alert(html: str) -> None:
    show(f'<div class="be-alert">{html}</div>')


def status_pill(state: str, failed_step: str | None) -> str:
    if state == "FAILED":
        return pill(f"Failed at {failed_step}", "bad")
    if state == "DONE":
        return pill("Completed", "ok")
    return pill(state.title(), "info")


def stepper(state: str, failed_step: str | None) -> str:
    current = failed_step if state == "FAILED" else state
    idx = STEPS.index(current) if current in STEPS else 0
    parts = []
    for i, name in enumerate(STEPS):
        if i < idx or (state == "DONE"):
            cls, mark = "done", '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'  # check mark
        elif i == idx:
            cls, mark = ("failed", "&#10005;") if state == "FAILED" else ("current", str(i + 1))
        else:
            cls, mark = "", str(i + 1)
        parts.append(
            f'<div class="be-step {cls}"><div class="be-circle">{mark}</div>'
            f'<div class="be-step-name">{name}</div></div>'
        )
    return f'<div class="be-steps">{"".join(parts)}</div>'


def key_values(items: list[tuple[str, str]]) -> str:
    cells = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in items)
    return f'<dl class="be-kv">{cells}</dl>'


CHECK_KIND = {"passed": "ok", "failed": "bad", "warning": "warn", "not_run": "muted", "pending": "muted"}


def files_table(files: list[dict]) -> str:
    rows = []
    for f in files:
        status = f.get("check_status") or "pending"
        rows.append(
            "<tr>"
            f'<td><div class="be-mono">{escape(f["original_name"])}</div>'
            f'<div class="be-sub">{escape(f.get("notes") or "")}</div></td>'
            f'<td>{escape(f["file_type"].replace("_", " "))}</td>'
            f'<td>{escape(f.get("station") or "–")}</td>'
            f'<td>{escape(f.get("day") or "–")}</td>'
            f"<td>{pill(status.replace('_', ' ').capitalize(), CHECK_KIND.get(status, 'muted'))}</td>"
            "</tr>"
        )
    head = "<tr><th>File</th><th>Type</th><th>Station</th><th>Day</th><th>Check</th></tr>"
    return f'<table class="be-table"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table>'


def stats(items: list[tuple[str, int, str]]) -> None:
    cells = "".join(
        f'<div class="be-stat"><div class="be-stat-num" style="color:{color}">{num}</div>'
        f'<div class="be-stat-lbl">{escape(label)}</div></div>'
        for label, num, color in items
    )
    show(f'<div class="be-stats">{cells}</div>')


SEVERITY_KIND = {"blocking": "bad", "warning": "warn", "info": "info"}


def finding_card(f: dict, file_names: dict[str, str]) -> None:
    severity = f.get("severity", "info")
    if f.get("origin") == "rule_verified":
        origin = pill(f"Rule-verified · {f.get('rule_id') or '–'}", "info")
    else:
        origin = pill("AI suggestion", "ai")
    result = pill("Passed", "ok") if f.get("result") == "passed" else ""
    affected = f.get("affected") or "–"
    affected_txt = f"{file_names[affected]} ({affected})" if affected in file_names else affected
    meta = [("Affected", affected_txt), ("Recommended action", f.get("action") or "–")]
    if f.get("source"):
        meta.append(("Source", f["source"]))
    meta_html = "".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k, v in meta)
    show(f"""
    <div class="be-finding {escape(severity)}">
      <div class="be-finding-head">
        <span class="be-finding-id">{escape(f.get("finding_id", ""))}</span>
        {pill(severity.capitalize(), SEVERITY_KIND.get(severity, "muted"))}{origin}{result}
      </div>
      <div class="be-finding-msg">{escape(f.get("message", ""))}</div>
      <dl class="be-meta">{meta_html}</dl>
    </div>""")
