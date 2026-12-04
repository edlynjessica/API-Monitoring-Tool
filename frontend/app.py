"""API Monitor – Streamlit dashboard.

Theming approach
----------------
Every colour in the UI comes from a CSS variable. Python picks the light or
dark palette once per run and injects it as `:root { --ink: ...; }`, so there
is exactly one stylesheet and no duplicated dark-mode override blocks.
Anything Streamlit renders natively (inputs, dropdown menus, tabs, expanders,
toasts, tables) is re-styled from the same variables, and the data table /
alerts are custom HTML so they can never clash with Streamlit's own theme.
"""

from html import escape

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

API_BASE_URL = "https://api-monitoring-tool-hkcv.onrender.com"

st.set_page_config(
    page_title="API Monitor",
    page_icon="◫",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =============================================================================
# THEME
# =============================================================================

PALETTES = {
    "light": {
        "canvas": "#f7f9fc",
        "surface": "#ffffff",
        "surface_2": "#f3f6fb",
        "ink": "#17243b",
        "text_2": "#40516a",
        "muted": "#5f6f86",
        "line": "#e7edf5",
        "line_strong": "#d3deec",
        "blue": "#2864dc",
        "blue_hover": "#1749b4",
        "on_blue": "#ffffff",
        "accent": "#2864dc",
        "blue_soft": "#edf4ff",
        "blue_line": "#cbdcff",
        "good": "#16845b",
        "good_bg": "#eaf7f1",
        "good_line": "#bfe6d3",
        "bad": "#c64242",
        "bad_bg": "#fff0f0",
        "bad_line": "#f3c8c8",
        "warn": "#8a5a00",
        "warn_bg": "#fff6e0",
        "warn_line": "#f3dfaa",
        "info": "#365985",
        "info_bg": "#edf4ff",
        "info_line": "#dce9ff",
        "shadow": "rgba(26, 48, 82, 0.05)",
        "chart_line": "#2864dc",
        "chart_fail": "#cf4545",
    },
    "dark": {
        "canvas": "#0e1522",
        "surface": "#172133",
        "surface_2": "#1d293e",
        "ink": "#f1f5fb",
        "text_2": "#cfdaea",
        "muted": "#9db0c8",
        "line": "#2a3950",
        "line_strong": "#3b4d68",
        "blue": "#2f6fe8",
        "blue_hover": "#4a85f5",
        "on_blue": "#ffffff",
        "accent": "#8db8ff",
        "blue_soft": "#1c3253",
        "blue_line": "#35568a",
        "good": "#4cd69b",
        "good_bg": "#123629",
        "good_line": "#1f5a45",
        "bad": "#ff8585",
        "bad_bg": "#3d1f27",
        "bad_line": "#6b2f3b",
        "warn": "#f5c76b",
        "warn_bg": "#3a2f14",
        "warn_line": "#5e4a1c",
        "info": "#bcd6fb",
        "info_bg": "#1b3150",
        "info_line": "#2d4d7a",
        "shadow": "rgba(0, 0, 0, 0.35)",
        "chart_line": "#6ea4ff",
        "chart_fail": "#ff8585",
    },
}

FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;"
    "600;700&family=Space+Mono:wght@400;700&display=swap');"
)

# Streamlit renamed the `kind` attribute to data-testid in newer releases;
# these selectors cover both.
PRIMARY_BTN = (
    ':is(button[kind="primary"], button[data-testid="stBaseButton-primary"], '
    'button[data-testid="stBaseButton-primaryFormSubmit"])'
)
SECONDARY_BTN = (
    ':is(button[kind="secondary"], button[data-testid="stBaseButton-secondary"], '
    'button[data-testid="stBaseButton-secondaryFormSubmit"])'
)

