"""kjsit.agents — Dark Editorial AI Agents Portfolio Studio (Impeccable Polish + Real Chat UI)."""

from __future__ import annotations

import html
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

REPO_ROOT = Path(__file__).resolve().parent
AGENT4_ROOT = REPO_ROOT / "04-workflow-automation"
AGENT2_ROOT = REPO_ROOT / "02-review-summariser"
AGENT3_ROOT = REPO_ROOT / "03-research-brief-generator"
AGENT1_ROOT = REPO_ROOT / "01-campus-faq-agent"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _register_subpackage(alias: str, pkg_src_dir: Path) -> None:
    if alias in sys.modules:
        return
    spec = importlib.util.spec_from_file_location(
        alias,
        str(pkg_src_dir / "__init__.py"),
        submodule_search_locations=[str(pkg_src_dir)],
    )
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)


if str(AGENT4_ROOT) not in sys.path:
    sys.path.insert(0, str(AGENT4_ROOT))
from src.agent import WorkflowAutomationAgent  # noqa: E402
from src.tools import (  # noqa: E402
    ALL_RULES,
    export_audit_workbook_bytes,
    inspect_spreadsheet,
)

_register_subpackage("rev_src", AGENT2_ROOT / "src")
from rev_src.agent import (  # noqa: E402
    ReviewSummariserAgent,
    check_forbidden_promises,
    save_approved_responses,
)

_register_subpackage("brief_src", AGENT3_ROOT / "src")
from brief_src.agent import ResearchBriefAgent  # noqa: E402

_register_subpackage("faq_src", AGENT1_ROOT / "src")
from faq_src.agent import CampusFAQAgent  # noqa: E402

st.set_page_config(
    page_title="kjsit.agents",
    page_icon="⚙",
    layout="wide",
    initial_sidebar_state="collapsed",
)

BOT_AVATAR_SVG = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
    'stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>'
    '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>'
    "</svg>"
)