BASE_CSS = """
/* ---------- Base ---------- */
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: var(--canvas);
    color: var(--ink);
}
[data-testid="stHeader"] {
    background: var(--canvas);
    backdrop-filter: none;
    height: 3.25rem;
}
[data-testid="stHeader"] button,
[data-testid="stHeader"] a,
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"] { color: var(--text-2); }
[data-testid="stHeader"] svg,
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stExpandSidebarButton"] svg { fill: currentColor; color: var(--text-2); }
.block-container { padding-top: 3.8rem; padding-bottom: 3rem; max-width: 1450px; }
.stApp hr { border: none; border-top: 1px solid var(--line); background: transparent; }

/* ---------- Typography ---------- */
.stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: var(--ink); letter-spacing: -0.035em; }
.stApp h1 { font-weight: 700; font-size: 2rem; }
.stApp h2 { font-weight: 650; font-size: 1.35rem; }
.stApp h3 { font-weight: 650; font-size: 1.05rem; }
.stApp p, .stApp li, .stApp label { color: var(--ink); }
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stCaptionContainer"] p { color: var(--muted); }
.stApp button p, .stApp button span { color: inherit; }

/* ---------- Sidebar (fits without scrolling) ---------- */
[data-testid="stSidebar"] {
    background: var(--surface);
    border-right: 1px solid var(--line);
}
[data-testid="stSidebarHeader"] { padding: 0.5rem 1rem 0 1rem; min-height: 0; height: auto; margin: 0; }
[data-testid="stSidebarUserContent"] { padding: 0 1rem 1rem 1rem; }
[data-testid="stSidebarContent"] { scrollbar-width: none; }
[data-testid="stSidebarContent"]::-webkit-scrollbar { display: none; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.8rem; }
[data-testid="stSidebar"] [data-testid="stElementContainer"] { overflow: visible; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { line-height: 1.5; overflow: visible; }
[data-testid="stSidebar"] hr { margin: 0.9rem 0; }
[data-testid="stSidebar"] .section-label { margin: 0.6rem 0 0.4rem 0; line-height: 1.6; }
[data-testid="stSidebar"] .brand { margin: 0.4rem 0 1.4rem 0; }
[data-testid="stSidebar"] [data-testid="stToggle"] { margin: 0.2rem 0 0.4rem 0; }
[data-testid="stSidebar"] .status-pill { margin-top: 0.4rem; }
[data-testid="stSidebar"] div.stButton > button {
    justify-content: flex-start;
    text-align: left;
    padding: 0.5rem 0.9rem;
    min-height: 38px;
    font-size: 14px;
}
[data-testid="stSidebar"] div.stButton > button > div { justify-content: flex-start; }
[data-testid="stSidebar"] div.stButton > button p { text-align: left; }
[data-testid="stSidebar"] div.stButton > button__SECONDARY__ {
    background: var(--surface-2);
    border-color: var(--line);
    color: var(--text-2);
}
[data-testid="stSidebar"] div.stButton > button__SECONDARY__:hover {
    background: var(--blue-soft);
    border-color: var(--blue-line);
    color: var(--accent);
}
[data-testid="stSidebar"] div.stButton > button__PRIMARY__ {
    box-shadow: 0 4px 10px var(--shadow);
}

/* ---------- Buttons ---------- */
.stApp div.stButton > button,
.stApp div.stFormSubmitButton > button {
    background: var(--surface);
    color: var(--ink);
    border: 1px solid var(--line-strong);
    border-radius: 9px;
    font-weight: 600;
    min-height: 39px;
    transition: all .15s ease;
}
.stApp div.stButton > button:hover,
.stApp div.stFormSubmitButton > button:hover {
    border-color: var(--blue);
    color: var(--accent);
}
.stApp div.stButton > button__PRIMARY__,
.stApp div.stFormSubmitButton > button__PRIMARY__ {
    background: var(--blue);
    border-color: var(--blue);
    color: var(--on-blue);
}
.stApp div.stButton > button__PRIMARY__:hover,
.stApp div.stFormSubmitButton > button__PRIMARY__:hover {
    background: var(--blue-hover);
    border-color: var(--blue-hover);
    color: var(--on-blue);
}
.stApp div.stButton > button:focus-visible,
.stApp div.stFormSubmitButton > button:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}

/* ---------- Inputs ---------- */
.stApp div[data-baseweb="input"],
.stApp div[data-baseweb="base-input"],
.stApp div[data-baseweb="select"] > div {
    background: var(--surface);
    border-color: var(--line-strong);
    border-radius: 9px;
}
.stApp div[data-baseweb="input"]:focus-within,
.stApp div[data-baseweb="select"] > div:focus-within { border-color: var(--blue); }
.stApp input, .stApp textarea { background: var(--surface); color: var(--ink); caret-color: var(--ink); }
.stApp input::placeholder, .stApp textarea::placeholder { color: var(--muted); opacity: .85; }
.stApp input:-webkit-autofill {
    -webkit-box-shadow: 0 0 0 1000px var(--surface) inset;
    -webkit-text-fill-color: var(--ink);
}
.stApp div[data-baseweb="input"] button { background: transparent; color: var(--muted); }
.stApp div[data-baseweb="input"] svg,
.stApp div[data-baseweb="select"] svg { fill: var(--muted); color: var(--muted); }
.stApp div[data-baseweb="select"] * { color: var(--ink); }
.stApp [data-testid="stWidgetLabel"] p { color: var(--text-2); font-weight: 600; }
.stApp [data-testid="stToggle"] label p { color: var(--text-2); }

/* Dropdown menus render in a portal outside .stApp, so no .stApp prefix here. */
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
div[data-baseweb="menu"] {
    background: var(--surface);
    color: var(--ink);
    border-color: var(--line-strong);
}
div[data-baseweb="popover"] li,
div[data-baseweb="popover"] [role="option"] { background: var(--surface); color: var(--ink); }
div[data-baseweb="popover"] li:hover,
div[data-baseweb="popover"] [role="option"]:hover,
div[data-baseweb="popover"] [aria-selected="true"] { background: var(--blue-soft); color: var(--accent); }

/* ---------- Forms, expanders, tabs, toasts ---------- */
.stApp [data-testid="stForm"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 1.2rem;
}
.stApp [data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 13px;
}
.stApp [data-testid="stExpander"] details { background: transparent; border: none; }
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stExpander"] summary p { color: var(--ink); font-weight: 600; }
.stApp [data-testid="stExpander"] summary svg { color: var(--muted); fill: var(--muted); }
.stApp [data-testid="stExpander"] summary:hover,
.stApp [data-testid="stExpander"] summary:hover p { color: var(--accent); }

.stApp button[data-baseweb="tab"] p { color: var(--muted); font-weight: 600; }
.stApp button[data-baseweb="tab"]:hover p { color: var(--ink); }
.stApp button[data-baseweb="tab"][aria-selected="true"] p { color: var(--accent); }
.stApp [data-baseweb="tab-highlight"] { background: var(--blue); }
.stApp [data-baseweb="tab-border"] { background: var(--line); }

[data-testid="stToast"],
[data-testid="stToastContainer"] > div {
    background: var(--surface);
    border: 1px solid var(--line-strong);
    color: var(--ink);
}
[data-testid="stToast"] * { color: var(--ink); }

/* ---------- Custom components ---------- */
.brand { display: flex; align-items: center; gap: 11px; margin: 0 0 1.8rem 0; }
.brand-mark {
    width: 38px; height: 38px; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    background: var(--blue); color: var(--on-blue);
    font-size: 19px; font-weight: 700;
    box-shadow: 0 5px 14px var(--shadow);
}
.brand-name { font-size: 17px; font-weight: 700; color: var(--ink); }
.brand-sub { font-size: 12px; font-weight: 500; color: var(--muted); margin-top: 1px; }

.eyebrow {
    color: var(--accent); font-family: 'Space Mono', monospace;
    font-size: 11px; letter-spacing: .09em; text-transform: uppercase;
    font-weight: 700; margin-bottom: 8px;
}
.page-subtitle { color: var(--muted); font-size: 14px; margin-top: -8px; }
.section-label {
    font-family: 'Space Mono', monospace; color: var(--muted);
    text-transform: uppercase; letter-spacing: .09em;
    font-size: 11px; font-weight: 700; margin-bottom: 7px;
}

.metric-card {
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 14px; padding: 18px 19px; min-height: 120px;
    box-shadow: 0 2px 8px var(--shadow);
}
.metric-label { color: var(--muted); font-size: 12px; font-weight: 600; }
.metric-value {
    color: var(--ink); font-size: 27px; font-weight: 700;
    letter-spacing: -.04em; margin-top: 9px;
}
.metric-note { color: var(--muted); font-size: 11px; margin-top: 2px; }
.metric-icon {
    float: right; width: 30px; height: 30px; border-radius: 9px;
    background: var(--blue-soft); color: var(--accent);
    display: flex; align-items: center; justify-content: center;
    font-size: 14px; font-weight: 700;
}

.endpoint-card {
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 13px; padding: 15px 17px; margin: 7px 0 11px 0;
}
.endpoint-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; }
.endpoint-name { font-weight: 700; color: var(--ink); font-size: 14px; }
.endpoint-url { color: var(--muted); font-size: 12px; margin-top: 4px; overflow-wrap: anywhere; }
.endpoint-meta { color: var(--muted); font-size: 11px; margin-top: 7px; }

.stApp .status-pill {
    display: inline-flex; align-items: center; border-radius: 20px;
    padding: 5px 10px; font-size: 11px; font-weight: 700;
    background: var(--surface-2); color: var(--muted);
    border: 1px solid var(--line);
}
.stApp .status-pill.status-good { background: var(--good-bg); color: var(--good); border-color: var(--good-line); }
.stApp .status-pill.status-bad { background: var(--bad-bg); color: var(--bad); border-color: var(--bad-line); }
.status-dot {
    display: inline-block; width: 7px; height: 7px; border-radius: 50%;
    background: var(--muted); margin-right: 6px;
}

.notice {
    border-radius: 12px; padding: 13px 16px; font-size: 13px;
    line-height: 1.5; border: 1px solid; margin: 6px 0 10px 0;
}
.notice-info { background: var(--info-bg); border-color: var(--info-line); color: var(--info); }
.notice-success { background: var(--good-bg); border-color: var(--good-line); color: var(--good); }
.notice-warning { background: var(--warn-bg); border-color: var(--warn-line); color: var(--warn); }
.notice-error { background: var(--bad-bg); border-color: var(--bad-line); color: var(--bad); }

.auth-head { text-align: center; margin-bottom: 22px; }
.auth-head .brand-mark { margin: 0 auto 14px auto; }
.auth-title { font-size: 29px; font-weight: 700; letter-spacing: -.045em; color: var(--ink); }
.auth-sub { color: var(--muted); font-size: 14px; margin-top: 8px; }
.auth-foot { text-align: center; color: var(--muted); font-size: 11px; margin-top: 22px; }

.stApp .table-wrap {
    background: var(--surface); border: 1px solid var(--line);
    border-radius: 12px; overflow: auto; max-height: 420px;
}
.stApp .data-table { width: 100%; border-collapse: collapse; font-size: 13px; margin: 0; }
.stApp .data-table th {
    position: sticky; top: 0; z-index: 1;
    background: var(--surface-2); color: var(--muted);
    font-family: 'Space Mono', monospace; font-size: 10px; font-weight: 700;
    text-transform: uppercase; letter-spacing: .07em; text-align: left;
    padding: 11px 14px; border: none; border-bottom: 1px solid var(--line);
    white-space: nowrap;
}
.stApp .data-table td {
    background: transparent; color: var(--ink);
    padding: 10px 14px; border: none; border-bottom: 1px solid var(--line);
    white-space: nowrap;
}
.stApp .data-table tbody tr:last-child td { border-bottom: none; }
.stApp .data-table tbody tr:hover td { background: var(--surface-2); }
.stApp .data-table td.num { font-family: 'Space Mono', monospace; font-variant-numeric: tabular-nums; }
"""


def build_css(palette: dict) -> str:
    """Turn a palette into one stylesheet (variables + component rules)."""
    variables = "\n".join(f"--{key.replace('_', '-')}: {value};" for key, value in palette.items())
    scheme = "dark" if palette is PALETTES["dark"] else "light"
    rules = BASE_CSS.replace("__PRIMARY__", PRIMARY_BTN).replace("__SECONDARY__", SECONDARY_BTN)
    css = f"{FONT_IMPORT}\n:root {{\n{variables}\ncolor-scheme: {scheme};\n}}\n{rules}"
    # Blank lines would end the HTML block in Markdown, so drop them.
    return "\n".join(line for line in css.splitlines() if line.strip())


def inject_theme() -> dict:
    """Inject the active palette and return it (used for Plotly styling)."""
    palette = PALETTES["dark" if st.session_state["dark_mode"] else "light"]
    st.markdown(f"<style>{build_css(palette)}</style>", unsafe_allow_html=True)
    return palette


# =============================================================================
# SESSION STATE
# =============================================================================

st.session_state.setdefault("access_token", None)
st.session_state.setdefault("active_page", "Overview")
st.session_state.setdefault("dark_mode", False)
st.session_state.setdefault("session_expired", False)

PALETTE = inject_theme()


# =============================================================================
# UI HELPERS
# =============================================================================