# Dark Editorial Theme (6minded.com) + Impeccable Craft-Floor Polish:
# - Browser surfaces themed (selection, caret, scrollbars, focus rings, tabular numerals)
# - Zero eyebrow kickers; clean spacing & typographic hierarchy
# - Authentic left/right website-bot chat interface for Campus FAQ
# - Separated Green Approved & Red Rejected reply cards in Review Summariser
st.markdown(
    """
    <style>
    :root {
        --bg-dark: #0B0D14;
        --bg-surface: #121520;
        --bg-elevated: #171B2A;
        --bg-input: #151926;
        --border-hairline: rgba(255, 255, 255, 0.085);
        --border-strong: rgba(255, 255, 255, 0.22);
        --text-primary: #F4F6FA;
        --text-secondary: #B8C2D4;
        --text-muted: #8D9AB0;
        --accent-cyan: #38BDF8;
        --accent-blue: #2563EB;
        --accent-violet: #A5B4FC;
        --accent-lime: #B4F74E;
        --approved-bg: #0E251B;
        --approved-border: #34D399;
        --approved-text: #D1FAE5;
        --rejected-bg: #291216;
        --rejected-border: #F87171;
        --rejected-text: #FEE2E2;
    }

    ::selection {
        background: rgba(56, 189, 248, 0.28);
        color: #FFFFFF;
    }
    * {
        caret-color: var(--accent-cyan);
    }
    *:focus-visible {
        outline: 2px solid var(--accent-cyan) !important;
        outline-offset: 2px !important;
    }
    ::-webkit-scrollbar {
        width: 7px;
        height: 7px;
    }
    ::-webkit-scrollbar-track {
        background: var(--bg-dark);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.14);
        border-radius: 999px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.26);
    }

    html, body, .stApp, [class*="css"] {
        font-family: 'Avenir Next', 'SF Pro Text', 'Helvetica Neue', -apple-system, BlinkMacSystemFont, sans-serif !important;
        font-weight: 300;
        background-color: var(--bg-dark) !important;
        color: var(--text-primary) !important;
    }

    /* Subtle architectural 6-column vertical hairline grid */
    .stApp {
        background-image: linear-gradient(
            to right,
            rgba(255, 255, 255, 0.028) 1px,
            transparent 1px
        );
        background-size: 16.666% 100%;
    }

    [data-testid="stSidebar"],
    [data-testid="collapsedControl"],
    #MainMenu,
    footer,
    header[data-testid="stHeader"] {
        display: none !important;
    }

    .block-container {
        max-width: 1220px !important;
        padding-top: 1.1rem !important;
        padding-bottom: 3.5rem !important;
        padding-left: 2.2rem !important;
        padding-right: 2.2rem !important;
    }

    /* Minimal Top Brand Bar */
    .brand-wordmark {
        font-size: 1.08rem;
        font-weight: 600;
        letter-spacing: -0.025em;
        color: var(--text-primary);
        margin: 0;
    }

    .mode-pill {
        display: inline-flex;
        align-items: center;
        gap: 0.42rem;
        font-size: 0.72rem;
        font-weight: 600;
        color: #0B0D14;
        background: var(--accent-lime);
        border-radius: 9999px;
        padding: 0.24rem 0.82rem;
        letter-spacing: 0.025em;
    }
    .mode-pill-demo {
        background: rgba(255, 255, 255, 0.09);
        color: var(--text-primary);
        border: 1px solid var(--border-hairline);
    }

    /* Hero Titles — Larger & slightly bolder across all 4 tabs */
    .hero-title {
        font-family: 'Avenir Next', 'SF Pro Display', 'Helvetica Neue', sans-serif !important;
        font-size: 2.65rem !important;
        font-weight: 500 !important;
        letter-spacing: -0.032em !important;
        line-height: 1.12 !important;
        color: var(--text-primary) !important;
        margin: 0.45rem 0 0.5rem 0 !important;
        text-wrap: balance;
    }
    .hero-serif-cyan {
        font-family: 'Iowan Old Style', 'Georgia', serif !important;
        font-style: italic !important;
        font-weight: 500 !important;
        color: var(--accent-cyan) !important;
    }
    .hero-serif-violet {
        font-family: 'Iowan Old Style', 'Georgia', serif !important;
        font-style: italic !important;
        font-weight: 500 !important;
        color: var(--accent-violet) !important;
    }
    .hero-serif-lime {
        font-family: 'Iowan Old Style', 'Georgia', serif !important;
        font-style: italic !important;
        font-weight: 500 !important;
        color: var(--accent-lime) !important;
    }

    .hero-desc {
        font-size: 0.94rem;
        font-weight: 300;
        line-height: 1.6;
        color: var(--text-secondary);
        max-width: 72ch;
        margin: 0 0 0.85rem 0;
    }

    .pillar-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
        margin-bottom: 1.15rem;
    }
    .pillar-tag {
        font-size: 0.74rem;
        font-weight: 400;
        color: var(--text-secondary);
        background: rgba(255, 255, 255, 0.035);
        border: 1px solid var(--border-hairline);
        border-radius: 9999px;
        padding: 0.2rem 0.72rem;
    }
    .pillar-tag-cyan { border-color: rgba(56, 189, 248, 0.45); color: var(--accent-cyan); }
    .pillar-tag-violet { border-color: rgba(165, 180, 252, 0.45); color: var(--accent-violet); }
    .pillar-tag-lime { border-color: rgba(180, 247, 78, 0.45); color: var(--accent-lime); }

    .hairline {
        border: none;
        border-top: 1px solid var(--border-hairline);
        margin: 1rem 0 1.2rem 0;
    }

    /* Prominent 4-Agent Switcher Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.45rem;
        background: var(--bg-surface);
        padding: 0.36rem;
        border-radius: 10px;
        border: 1px solid var(--border-hairline);
        margin-bottom: 1.1rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        padding: 0 1.35rem !important;
        font-size: 0.88rem !important;
        font-weight: 400 !important;
        color: var(--text-muted) !important;
        background: transparent !important;
        border-radius: 7px !important;
        border: 1px solid transparent !important;
        transition: background-color 160ms ease, color 160ms ease !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--text-primary) !important;
        background: rgba(255, 255, 255, 0.05) !important;
    }
    .stTabs [aria-selected="true"] {
        background: #FFFFFF !important;
        color: #0B0D14 !important;
        font-weight: 600 !important;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.28);
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none !important; }

    /* Stat Cards — tabular numerals for crisp alignment */
    [data-testid="stMetric"] {
        background: var(--bg-surface) !important;
        border: 1px solid var(--border-hairline) !important;
        border-radius: 8px !important;
        padding: 0.8rem 1rem !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.76rem !important;
        font-weight: 400 !important;
        color: var(--text-muted) !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.52rem !important;
        font-weight: 400 !important;
        font-variant-numeric: tabular-nums !important;
        letter-spacing: -0.02em !important;
        color: var(--text-primary) !important;
    }

    /* Tables — tabular numerals */
    [data-testid="stDataFrame"] {
        font-variant-numeric: tabular-nums;
    }

    /* Crisp White Pill Primary CTA */
    button[kind="primary"] {
        background-color: #FFFFFF !important;
        border: 1px solid #FFFFFF !important;
        color: #0B0D14 !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        border-radius: 9999px !important;
        transition: opacity 160ms ease, transform 160ms ease !important;
    }
    button[kind="primary"]:hover {
        opacity: 0.9 !important;
    }

    /* Outlined Dark Secondary / Pill Controls */
    button[kind="secondary"] {
        background-color: rgba(255, 255, 255, 0.02) !important;
        border: 1px solid var(--border-strong) !important;
        color: var(--text-primary) !important;
        font-weight: 400 !important;
        font-size: 0.83rem !important;
        border-radius: 9999px !important;
        transition: background-color 160ms ease, border-color 160ms ease !important;
    }
    button[kind="secondary"]:hover {
        background-color: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(255, 255, 255, 0.55) !important;
    }

    /* Form Controls */
    .stSelectbox > div > div,
    .stTextArea textarea,
    .stTextInput input,
    .stNumberInput input {
        background-color: var(--bg-input) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-hairline) !important;
        border-radius: 8px !important;
        font-weight: 400 !important;
    }

    /* Review Summariser: Separated Green Approved & Red Rejected Cards */
    .queue-heading {
        font-size: 0.88rem;
        font-weight: 500;
        color: var(--text-primary);
        margin: 1rem 0 0.55rem 0;
    }
    .reply-box-approved {
        background: var(--approved-bg);
        border: 1px solid var(--approved-border);
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.65rem;
        color: var(--approved-text);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    .reply-box-rejected {
        background: var(--rejected-bg);
        border: 1px solid var(--rejected-border);
        border-radius: 10px;
        padding: 0.95rem 1.15rem;
        margin-bottom: 0.65rem;
        color: var(--rejected-text);
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }
    .reply-box-header {
        font-size: 0.82rem;
        font-weight: 600;
        margin-bottom: 0.4rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .reply-box-body {
        font-size: 0.9rem;
        line-height: 1.56;
        margin: 0;
    }

    /* Animated Processing Shimmer Bar inside st.status */
    @keyframes shimmerSlide {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    .pipeline-shimmer {
        height: 3px;
        width: 100%;
        border-radius: 999px;
        margin: 0.35rem 0 0.6rem 0;
        background: linear-gradient(90deg, #121520 0%, #38BDF8 35%, #A5B4FC 65%, #B4F74E 85%, #121520 100%);
        background-size: 200% 100%;
        animation: shimmerSlide 1.4s linear infinite;
    }
    [data-testid="stStatusWidget"] {
        background-color: var(--bg-surface) !important;
        border: 1px solid rgba(56, 189, 248, 0.32) !important;
        border-radius: 10px !important;
    }

    /* =========================================================================
       CAMPUS FAQ — AUTHENTIC WEBSITE-BOT CHAT WINDOW (DARK EDITORIAL EDITION)
       ========================================================================= */
    .chat-shell {
        max-width: 860px;
        margin: 0.5rem auto 0.85rem auto;
        background: #0F131E;
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 16px;
        box-shadow: 0 18px 48px rgba(0, 0, 0, 0.42);
        overflow: hidden;
    }
    .chat-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.9rem 1.25rem;
        background: #131826;
        border-bottom: 1px solid rgba(255, 255, 255, 0.075);
    }
    .chat-header-left {
        display: flex;
        align-items: center;
        gap: 0.7rem;
    }
    .chat-avatar-circle {
        width: 34px;
        height: 34px;
        border-radius: 9999px;
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.35);
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .chat-bot-title {
        font-size: 0.92rem;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.2;
    }
    .chat-bot-sub {
        font-size: 0.75rem;
        color: var(--text-muted);
        display: flex;
        align-items: center;
        gap: 0.38rem;
        margin-top: 0.12rem;
    }
    .status-dot-live {
        width: 7px;
        height: 7px;
        border-radius: 9999px;
        background: #34D399;
        display: inline-block;
    }
    .status-dot-locked {
        width: 7px;
        height: 7px;
        border-radius: 9999px;
        background: #F59E0B;
        display: inline-block;
    }
    .chat-source-badge {
        font-size: 0.72rem;
        color: var(--accent-cyan);
        background: rgba(56, 189, 248, 0.08);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 9999px;
        padding: 0.22rem 0.75rem;
        max-width: 320px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .chat-feed {
        padding: 1.25rem 1.35rem 1.1rem 1.35rem;
        max-height: 460px;
        overflow-y: auto;
        display: flex;
        flex-direction: column;
        gap: 0.95rem;
        background: #0D101A;
    }
    .msg-row-bot {
        display: flex;
        flex-direction: column;
        align-items: flex-start;
        gap: 0.32rem;
    }
    .msg-meta-bot {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--text-muted);
    }
    .msg-avatar-sm {
        width: 22px;
        height: 22px;
        border-radius: 9999px;
        background: rgba(56, 189, 248, 0.14);
        border: 1px solid rgba(56, 189, 248, 0.3);
        display: inline-flex;
        align-items: center;
        justify-content: center;
    }
    .bubble-bot {
        background: #171C2B;
        border: 1px solid rgba(255, 255, 255, 0.085);
        color: var(--text-primary);
        border-radius: 18px 18px 18px 4px;
        padding: 0.78rem 1.05rem;
        max-width: 78%;
        font-size: 0.91rem;
        line-height: 1.56;
        box-shadow: 0 3px 12px rgba(0, 0, 0, 0.22);
        word-wrap: break-word;
    }
    .bubble-bot-followup {
        margin-top: -0.1rem;
    }
    .bubble-cite {
        margin-top: 0.5rem;
        padding-top: 0.42rem;
        border-top: 1px solid rgba(255, 255, 255, 0.07);
        font-size: 0.74rem;
        color: var(--accent-cyan);
    }
    .bubble-refusal-tag {
        display: inline-block;
        margin-bottom: 0.38rem;
        font-size: 0.7rem;
        font-weight: 500;
        color: #FCD34D;
        background: rgba(245, 158, 11, 0.12);
        border: 1px solid rgba(245, 158, 11, 0.3);
        border-radius: 9999px;
        padding: 0.1rem 0.55rem;
    }
    .msg-row-user {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 0.28rem;
    }
    .msg-meta-user {
        font-size: 0.74rem;
        font-weight: 500;
        color: var(--text-muted);
        padding-right: 0.25rem;
    }
    .bubble-user {
        background: var(--accent-blue);
        color: #FFFFFF;
        border-radius: 18px 18px 4px 18px;
        padding: 0.72rem 1.08rem;
        max-width: 72%;
        font-size: 0.91rem;
        font-weight: 400;
        line-height: 1.5;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.28);
        word-wrap: break-word;
    }
    .api-gate-card {
        max-width: 860px;
        margin: 0.5rem auto 1rem auto;
        background: #121624;
        border: 1px solid rgba(56, 189, 248, 0.28);
        border-radius: 14px;
        padding: 1.35rem 1.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.2rem;
    }
    .api-gate-title {
        font-size: 1rem;
        font-weight: 600;
        color: var(--text-primary);
        margin: 0 0 0.25rem 0;
    }
    .api-gate-desc {
        font-size: 0.87rem;
        color: var(--text-secondary);
        margin: 0;
        line-height: 1.5;
    }
    /* Style native st.chat_input to sit cleanly with the dark chat window */
    [data-testid="stChatInput"] {
        max-width: 860px;
        margin: 0 auto !important;
    }
    [data-testid="stChatInput"] > div {
        background-color: #141826 !important;
        border: 1px solid rgba(255, 255, 255, 0.14) !important;
        border-radius: 9999px !important;
    }
    [data-testid="stChatInput"] textarea {
        color: var(--text-primary) !important;
        font-size: 0.91rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State Defaults ---
st.session_state.setdefault("exec_mode", "demo")
st.session_state.setdefault("gemini_api_key", "")
st.session_state.setdefault("gemini_model", "gemini-3.5-flash-lite")
st.session_state.setdefault("settings_seen", False)
st.session_state.setdefault("faq_chat_history", [])
st.session_state.setdefault("faq_bound_signature", "")


def _format_chat_html(text: str) -> str:
    """Safely escape text and convert simple bold/line-breaks for clean HTML chat bubbles."""
    import re

    safe = html.escape(text or "")
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"`([^`]+)`", r"<code style='background:rgba(255,255,255,0.08);padding:0.08rem 0.3rem;border-radius:4px;'>\1</code>", safe)
    return safe.replace("\n", "<br>")


@st.dialog("Execution Settings")
def show_execution_settings() -> None:
    st.caption(
        "Demo Mode runs deterministic tools offline for Agents 2, 3, and 4. "
        "Live Mode connects your free Google Gemini API key (required for Campus FAQ)."
    )
    selected_mode = st.radio(
        "Execution Mode",
        options=["demo", "live"],
        index=0 if st.session_state["exec_mode"] == "demo" else 1,
        format_func=lambda m: (
            "Demo Mode — Offline deterministic tools"
            if m == "demo"
            else "Live Mode — Google Gemini API (free tier)"
        ),
    )

    key_val = st.session_state["gemini_api_key"]
    model_val = st.session_state["gemini_model"]

    if selected_mode == "live":
        key_val = st.text_input(
            "Gemini API Key",
            value=key_val,
            type="password",
            placeholder="AIza...",
            help="Stored only in browser session memory; never written to disk.",
        )
        model_val = st.selectbox(
            "Model",
            options=["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemma-4-31b"],
            index=["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemma-4-31b"].index(model_val),
        )
        if st.button("Test API Connection", use_container_width=True):
            if not key_val.strip():
                st.error("Paste your Gemini API key first.")
            else:
                with st.spinner(f"Pinging {model_val}..."):
                    try:
                        from google import genai

                        _c = genai.Client(api_key=key_val.strip())
                        _r = _c.models.generate_content(model=model_val, contents="Reply with: OK")
                        _u = getattr(_r, "usage_metadata", None)
                        st.success(
                            f"Connected to `{model_val}` "
                            f"({getattr(_u, 'prompt_token_count', 0)} in / {getattr(_u, 'candidates_token_count', 0)} out tokens)."
                        )
                    except Exception as exc:
                        st.error(f"Connection failed: {exc}")

    st.caption("Always active: PII scrubbing · Deterministic math & fact checks · Human approval gate")

    if st.button("Save & Continue", type="primary", use_container_width=True):
        st.session_state["exec_mode"] = selected_mode
        st.session_state["gemini_api_key"] = key_val.strip()
        st.session_state["gemini_model"] = model_val
        st.session_state["settings_seen"] = True
        st.rerun()


if not st.session_state["settings_seen"]:
    st.session_state["settings_seen"] = True
    show_execution_settings()


def _render_api_banner(trace: dict, risk_note: str = "") -> None:
    if trace.get("mode") != "live":
        return
    if trace.get("input_tokens", 0) > 0:
        st.success(
            f"Live Gemini API verified (`{trace.get('model')}`) — "
            f"{trace.get('input_tokens')} input / {trace.get('output_tokens')} output tokens, "
            f"{trace.get('retries', 0)} retries."
        )
    elif trace.get("warnings"):
        st.warning(f"Live API fell back gracefully: {trace['warnings'][0]}")
    elif risk_note:
        st.info(risk_note)


# --- Top Minimal Header Bar ("kjsit.agents" only) ---
nav_l, nav_m, nav_r = st.columns([6.5, 2.2, 0.55], vertical_alignment="center")
with nav_l:
    st.markdown('<p class="brand-wordmark">kjsit.agents</p>', unsafe_allow_html=True)
with nav_m:
    if st.session_state["exec_mode"] == "live" and st.session_state["gemini_api_key"]:
        pill_html = f'<span class="mode-pill">LIVE · {st.session_state["gemini_model"].upper()}</span>'
    else:
        pill_html = '<span class="mode-pill mode-pill-demo">DEMO · OFFLINE</span>'
    st.markdown(f'<div style="text-align:right;">{pill_html}</div>', unsafe_allow_html=True)
with nav_r:
    if st.button("⚙", key="open_settings_gear", help="Execution Settings", use_container_width=True):
        show_execution_settings()

# --- Prominent 4-Agent Switcher Tabs ---
tab_wf, tab_rev, tab_brief, tab_faq = st.tabs(
    [
        "Workflow Automation",
        "Review Summariser",
        "Research Brief",
        "Campus FAQ",
    ]
)

# ==============================================================================
# TAB 1: WORKFLOW AUTOMATION AGENT
# ==============================================================================
with tab_wf:
    st.markdown(
        '<h1 class="hero-title">Workflow Automation, '
        '<span class="hero-serif-cyan">without guesswork.</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-desc">'
        "Audits multi-sheet <code>.xlsx</code> and <code>.csv</code> trackers using deterministic Python tools—"
        "recovering renamed columns, flagging 9 exception classes with anti-epoch &amp; NaN guards, and drafting "
        "an approval-gated status note verified against exact audit counts."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="pillar-row">
            <span class="pillar-tag pillar-tag-cyan">.xlsx &amp; .csv parity</span>
            <span class="pillar-tag">Schema recovery</span>
            <span class="pillar-tag">Post-LLM consistency verifier</span>
            <span class="pillar-tag">32 / 32 evals passing</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="hairline">', unsafe_allow_html=True)

    sample_dir = AGENT4_ROOT / "data"
    edge_dir = sample_dir / "edge_case_sheets"
    DATASET_OPTIONS = {
        "kjsit_expense_tracker.xlsx (150 rows, multi-sheet)": str(sample_dir / "kjsit_expense_tracker.xlsx"),
        "kjsit_expense_tracker.csv (150 rows, CSV twin)": str(sample_dir / "kjsit_expense_tracker.csv"),
        "Edge Case: renamed_headers.xlsx (schema recovery)": str(edge_dir / "renamed_headers.xlsx"),
        "Edge Case: missing_columns.xlsx (graceful error)": str(edge_dir / "missing_columns.xlsx"),
        "Edge Case: corrupted_excel.xlsx (crash protection)": str(edge_dir / "corrupted_excel.xlsx"),
        "Upload your own .xlsx or .csv file": "__upload__",
    }

    c1, c2, c3, c4 = st.columns([3.8, 1.8, 1.6, 1.3], vertical_alignment="bottom")
    with c1:
        chosen_label = st.selectbox("Spreadsheet Source", options=list(DATASET_OPTIONS.keys()), index=0, key="wf_src")
    selected_path = DATASET_OPTIONS[chosen_label]
    if selected_path == "__upload__":
        uploaded = st.file_uploader("Upload .xlsx, .xlsm, or .csv", type=["xlsx", "xlsm", "csv"], key="wf_upload")
        if uploaded is not None:
            tmp = Path(tempfile.gettempdir()) / uploaded.name
            tmp.write_bytes(uploaded.getvalue())
            selected_path = str(tmp)
        else:
            selected_path = ""

    sheet_opts = ["Default"]
    if selected_path and Path(selected_path).exists():
        pre = inspect_spreadsheet(selected_path)
        if pre.file_format in (".xlsx", ".xlsm") and len(pre.sheet_names) > 1:
            sheet_opts = pre.sheet_names

    with c2:
        picked_sheet = st.selectbox("Worksheet", options=sheet_opts, index=0, disabled=(sheet_opts == ["Default"]), key="wf_sheet")
        selected_sheet = None if picked_sheet == "Default" else picked_sheet
    with c3:
        with st.popover("Rules & Limits", use_container_width=True):
            max_amt = st.number_input("High-Value Cutoff (INR)", min_value=1000.0, value=50000.0, step=5000.0)
            overdue_days = st.number_input("Overdue Pending (Days)", min_value=1, value=30, step=5)
            enabled_rules = st.multiselect("Active Rules", options=sorted(ALL_RULES), default=sorted(ALL_RULES))
    with c4:
        run_wf = st.button("Run Audit →", type="primary", use_container_width=True, key="run_wf_btn")

    if run_wf and selected_path:
        mode_now = st.session_state["exec_mode"]
        with st.status(
            f"Running Workflow Automation ({'Live Gemini API' if mode_now == 'live' else 'Offline Demo'})...",
            expanded=True,
        ) as status_box:
            st.markdown('<div class="pipeline-shimmer"></div>', unsafe_allow_html=True)
            st.write("1. Inspecting spreadsheet & resolving schema mapping...")
            agent = WorkflowAutomationAgent(
                mode=mode_now,
                api_key=st.session_state["gemini_api_key"],
                model=st.session_state["gemini_model"],
                max_amount_inr=float(max_amt),
                overdue_days=int(overdue_days),
                enabled_rules=set(enabled_rules),
            )
            st.write("2. Running deterministic pandas rules & INR calculations...")
            if mode_now == "live":
                st.write(f"3. Scrubbing PII & drafting StatusNote via `{st.session_state['gemini_model']}`...")
            res = agent.run(file_path=selected_path, sheet_name=selected_sheet, dry_run=True)
            st.write("4. Verifying consistency & preparing HITL preview...")
            st.session_state["wf_result"] = res
            status_box.update(
                label=f"Audit complete in {res.trace.get('total_duration_ms', 0):.0f} ms",
                state="complete" if res.success else "error",
                expanded=False,
            )

    wf_res = st.session_state.get("wf_result")
    if wf_res is not None:
        if not wf_res.success:
            st.error(f"Handled cleanly — **{wf_res.error_code}**: {wf_res.error_message}")
            with st.expander("Run Trace", expanded=True):
                st.json(wf_res.trace)
        else:
            _render_api_banner(wf_res.trace)
            if wf_res.inspection and wf_res.inspection.warnings:
                for w in wf_res.inspection.warnings:
                    st.info(w)

            rep = wf_res.exception_report
            fin = rep.financial_summary
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Rows Scanned", rep.total_rows)
            m2.metric("Clean Rows", rep.clean_rows)
            m3.metric("Exceptions", rep.total_exceptions)
            m4.metric("Validated Spend", f"INR {fin.total_valid_amount_inr:,.0f}")

            sub_exc, sub_note, sub_trace = st.tabs(["Exceptions & Triage", "Status Note (HITL)", "Run Trace & JSON"])
            with sub_exc:
                if not rep.exceptions:
                    st.success("All rows passed validation with zero exceptions.")
                else:
                    sev_filter = st.multiselect("Filter Severity", ["high", "medium", "low"], default=["high", "medium", "low"])
                    exc_df = pd.DataFrame([e.model_dump() for e in rep.exceptions])
                    edited_df = st.data_editor(
                        exc_df[exc_df["severity"].isin(sev_filter)].copy(),
                        use_container_width=True,
                        hide_index=True,
                        disabled=["row_number", "record_id", "column", "rule_violated", "severity", "observed_value", "suggested_action"],
                        column_config={
                            "review_state": st.column_config.SelectboxColumn(
                                "Review State",
                                options=["Pending Review", "Approved", "Resolved", "Escalated", "Dismissed"],
                                required=True,
                            ),
                        },
                        key="wf_triage_editor",
                    )
                    review_map = {
                        (int(r["row_number"]), str(r["rule_violated"])): str(r["review_state"])
                        for _, r in edited_df.iterrows()
                    }
                    xlsx_bytes = export_audit_workbook_bytes(rep, review_states=review_map)
                    st.download_button(
                        "Export Formatted Audit Workbook (.xlsx)",
                        data=xlsx_bytes,
                        file_name="workflow_audit_report.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    )

            with sub_note:
                if wf_res.trace.get("mode") == "live" and wf_res.deterministic_markdown != wf_res.draft_markdown:
                    if st.toggle("Compare Deterministic Python Draft vs. AI Draft", value=False):
                        d1, d2 = st.columns(2)
                        with d1:
                            st.caption("Deterministic Python Baseline")
                            st.markdown(wf_res.deterministic_markdown or "")
                        with d2:
                            st.caption("Gemini Draft (Consistency Verified)")
                            st.markdown(wf_res.draft_markdown or "")

                edited_md = st.text_area("Draft Status Note", value=wf_res.draft_markdown or "", height=280, key="wf_note_edit")
                b1, b2, _ = st.columns([1.8, 1.8, 3.4])
                with b1:
                    if st.button("Approve & Save Draft", type="primary", use_container_width=True, key="wf_approve_btn"):
                        out_path = AGENT4_ROOT / "outputs" / "approved_status_note.md"
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        final_md = edited_md.replace(
                            "DRAFT — PENDING HUMAN APPROVAL (Do not distribute until reviewed)",
                            "APPROVED FOR DISTRIBUTION",
                        )
                        out_path.write_text(final_md, encoding="utf-8")
                        st.success(f"Approved and saved to `outputs/{out_path.name}`.")
                with b2:
                    st.download_button("Download Note (.md)", data=edited_md, file_name="status_note.md", mime="text/markdown", use_container_width=True)

            with sub_trace:
                tr = wf_res.trace
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Latency", f"{tr.get('total_duration_ms', 0):.1f} ms")
                k2.metric("Tool Calls", len(tr.get("tool_calls", [])))
                k3.metric("PII Redacted", tr.get("pii_redactions", 0))
                k4.metric("Retries", tr.get("retries", 0))
                if tr.get("tool_calls"):
                    st.dataframe(pd.DataFrame(tr["tool_calls"]), use_container_width=True, hide_index=True)
                with st.expander("Strict JSON Output Contract (allow_nan=False)", expanded=False):
                    st.code(json.dumps(wf_res.model_dump(exclude={"draft_markdown", "deterministic_markdown"}), indent=2, allow_nan=False), language="json")

# ==============================================================================
# TAB 2: REVIEW SUMMARISER AGENT (SEPARATED GREEN APPROVED & RED REJECTED)
# ==============================================================================
with tab_rev:
    st.markdown(
        '<h1 class="hero-title">Review Summariser, '
        '<span class="hero-serif-violet">human-approved.</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-desc">'
        "Groups guest reviews in batches of 20, scrubs PII (contacts &amp; inline names) before any LLM call, "
        "blocks prompt-injection attacks and safety/billing escalations, and separates approved &amp; rejected "
        "replies cleanly in a Human-in-the-Loop approval queue."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="pillar-row">
            <span class="pillar-tag pillar-tag-violet">Batch-of-20 map-reduce</span>
            <span class="pillar-tag">v2 PII &amp; injection defense</span>
            <span class="pillar-tag">Forbidden-promise guard</span>
            <span class="pillar-tag">30 / 30 evals passing</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="hairline">', unsafe_allow_html=True)

    rev_data_dir = AGENT2_ROOT / "data"
    REV_DATASETS = {
        "Mumbai Hotel & Restaurant (100 reviews — raw_reviews_100.csv)": str(rev_data_dir / "raw_reviews_100.csv"),
        "Bandra Specialty Cafe (60 reviews — cafe_reviews_60.csv)": str(rev_data_dir / "cafe_reviews_60.csv"),
        "Lonavala Weekend Resort (80 reviews — resort_reviews_80.csv)": str(rev_data_dir / "resort_reviews_80.csv"),
        "Upload custom .csv or .xlsx reviews": "__upload__",
    }

    rc1, rc2, rc3 = st.columns([5.0, 1.6, 1.6], vertical_alignment="bottom")
    with rc1:
        rev_choice = st.selectbox("Review Dataset", options=list(REV_DATASETS.keys()), index=0, key="rev_src_select")
    with rc2:
        batch_sz = st.number_input("Batch Size", min_value=5, max_value=50, value=20, step=5, key="rev_batch_sz")
    with rc3:
        run_rev = st.button("Analyse Reviews →", type="primary", use_container_width=True, key="run_rev_btn")

    rev_file_path = REV_DATASETS[rev_choice]
    if rev_file_path == "__upload__":
        rev_up = st.file_uploader("Upload .csv or .xlsx with 'rating' & 'review_text'", type=["csv", "xlsx"], key="rev_upload")
        if rev_up is not None:
            tmp_rev = Path(tempfile.gettempdir()) / rev_up.name
            tmp_rev.write_bytes(rev_up.getvalue())
            rev_file_path = str(tmp_rev)
        else:
            rev_file_path = ""

    if run_rev and rev_file_path:
        mode_now = st.session_state["exec_mode"]
        with st.status(
            f"Analysing Reviews ({'Live Gemini API' if mode_now == 'live' else 'Offline Demo'})...",
            expanded=True,
        ) as status_box:
            st.markdown('<div class="pipeline-shimmer"></div>', unsafe_allow_html=True)
            st.write("1. Loading reviews & dropping identity columns...")
            st.write(f"2. Scrubbing PII, flagging risks & blocking injections (batches of {int(batch_sz)})...")
            if mode_now == "live":
                st.write(f"3. Drafting policy-checked theme replies via `{st.session_state['gemini_model']}`...")
            rev_agent = ReviewSummariserAgent(
                mode=mode_now,
                api_key=st.session_state["gemini_api_key"],
                model=st.session_state["gemini_model"],
                batch_size=int(batch_sz),
            )
            r_out = rev_agent.run(rev_file_path)
            st.session_state["rev_result"] = r_out
            status_box.update(
                label=f"Analysed {r_out.total_reviews} reviews in {r_out.trace.get('total_duration_ms', 0):.0f} ms",
                state="complete" if r_out.success else "error",
                expanded=False,
            )

    rev_res = st.session_state.get("rev_result")
    if rev_res is not None:
        if not rev_res.success:
            st.error(rev_res.error_message)
        else:
            rm1, rm2, rm3, rm4, rm5 = st.columns(5)
            rm1.metric("Reviews", rev_res.total_reviews)
            rm2.metric("Avg Rating", f"{rev_res.avg_rating:.2f} ★")
            rm3.metric("PII Redacted", rev_res.pii_redactions)
            rm4.metric("Risk Flags", rev_res.risk_flagged_count)
            rm5.metric("Injections Blocked", rev_res.injection_blocked_count)

            _render_api_banner(
                rev_res.trace,
                risk_note="Live Mode active — all themes contained risk-flagged reviews and were routed to Duty Manager templates.",
            )

            rt_queue, rt_alerts, rt_trace = st.tabs(["HITL Approval Queue", "Risk & Injection Alerts", "Run Trace"])
            with rt_queue:
                indexed_themes = list(enumerate(rev_res.themes))
                pending_items = [(i, t) for i, t in indexed_themes if t.approval_status == "PENDING_APPROVAL"]
                approved_items = [(i, t) for i, t in indexed_themes if t.approval_status in ("APPROVED", "EDITED_AND_APPROVED")]
                rejected_items = [(i, t) for i, t in indexed_themes if t.approval_status == "REJECTED"]

                total_themes = len(rev_res.themes)
                edited_cnt = sum(1 for _, t in approved_items if t.approval_status == "EDITED_AND_APPROVED")
                approval_rate = (len(approved_items) / total_themes * 100) if total_themes else 0.0
                edit_rate = (edited_cnt / len(approved_items) * 100) if approved_items else 0.0

                st.caption(
                    f"HITL Progress: **{len(approved_items)}/{total_themes} Approved ({approval_rate:.0f}%)** · "
                    f"**{len(rejected_items)} Rejected** · **{len(pending_items)} Pending** · "
                    f"**Human Edit Rate: {edit_rate:.0f}%**"
                )

                st.markdown(f'<div class="queue-heading">Pending Review ({len(pending_items)})</div>', unsafe_allow_html=True)
                if not pending_items:
                    st.info("All themes have been reviewed.")
                for pos, (idx, theme) in enumerate(pending_items):
                    risk_tag = " · Manager Escalation" if theme.contains_risk_escalation else ""
                    with st.expander(
                        f"{theme.theme_name} — {theme.review_count} reviews ({theme.avg_rating}★){risk_tag}",
                        expanded=(pos == 0),
                    ):
                        for q in theme.representative_quotes:
                            st.markdown(f"- *{q}*")
                        new_draft = st.text_area("Polite Response Draft", value=theme.current_draft, height=100, key=f"rev_draft_{idx}")
                        theme.current_draft = new_draft
                        policy_warns = check_forbidden_promises(new_draft)
                        if policy_warns:
                            st.warning(f"Policy Guardrail Alert: {', '.join(policy_warns)}")
                        ab1, ab2, ab3, _ = st.columns([1.3, 1.5, 1.2, 3.2])
                        with ab1:
                            if st.button("Approve", key=f"rev_app_{idx}", type="primary", use_container_width=True, disabled=bool(policy_warns)):
                                theme.approval_status = (
                                    "EDITED_AND_APPROVED"
                                    if theme.current_draft.strip() != theme.original_draft.strip()
                                    else "APPROVED"
                                )
                                st.rerun()
                        with ab2:
                            if st.button("Reset Draft", key=f"rev_rst_{idx}", use_container_width=True):
                                theme.current_draft = theme.original_draft
                                st.rerun()
                        with ab3:
                            if st.button("Reject", key=f"rev_rej_{idx}", use_container_width=True):
                                theme.approval_status = "REJECTED"
                                st.rerun()

                if approved_items:
                    st.markdown('<hr class="hairline">', unsafe_allow_html=True)
                    st.markdown(f'<div class="queue-heading" style="color:#34D399;">Approved Replies ({len(approved_items)})</div>', unsafe_allow_html=True)
                    for idx, theme in approved_items:
                        badge = "EDITED & APPROVED" if theme.approval_status == "EDITED_AND_APPROVED" else "APPROVED"
                        col_box, col_undo = st.columns([6.5, 1.3], vertical_alignment="center")
                        with col_box:
                            st.markdown(
                                f"""
                                <div class="reply-box-approved">
                                    <div class="reply-box-header">
                                        <span>✓ {html.escape(theme.theme_name)} ({theme.review_count} reviews · {theme.avg_rating}★)</span>
                                        <span>{badge}</span>
                                    </div>
                                    <p class="reply-box-body">{html.escape(theme.current_draft)}</p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        with col_undo:
                            if st.button("Move to Pending", key=f"rev_undo_app_{idx}", use_container_width=True):
                                theme.approval_status = "PENDING_APPROVAL"
                                st.rerun()

                if rejected_items:
                    st.markdown('<hr class="hairline">', unsafe_allow_html=True)
                    st.markdown(f'<div class="queue-heading" style="color:#F87171;">Rejected Replies ({len(rejected_items)})</div>', unsafe_allow_html=True)
                    for idx, theme in rejected_items:
                        col_box, col_undo = st.columns([6.5, 1.3], vertical_alignment="center")
                        with col_box:
                            st.markdown(
                                f"""
                                <div class="reply-box-rejected">
                                    <div class="reply-box-header">
                                        <span>✕ {html.escape(theme.theme_name)} ({theme.review_count} reviews · {theme.avg_rating}★)</span>
                                        <span>REJECTED</span>
                                    </div>
                                    <p class="reply-box-body">{html.escape(theme.current_draft)}</p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        with col_undo:
                            if st.button("Restore", key=f"rev_undo_rej_{idx}", use_container_width=True):
                                theme.approval_status = "PENDING_APPROVAL"
                                st.rerun()

                st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
                if st.button("Save Approved Responses to CSV", type="primary", disabled=(len(approved_items) == 0), key="rev_export_btn"):
                    saved_n, _ = save_approved_responses(rev_res.themes, str(AGENT2_ROOT / "outputs" / "approved_responses.csv"))
                    st.success(f"Exported {saved_n} human-approved response(s) to `02-review-summariser/outputs/approved_responses.csv`.")

            with rt_alerts:
                flagged = [r.model_dump() for r in rev_res.tagged_reviews if r.risk_flag or r.injection_detected]
                if flagged:
                    st.dataframe(pd.DataFrame(flagged), use_container_width=True, hide_index=True)
                else:
                    st.success("No risk flags or prompt injections detected.")

            with rt_trace:
                st.json(rev_res.trace)

# ==============================================================================
# TAB 3: RESEARCH BRIEF GENERATOR (AGENT 3)
# ==============================================================================
with tab_brief:
    st.markdown(
        '<h1 class="hero-title">Research Brief, '
        '<span class="hero-serif-lime">every figure cited.</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-desc">'
        "Separates deterministic <code>FactTable</code> extraction from 1-page market brief drafting, then runs "
        "a sentence-level fact-checker that strips any uncited statistic, mangled URL, or unverified number "
        "before human approval."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="pillar-row">
            <span class="pillar-tag pillar-tag-lime">100% inline-cited figures</span>
            <span class="pillar-tag">Separated FactTable</span>
            <span class="pillar-tag">Auto-strips unverified stats</span>
            <span class="pillar-tag">25 / 25 evals (4 break tests)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="hairline">', unsafe_allow_html=True)

    brief_dir = AGENT3_ROOT / "data"
    BRIEF_PACKS = {
        "India Electric Two-Wheeler Market (2025-2026)": str(brief_dir / "india_ev_2w_2026.json"),
        "India Quick Commerce Market (2025-2026)": str(brief_dir / "india_quick_commerce_2026.json"),
        "India UPI & Digital Payments (2025-2026)": str(brief_dir / "india_upi_payments_2026.json"),
        "Upload your own .json or .csv source pack": "__upload__",
    }

    bc1, bc2 = st.columns([6.2, 1.8], vertical_alignment="bottom")
    with bc1:
        brief_choice = st.selectbox("Market Source Pack", options=list(BRIEF_PACKS.keys()), index=0, key="brief_src_select")
    with bc2:
        run_brief = st.button("Generate Brief →", type="primary", use_container_width=True, key="run_brief_btn")

    brief_file_path = BRIEF_PACKS[brief_choice]
    if brief_file_path == "__upload__":
        brief_up = st.file_uploader("Upload .json or .csv source pack", type=["json", "csv"], key="brief_upload")
        if brief_up is not None:
            tmp_b = Path(tempfile.gettempdir()) / brief_up.name
            tmp_b.write_bytes(brief_up.getvalue())
            brief_file_path = str(tmp_b)
        else:
            brief_file_path = ""

    if run_brief and brief_file_path:
        mode_now = st.session_state["exec_mode"]
        with st.status(
            f"Generating Verified 1-Page Brief ({'Live Gemini API' if mode_now == 'live' else 'Offline Demo'})...",
            expanded=True,
        ) as status_box:
            st.markdown('<div class="pipeline-shimmer"></div>', unsafe_allow_html=True)
            st.write("1. Loading & validating HTTPS source pack...")
            st.write("2. Extracting verbatim numeric FactTable...")
            if mode_now == "live":
                st.write(f"3. Drafting 1-page narrative brief via `{st.session_state['gemini_model']}`...")
            st.write("4. Running sentence-level citation & verbatim-figure fact-checker...")
            b_agent = ResearchBriefAgent(
                mode=mode_now,
                api_key=st.session_state["gemini_api_key"],
                model=st.session_state["gemini_model"],
            )
            b_out = b_agent.run(brief_file_path, approved=False)
            st.session_state["brief_result"] = b_out
            status_box.update(
                label=f"Brief verified ({b_out.citation_coverage_pct:.0f}% citation coverage) in {b_out.trace.get('total_duration_ms', 0):.0f} ms",
                state="complete" if b_out.success else "error",
                expanded=False,
            )

    brief_res = st.session_state.get("brief_result")
    if brief_res is not None:
        if not brief_res.success:
            st.error(brief_res.error_message)
        else:
            bm1, bm2, bm3, bm4 = st.columns(4)
            bm1.metric("Sources Audited", brief_res.sources_count)
            bm2.metric("Verified Claims", brief_res.verified_claims)
            bm3.metric("Stripped Claims", brief_res.stripped_claims)
            bm4.metric("Citation Coverage", f"{brief_res.citation_coverage_pct:.0f}%")

            _render_api_banner(brief_res.trace)

            bt_brief, bt_audit, bt_facts = st.tabs(["1-Page Brief (HITL)", "Claim Audit Table", "FactTable & Trace"])
            with bt_brief:
                edited_brief = st.text_area("Verified 1-Page Brief", value=brief_res.brief_markdown, height=300, key="brief_edit")
                bb1, bb2, _ = st.columns([1.8, 1.8, 3.4])
                with bb1:
                    if st.button("Approve & Save Brief", type="primary", use_container_width=True, key="brief_approve_btn"):
                        out_b = AGENT3_ROOT / "outputs" / "approved_market_brief.md"
                        out_b.parent.mkdir(parents=True, exist_ok=True)
                        final_b = edited_brief.replace(
                            "DRAFT — PENDING HUMAN APPROVAL (Verify every link before sharing)",
                            "APPROVED FOR DISTRIBUTION",
                        )
                        out_b.write_text(final_b, encoding="utf-8")
                        st.success(f"Approved and saved to `03-research-brief-generator/outputs/{out_b.name}`.")
                with bb2:
                    st.download_button("Download Brief (.md)", data=edited_brief, file_name="market_brief.md", mime="text/markdown", use_container_width=True)

            with bt_audit:
                if brief_res.audit_rows:
                    st.dataframe(pd.DataFrame([a.model_dump() for a in brief_res.audit_rows]), use_container_width=True, hide_index=True)
                else:
                    st.info("No numeric claims found to audit.")

            with bt_facts:
                if brief_res.facts:
                    st.dataframe(pd.DataFrame([f.model_dump() for f in brief_res.facts]), use_container_width=True, hide_index=True)
                with st.expander("Run Trace", expanded=False):
                    st.json(brief_res.trace)

# ==============================================================================
# TAB 4: CAMPUS FAQ AGENT — AUTHENTIC WEBSITE CHATBOT (LIVE API REQUIRED)
# ==============================================================================
with tab_faq:
    st.markdown(
        '<h1 class="hero-title">Campus FAQ Agent, '
        '<span class="hero-serif-cyan">grounded or refused.</span></h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="hero-desc">'
        "Source-bound chatbot powered by Google Gemini and grounded exclusively in the official "
        "<strong>KJSIT Second Year B.Tech. IT Autonomy Syllabus (Scheme III)</strong> Markdown corpus—or "
        "any <code>.md</code> / <code>.txt</code> file you upload. Refuses out-of-scope questions and "
        "prompt injections with <code>\"I don't know\"</code>."
        "</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="pillar-row">
            <span class="pillar-tag pillar-tag-cyan">Live Gemini API required</span>
            <span class="pillar-tag">Official SY IT Syllabus (.md)</span>
            <span class="pillar-tag">Strictly source-bound</span>
            <span class="pillar-tag">31 / 31 evals passing</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<hr class="hairline">', unsafe_allow_html=True)

    faq_docs_dir = str(AGENT1_ROOT / "data" / "department_docs")
    f_ctrl_l, f_ctrl_r = st.columns([6.0, 1.3], vertical_alignment="center")
    with f_ctrl_l:
        faq_src_mode = st.radio(
            "Knowledge Base",
            options=[
                "Built-in: Official KJSIT SY IT Syllabus (Scheme III)",
                "Upload your own .md or .txt files",
            ],
            horizontal=True,
            key="faq_doc_src",
        )
    with f_ctrl_r:
        if st.button("Clear Chat", use_container_width=True, key="faq_clear_chat"):
            st.session_state["faq_chat_history"] = []
            st.rerun()

    active_doc_paths = [faq_docs_dir]
    bound_label = "KJSIT_SY_IT_Syllabus_Scheme_III.md"
    bot_display_name = "KJSIT Syllabus Bot"
    is_custom_upload = faq_src_mode.startswith("Upload")

    if is_custom_upload:
        bot_display_name = "Document Bot"
        faq_uploads = st.file_uploader(
            "Upload Markdown (.md) or Text (.txt) files — the bot binds strictly to these files and nothing else",
            type=["md", "txt"],
            accept_multiple_files=True,
            key="faq_upload",
        )
        if faq_uploads:
            active_doc_paths = []
            uploaded_names = []
            for up in faq_uploads:
                tp = Path(tempfile.gettempdir()) / up.name
                tp.write_bytes(up.getvalue())
                active_doc_paths.append(str(tp))
                uploaded_names.append(up.name)
            bound_label = ", ".join(uploaded_names)
        else:
            active_doc_paths = []
            bound_label = "Waiting for .md or .txt file..."

    # Reset chat cleanly whenever the bound source switches so old answers never bleed across docs
    bound_sig = f"{faq_src_mode}::{bound_label}"
    if st.session_state["faq_bound_signature"] != bound_sig:
        st.session_state["faq_bound_signature"] = bound_sig
        st.session_state["faq_chat_history"] = []

    live_api_ready = (
        st.session_state["exec_mode"] == "live" and bool(st.session_state["gemini_api_key"].strip())
    )

    if not live_api_ready:
        g_left, g_right = st.columns([5.6, 1.8], vertical_alignment="center")
        with g_left:
            st.markdown(
                """
                <div class="api-gate-card" style="margin:0;">
                    <div>
                        <p class="api-gate-title">Live Gemini API Key Required for Campus FAQ</p>
                        <p class="api-gate-desc">
                            Campus FAQ is the only agent that requires an LLM API to understand natural student questions
                            (like <em>"How many subjects in sem 4?"</em>) while staying strictly bound to your Markdown source.
                            Connect your free Google AI Studio key in Execution Settings to start chatting.
                        </p>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with g_right:
            if st.button("Connect API Key ⚙", type="primary", use_container_width=True, key="faq_connect_api"):
                show_execution_settings()

    # Build authentic left/right chat window HTML matching the reference aesthetic
    status_dot_cls = "status-dot-live" if live_api_ready else "status-dot-locked"
    status_text = (
        f"Online · {st.session_state['gemini_model']}"
        if live_api_ready
        else "Awaiting Gemini API key"
    )

    feed_parts = []
    # Initial welcoming bot bubbles (reference style)
    if is_custom_upload and active_doc_paths:
        welcome_1 = f"File received: **{bound_label}**."
        welcome_2 = "I'm now strictly bound to your uploaded file(s) and nothing else. What would you like to ask?"
    elif is_custom_upload:
        welcome_1 = "Upload a `.md` or `.txt` file above to get started."
        welcome_2 = "Once received, I'll bind myself strictly to your document and refuse anything outside it."
    else:
        welcome_1 = "Hi! I'm strictly bound to the official **KJSIT Second Year IT Syllabus (Scheme III)**."
        welcome_2 = "Ask me about Sem 3 or Sem 4 subjects, credits, exam marks, labs, or honors—and if it isn't in the syllabus, I'll say \"I don't know\"."

    feed_parts.append(
        f'<div class="msg-row-bot">'
        f'  <div class="msg-meta-bot"><span class="msg-avatar-sm">{BOT_AVATAR_SVG}</span><span>{html.escape(bot_display_name)}</span></div>'
        f'  <div class="bubble-bot">{_format_chat_html(welcome_1)}</div>'
        f'  <div class="bubble-bot bubble-bot-followup">{_format_chat_html(welcome_2)}</div>'
        f'</div>'
    )

    for msg in st.session_state["faq_chat_history"]:
        if msg["role"] == "user":
            feed_parts.append(
                f'<div class="msg-row-user">'
                f'  <div class="msg-meta-user">You</div>'
                f'  <div class="bubble-user">{_format_chat_html(msg["content"])}</div>'
                f'</div>'
            )
        else:
            refusal_html = ""
            if msg.get("refused"):
                stage = html.escape(str(msg.get("refusal_stage") or "REFUSED"))
                refusal_html = f'<div class="bubble-refusal-tag">Not in source · {stage}</div><br>'
            cite_html = ""
            if msg.get("citations") and not msg.get("refused"):
                c_txt = html.escape(" · ".join(msg["citations"]))
                cite_html = f'<div class="bubble-cite">Source: {c_txt}</div>'
            feed_parts.append(
                f'<div class="msg-row-bot">'
                f'  <div class="msg-meta-bot"><span class="msg-avatar-sm">{BOT_AVATAR_SVG}</span><span>{html.escape(bot_display_name)}</span></div>'
                f'  <div class="bubble-bot">{refusal_html}{_format_chat_html(msg["content"])}{cite_html}</div>'
                f'</div>'
            )

    chat_window_html = (
        f'<div class="chat-shell">'
        f'  <div class="chat-header">'
        f'    <div class="chat-header-left">'
        f'      <div class="chat-avatar-circle">{BOT_AVATAR_SVG}</div>'
        f'      <div>'
        f'        <div class="chat-bot-title">{html.escape(bot_display_name)}</div>'
        f'        <div class="chat-bot-sub"><span class="{status_dot_cls}"></span><span>{html.escape(status_text)}</span></div>'
        f'      </div>'
        f'    </div>'
        f'    <div class="chat-source-badge" title="{html.escape(bound_label)}">{html.escape(bound_label)}</div>'
        f'  </div>'
        f'  <div class="chat-feed">{"".join(feed_parts)}</div>'
        f'</div>'
    )
    st.markdown(chat_window_html, unsafe_allow_html=True)

    # Quick-ask chips neatly aligned under the chat card (for built-in syllabus)
    quick_prompt = None
    if not is_custom_upload:
        _, qcol, _ = st.columns([0.8, 6.8, 0.8])
        with qcol:
            qp1, qp2, qp3, qp4 = st.columns(4)
            if qp1.button("Sem 4 subjects?", use_container_width=True, key="faq_q1"):
                quick_prompt = "How many subjects are there in sem 4?"
            if qp2.button("ITC302 topics", use_container_width=True, key="faq_q2"):
                quick_prompt = "What topics and prerequisite does ITC302 Data Structures and Analysis cover?"
            if qp3.button("Multiple Exit credits", use_container_width=True, key="faq_q3"):
                quick_prompt = "How many credits are required for UG Diploma vs B.Tech Honors?"
            if qp4.button("Trap: Hostel menu", use_container_width=True, key="faq_q4"):
                quick_prompt = "What is on the hostel mess breakfast menu on Wednesdays?"

    # Native st.chat_input — always active when docs exist; replies "Insert API token" if no key is set
    docs_ready = bool(active_doc_paths)
    input_placeholder = (
        "Type your message here..."
        if docs_ready
        else "Upload a .md or .txt file above to start chatting..."
    )
    typed_prompt = st.chat_input(input_placeholder, disabled=not docs_ready)
    final_prompt = (quick_prompt or typed_prompt) if docs_ready else None

    if final_prompt and not live_api_ready:
        st.session_state["faq_chat_history"].append({"role": "user", "content": final_prompt})
        st.session_state["faq_chat_history"].append(
            {
                "role": "assistant",
                "content": "Please insert your Gemini API token in **Execution Settings (⚙ top-right)** to chat with Campus FAQ.",
                "refused": True,
                "refusal_stage": "API_TOKEN_REQUIRED",
                "top_score": 0.0,
                "citations": [],
                "chunks": [],
                "trace": {},
            }
        )
        st.rerun()

    if final_prompt and live_api_ready:
        st.session_state["faq_chat_history"].append({"role": "user", "content": final_prompt})
        with st.status(f"Thinking with `{st.session_state['gemini_model']}`...", expanded=True) as status_box:
            st.markdown('<div class="pipeline-shimmer"></div>', unsafe_allow_html=True)
            st.write("1. Checking prompt-injection guard...")
            st.write(f"2. Grounding strictly on `{bound_label}` via `{st.session_state['gemini_model']}`...")
            faq_agent = CampusFAQAgent(
                doc_paths=active_doc_paths,
                mode="live",
                api_key=st.session_state["gemini_api_key"],
                model=st.session_state["gemini_model"],
            )
            f_out = faq_agent.ask(final_prompt)
            status_box.update(
                label=f"{'Refused safely' if f_out.refused else 'Reply ready'} in {f_out.trace.get('total_duration_ms', 0):.0f} ms",
                state="complete" if f_out.success else "error",
                expanded=False,
            )

        st.session_state["faq_chat_history"].append(
            {
                "role": "assistant",
                "content": f_out.answer if f_out.success else f"Error: {f_out.error_message}",
                "refused": f_out.refused,
                "refusal_stage": f_out.refusal_stage,
                "top_score": f_out.top_score,
                "citations": f_out.citations,
                "chunks": [c.model_dump(exclude={"text"}) for c in f_out.retrieved_chunks],
                "trace": f_out.trace,
            }
        )
        st.rerun()

    # Optional subtle trace inspector below the chat window for evaluators
    if st.session_state["faq_chat_history"]:
        last_bot = next((m for m in reversed(st.session_state["faq_chat_history"]) if m["role"] == "assistant"), None)
        if last_bot and (last_bot.get("chunks") or last_bot.get("trace")):
            _, tcol, _ = st.columns([0.8, 6.8, 0.8])
            with tcol:
                with st.expander("Inspect Last Reply Evidence & Token Trace", expanded=False):
                    if last_bot.get("chunks"):
                        st.dataframe(pd.DataFrame(last_bot["chunks"]), use_container_width=True, hide_index=True)
                    if last_bot.get("trace"):
                        st.json(last_bot["trace"])