def html(markup: str) -> None:
    """Render raw HTML. Lines are flattened so Markdown never sees code blocks."""
    flat = "".join(line.strip() for line in markup.splitlines())
    st.markdown(flat, unsafe_allow_html=True)


def notice(kind: str, message: str) -> None:
    """Theme-aware replacement for st.info / st.success / st.warning / st.error."""
    html(f'<div class="notice notice-{kind}">{escape(str(message))}</div>')


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    html(f'<div class="eyebrow">{escape(eyebrow)}</div>')
    st.title(title)
    html(f'<div class="page-subtitle">{escape(subtitle)}</div>')
    st.write("")


def metric_card(label, value, note, icon) -> None:
    html(
        f"""
        <div class="metric-card">
            <div class="metric-icon">{escape(str(icon))}</div>
            <div class="metric-label">{escape(str(label))}</div>
            <div class="metric-value">{escape(str(value))}</div>
            <div class="metric-note">{escape(str(note))}</div>
        </div>
        """
    )


def status_pill(latest_check) -> str:
    if latest_check is None:
        return '<span class="status-pill"><span class="status-dot"></span>Not checked</span>'
    if latest_check.get("success"):
        return '<span class="status-pill status-good">● Operational</span>'
    return '<span class="status-pill status-bad">● Issue detected</span>'


def endpoint_card(endpoint, latest_check=None, show_id=False) -> None:
    extra = f"Endpoint ID: {endpoint['id']}" if show_id else ""
    html(
        f"""
        <div class="endpoint-card">
            <div class="endpoint-head">
                <div class="endpoint-name">{escape(str(endpoint['name']))}</div>
                {status_pill(latest_check)}
            </div>
            <div class="endpoint-url">{escape(str(endpoint['url']))}</div>
            <div class="endpoint-meta">{escape(extra)}</div>
        </div>
        """
    )


def checks_table(df: pd.DataFrame, max_rows: int = 200) -> None:
    """Custom HTML table so it always matches the active theme."""
    rows = []
    for rec in df.head(max_rows).to_dict("records"):
        status = rec.get("status_code")
        status = "—" if pd.isna(status) else int(status)
        rt = rec.get("response_time_ms")
        rt = "—" if pd.isna(rt) else f"{rt:.2f}"
        ts = rec.get("checked_at")
        ts = "—" if pd.isna(ts) else ts.strftime("%d %b %Y, %H:%M:%S")
        if rec.get("success"):
            result = '<span class="status-pill status-good">● Success</span>'
        else:
            result = '<span class="status-pill status-bad">● Failed</span>'
        rows.append(
            f'<tr><td class="num">{escape(str(rec.get("id", "—")))}</td>'
            f'<td class="num">{escape(str(status))}</td>'
            f'<td class="num">{escape(rt)}</td>'
            f"<td>{result}</td>"
            f"<td>{escape(ts)}</td></tr>"
        )
    head = "".join(
        f"<th>{label}</th>"
        for label in ["Check ID", "HTTP status", "Response time (ms)", "Result", "Checked at"]
    )
    html(
        '<div class="table-wrap"><table class="data-table">'
        f"<thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )
    if len(df) > max_rows:
        st.caption(f"Showing the latest {max_rows} of {len(df)} checks.")


def style_figure(fig, height: int) -> None:
    """Apply the active palette to a Plotly figure."""
    p = PALETTE
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color=p["text_2"], size=12),
        hoverlabel=dict(
            bgcolor=p["surface"],
            bordercolor=p["line_strong"],
            font=dict(color=p["ink"], family="DM Sans, sans-serif"),
        ),
        legend=dict(font=dict(color=p["text_2"])),
    )
    axis_common = dict(
        showline=True,
        linecolor=p["line_strong"],
        showticklabels=True,
        ticks="outside",
        tickcolor=p["line_strong"],
        tickfont=dict(color=p["text_2"], size=12),
        title_font=dict(color=p["text_2"], size=12),
        title_standoff=12,
        automargin=True,
    )
    fig.update_xaxes(showgrid=False, **axis_common)
    fig.update_yaxes(gridcolor=p["line"], zeroline=False, **axis_common)


# =============================================================================
# API HELPER
# =============================================================================

def error_detail(response) -> str:
    try:
        data = response.json()
    except ValueError:
        return response.text or "Request failed"
    detail = data.get("detail", "Request failed") if isinstance(data, dict) else data
    if isinstance(detail, list):  # FastAPI validation errors
        return "; ".join(str(d.get("msg", d)) if isinstance(d, dict) else str(d) for d in detail)
    return str(detail)


def api_request(method, path, **kwargs):
    headers = kwargs.pop("headers", {})
    token = st.session_state.get("access_token")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{API_BASE_URL}{path}",
            headers=headers,
            timeout=15,
            **kwargs,
        )

        if response.status_code == 401 and token:
            st.session_state["access_token"] = None
            st.session_state["session_expired"] = True
            st.rerun()

        response.raise_for_status()

        if response.status_code == 204:
            return True
        return response.json()

    except requests.HTTPError:
        notice("error", f"Request failed: {error_detail(response)}")
        return None

    except requests.RequestException as error:
        notice("error", f"Could not reach the API: {error}")
        return None


# =============================================================================
# BACKEND CONNECTION
# =============================================================================

if api_request("GET", "/") is None:
    notice("info", "Backend unavailable. Start your FastAPI server, then refresh this page.")
    st.stop()


# =============================================================================
# AUTHENTICATION
# =============================================================================

if not st.session_state["access_token"]:
    _, center, _ = st.columns([1, 1.25, 1])
    with center:
        st.write("")
        st.write("")
        html(
            """
            <div class="auth-head">
                <div class="brand-mark">↗</div>
                <div class="eyebrow">API OBSERVABILITY</div>
                <div class="auth-title">Welcome to API Monitor</div>
                <div class="auth-sub">Keep an eye on your services. Know when something changes.</div>
            </div>
            """
        )

        if st.session_state.pop("session_expired", False):
            notice("warning", "Your session has expired. Please sign in again.")

        login_tab, register_tab = st.tabs(["Sign in", "Create account"])

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                login_clicked = st.form_submit_button("Sign in", type="primary", use_container_width=True)

                if login_clicked:
                    if not email.strip() or not password:
                        notice("warning", "Enter your email and password.")
                    else:
                        result = api_request(
                            "POST",
                            "/auth/login",
                            json={"email": email.strip(), "password": password},
                        )
                        if result and "access_token" in result:
                            st.session_state["access_token"] = result["access_token"]
                            st.rerun()

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Your name", placeholder="Your name")
                reg_email = st.text_input("Email address", placeholder="you@example.com", key="register_email")
                reg_password = st.text_input("Password", type="password", key="register_password")
                register_clicked = st.form_submit_button("Create account", type="primary", use_container_width=True)

                if register_clicked:
                    if not name.strip() or not reg_email.strip() or not reg_password:
                        notice("warning", "Please complete all fields.")
                    else:
                        result = api_request(
                            "POST",
                            "/auth/register",
                            json={
                                "name": name.strip(),
                                "email": reg_email.strip(),
                                "password": reg_password,
                            },
                        )
                        if result is not None:
                            notice("success", "Account created. You can now sign in.")

        html(
            '<div class="auth-foot">FastAPI&nbsp;&nbsp;·&nbsp;&nbsp;PostgreSQL'
            "&nbsp;&nbsp;·&nbsp;&nbsp;JWT authentication</div>"
        )
    st.stop()


# =============================================================================
# SIDEBAR
# =============================================================================

NAVIGATION = ["Overview", "Endpoints", "Monitoring History"]

with st.sidebar:
    html(
        """
        <div class="brand">
            <div class="brand-mark">↗</div>
            <div>
                <div class="brand-name">API Monitor</div>
                <div class="brand-sub">Service observability</div>
            </div>
        </div>
        """
    )

    html('<div class="section-label">WORKSPACE</div>')
    for item in NAVIGATION:
        is_active = st.session_state["active_page"] == item
        if st.button(
            item,
            key=f"nav_{item.lower().replace(' ', '_')}",
            type="primary" if is_active else "secondary",
            use_container_width=True,
        ):
            if not is_active:
                st.session_state["active_page"] = item
                st.rerun()

    page = st.session_state["active_page"]

    st.markdown("---")
    html('<div class="section-label">APPEARANCE</div>')
    st.toggle("Dark mode", key="dark_mode")

    st.markdown("---")
    if st.button("Sign out", use_container_width=True, key="sign_out"):
        st.session_state["access_token"] = None
        st.rerun()

    html(
        '<span class="status-pill status-good">● API connected</span>'
        '<span style="color:var(--muted);font-size:11px;margin-left:8px;">FastAPI · PostgreSQL</span>'
    )


# =============================================================================
# LOAD USER DATA
# =============================================================================

endpoints = api_request("GET", "/endpoints/")
if endpoints is None:
    st.stop()

# Latest status is shown on both Overview and Endpoints.
checks_by_endpoint = {}
if page in ("Overview", "Endpoints"):
    for endpoint in endpoints:
        checks = api_request("GET", f"/endpoints/{endpoint['id']}/checks")
        checks_by_endpoint[endpoint["id"]] = checks if isinstance(checks, list) else []


def latest_check_for(endpoint_id):
    endpoint_checks = checks_by_endpoint.get(endpoint_id, [])
    return max(endpoint_checks, key=lambda c: c.get("id", 0)) if endpoint_checks else None


def run_check(endpoint_id) -> None:
    result = api_request("POST", f"/endpoints/{endpoint_id}/checks")
    if result is not None:
        st.toast(f"Check completed · HTTP {result.get('status_code', '—')}")
        st.rerun()


# =============================================================================
# PAGE: OVERVIEW
# =============================================================================

if page == "Overview":
    page_header(
        "WORKSPACE / OVERVIEW",
        "Good to see you.",
        "A clear view of your monitored services and their recent performance.",
    )

    all_checks = [c for checks in checks_by_endpoint.values() for c in checks]
    total_endpoints = len(endpoints)
    total_checks = len(all_checks)
    successful_checks = sum(1 for c in all_checks if c.get("success"))
    failures = total_checks - successful_checks
    success_rate = successful_checks / total_checks * 100 if total_checks else 0

    response_times = [
        float(c["response_time_ms"]) for c in all_checks if c.get("response_time_ms") is not None
    ]
    avg_response = sum(response_times) / len(response_times) if response_times else 0

    metrics = [
        ("Monitored endpoints", total_endpoints, "Your registered services", "⌘"),
        ("Total checks", total_checks, "Checks recorded so far", "↻"),
        ("Success rate", f"{success_rate:.1f}%", f"{successful_checks} successful checks", "✓"),
        ("Avg. response time", f"{avg_response:.0f} ms", "Across recorded checks", "◷"),
    ]
    for col, item in zip(st.columns(4), metrics):
        with col:
            metric_card(*item)

    st.write("")
    left_col, right_col = st.columns([1.65, 1])

    with left_col:
        st.markdown("### Monitored services")
        st.caption("Your endpoints and their latest recorded status.")
        if not endpoints:
            notice("info", "No endpoints yet. Add your first service to start monitoring.")
        for endpoint in endpoints:
            endpoint_card(endpoint, latest_check_for(endpoint["id"]))
            if st.button("Run check", key=f"overview_check_{endpoint['id']}"):
                run_check(endpoint["id"])

    with right_col:
        st.markdown("### Check summary")
        st.caption("Based on all recorded checks.")
        if total_checks:
            summary_df = pd.DataFrame(
                {"Result": ["Successful", "Failed"], "Checks": [successful_checks, failures]}
            )
            fig = px.pie(
                summary_df,
                names="Result",
                values="Checks",
                hole=0.72,
                color="Result",
                color_discrete_map={
                    "Successful": PALETTE["chart_line"],
                    "Failed": PALETTE["chart_fail"],
                },
            )
            fig.update_traces(
                textinfo="none",
                hovertemplate="%{label}: %{value}<extra></extra>",
                marker=dict(line=dict(color=PALETTE["surface"], width=2)),
            )
            style_figure(fig, height=245)
            fig.update_layout(
                showlegend=True,
                legend=dict(orientation="h", y=-0.08, x=0, font=dict(color=PALETTE["text_2"])),
                margin=dict(l=5, r=5, t=10, b=10),
            )
            st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False})
        else:
            notice("info", "Your check summary will appear here once you run your first endpoint check.")

        st.markdown("### Quick insight")
        if not total_checks:
            notice("info", "No checks have been recorded yet.")
        elif failures:
            notice(
                "warning",
                f"{failures} of {total_checks} recorded checks have failed. "
                "Review the monitoring history for details.",
            )
        else:
            notice("success", "All recorded checks are successful.")


# =============================================================================
# PAGE: ENDPOINTS
# =============================================================================

elif page == "Endpoints":
    page_header(
        "WORKSPACE / ENDPOINTS",
        "Your endpoints",
        "Register services, run checks and keep your monitoring list organised.",
    )

    with st.expander("＋  Add a new endpoint", expanded=not bool(endpoints)):
        with st.form("add_endpoint"):
            name = st.text_input("Endpoint name", placeholder="Production API")
            url = st.text_input("Endpoint URL", placeholder="https://api.example.com/health")
            submitted = st.form_submit_button("Add endpoint", type="primary")

            if submitted:
                if not name.strip() or not url.strip():
                    notice("warning", "Enter both an endpoint name and URL.")
                else:
                    result = api_request(
                        "POST",
                        "/endpoints/",
                        json={"name": name.strip(), "url": url.strip()},
                    )
                    if result is not None:
                        st.toast("Endpoint added.")
                        st.rerun()

    st.write("")
    st.markdown("### Registered services")
    st.caption(f"{len(endpoints)} endpoint(s) in your workspace.")

    if not endpoints:
        notice("info", "Nothing here yet. Add an endpoint above to begin monitoring.")

    for endpoint in endpoints:
        endpoint_card(endpoint, latest_check_for(endpoint["id"]), show_id=True)
        check_col, delete_col, _ = st.columns([1, 1, 6])
        with check_col:
            if st.button("Check now", key=f"endpoint_check_{endpoint['id']}", use_container_width=True):
                run_check(endpoint["id"])
        with delete_col:
            if st.button("Delete", key=f"delete_{endpoint['id']}", use_container_width=True):
                if api_request("DELETE", f"/endpoints/{endpoint['id']}") is True:
                    st.toast("Endpoint deleted.")
                    st.rerun()


# =============================================================================
# PAGE: MONITORING HISTORY
# =============================================================================

elif page == "Monitoring History":
    page_header(
        "ANALYTICS / HISTORY",
        "Monitoring history",
        "Explore response times and inspect individual check records.",
    )

    if not endpoints:
        notice("info", "Add an endpoint before viewing its monitoring history.")
    else:
        endpoint_options = {
            f"{endpoint['name']}  ·  ID {endpoint['id']}": endpoint["id"] for endpoint in endpoints
        }
        selected_name = st.selectbox("Choose endpoint", list(endpoint_options.keys()))
        selected_id = endpoint_options[selected_name]

        checks = api_request("GET", f"/endpoints/{selected_id}/checks")

        if checks:
            df = pd.DataFrame(checks)
            df["response_time_ms"] = pd.to_numeric(df["response_time_ms"], errors="coerce")
            df["checked_at"] = pd.to_datetime(df["checked_at"], errors="coerce")

            valid_times = df.dropna(subset=["response_time_ms", "checked_at"]).sort_values("checked_at")
            successful = int(df["success"].fillna(False).astype(bool).sum())
            failed = len(df) - successful
            avg = valid_times["response_time_ms"].mean() if not valid_times.empty else 0

            m1, m2, m3 = st.columns(3)
            with m1:
                metric_card("Recorded checks", len(df), "For selected endpoint", "↻")
            with m2:
                metric_card("Avg. response", f"{avg:.0f} ms", "Available response-time values", "◷")
            with m3:
                metric_card("Successful checks", f"{successful}/{len(df)}", f"{failed} failed", "✓")

            st.write("")
            st.markdown("### Response time")
            if not valid_times.empty:
                fig = px.line(
                    valid_times,
                    x="checked_at",
                    y="response_time_ms",
                    markers=True,
                    labels={"checked_at": "Checked at", "response_time_ms": "Response time (ms)"},
                )
                fig.update_traces(
                    line=dict(color=PALETTE["chart_line"], width=2.5),
                    marker=dict(size=7, color=PALETTE["chart_line"]),
                )
                style_figure(fig, height=330)
                fig.update_layout(margin=dict(l=70, r=20, t=20, b=60))
                fig.update_xaxes(tickformat="%d %b<br>%H:%M", nticks=8)
                st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False})
            else:
                notice("info", "No response-time data is available for this endpoint.")

            st.markdown("### Check records")
            checks_table(df.sort_values("checked_at", ascending=False))
        else:
            notice(
                "info",
                "No monitoring history for this endpoint yet. Run a check to start collecting data.",
            )