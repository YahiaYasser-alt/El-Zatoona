"""
Defense Bench — Oral Project Defense Simulator (Streamlit Frontend)

Connects to the FastAPI + ngrok backend on Kaggle (or runs in local preview mode
with static TM4C123GH6PM sample evaluations when no GPU server is attached).
"""

import html
import io
import uuid
from pathlib import Path
from typing import Dict, List, Optional

import requests
import streamlit as st

st.set_page_config(
    page_title="Defense Bench",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# DESIGN SYSTEM & CSS (Warm paper editorial workbench — zero default bloat)
# ==============================================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

:root {
  --bg: #F7F7F5;
  --surface: #FFFFFF;
  --surface-muted: #F2F2EE;
  --sidebar-bg: #F0F0EC;
  --ink: #18181B;
  --ink-secondary: #52525B;
  --ink-muted: #71717A;
  --border: #E2E2DD;
  --border-strong: #C9C9C2;
  --accent: #1E3A5F;
  --accent-hover: #162B47;
  --accent-soft: #ECF1F6;
  --good-ink: #166534;
  --good-bg: #F1F8F3;
  --good-border: #C4DFCA;
  --warn-ink: #92400E;
  --warn-bg: #FDF7EC;
  --warn-border: #E9D5B0;
  --bad-ink: #991B1B;
  --bad-bg: #FBF1F1;
  --bad-border: #E6C3C3;
  --sans: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --mono: 'IBM Plex Mono', 'Consolas', monospace;
}

/* Global reset & typography (preserve Streamlit Material icon ligatures) */
html, body, .stApp {
  font-family: var(--sans) !important;
  background-color: var(--bg) !important;
  color: var(--ink) !important;
  -webkit-font-smoothing: antialiased;
}
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] span,
span[translate="no"][class*="e1"],
span[class*="material-symbols"] {
  font-family: "Material Symbols Rounded", "Material Icons" !important;
  font-weight: normal !important;
  font-style: normal !important;
  letter-spacing: normal !important;
  text-transform: none !important;
  white-space: nowrap !important;
}

/* Remove Streamlit default chrome (Deploy button, footer, decoration bar) */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], .stAppDeployButton {
  display: none !important;
  visibility: hidden !important;
}
header[data-testid="stHeader"] {
  background: transparent !important;
  height: 2.2rem !important;
}

/* Keep main column disciplined and readable */
.block-container {
  max-width: 1040px !important;
  padding: 1.5rem 2.25rem 3.5rem 2.25rem !important;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
  background-color: var(--sidebar-bg) !important;
  border-right: 1px solid var(--border) !important;
  width: 292px !important;
}
section[data-testid="stSidebar"] > div:first-child {
  padding: 1.25rem 1.15rem 2rem 1.15rem !important;
}
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p {
  font-family: var(--sans) !important;
  color: var(--ink) !important;
}
section[data-testid="stSidebar"] .stCaption {
  color: var(--ink-muted) !important;
}

/* Form controls */
input[type="text"], input[type="password"], textarea {
  font-family: var(--sans) !important;
  font-size: 0.86rem !important;
  background: var(--surface) !important;
  color: var(--ink) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: 5px !important;
  box-shadow: none !important;
}
input[type="text"]:focus, input[type="password"]:focus, textarea:focus {
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 2px rgba(30, 58, 95, 0.12) !important;
}
textarea {
  line-height: 1.55 !important;
  padding: 0.7rem 0.8rem !important;
}
div[data-baseweb="select"] > div {
  background: var(--surface) !important;
  border: 1px solid var(--border-strong) !important;
  border-radius: 5px !important;
  font-size: 0.85rem !important;
}

/* Disabled inputs subtle */
input:disabled {
  background: #EAEAE5 !important;
  color: var(--ink-muted) !important;
  border-color: var(--border) !important;
}

/* Buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  font-family: var(--sans) !important;
  font-size: 0.83rem !important;
  font-weight: 500 !important;
  border-radius: 5px !important;
  padding: 0.44rem 0.9rem !important;
  border: 1px solid var(--border-strong) !important;
  background: var(--surface) !important;
  color: var(--ink) !important;
  box-shadow: none !important;
  transition: background-color 0.12s ease, border-color 0.12s ease, color 0.12s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  background: var(--surface-muted) !important;
  border-color: #9A9A91 !important;
}
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--accent) !important;
  border-color: var(--accent) !important;
  color: #FFFFFF !important;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  background: var(--accent-hover) !important;
  border-color: var(--accent-hover) !important;
  color: #FFFFFF !important;
}

/* File uploader crisp surface */
[data-testid="stFileUploader"] section {
  background: var(--surface) !important;
  border: 1px dashed var(--border-strong) !important;
  border-radius: 5px !important;
  padding: 0.7rem 0.7rem !important;
}
[data-testid="stFileUploader"] small {
  color: var(--ink-muted) !important;
  font-size: 0.72rem !important;
}
[data-testid="stFileUploader"] button {
  font-size: 0.78rem !important;
  padding: 0.28rem 0.65rem !important;
  background: var(--surface-muted) !important;
  color: var(--ink) !important;
  border: 1px solid var(--border) !important;
}
[data-testid="stFileUploaderDropzoneInstructions"] span[data-testid="stIconMaterial"] {
  display: none !important;
}

/* Tabs — quiet underline bar */
[data-baseweb="tab-list"] {
  gap: 1.5rem !important;
  border-bottom: 1px solid var(--border) !important;
  padding-bottom: 0 !important;
  margin-bottom: 1.25rem !important;
}
[data-baseweb="tab"] {
  font-family: var(--sans) !important;
  font-size: 0.87rem !important;
  font-weight: 500 !important;
  color: var(--ink-muted) !important;
  padding: 0.5rem 0.1rem 0.65rem 0.1rem !important;
  background: transparent !important;
  border-bottom: 2px solid transparent !important;
  margin-bottom: -1px !important;
}
[data-baseweb="tab"][aria-selected="true"] {
  color: var(--ink) !important;
  font-weight: 600 !important;
  border-bottom: 2px solid var(--accent) !important;
}
[data-baseweb="tab-highlight"] {
  background-color: var(--accent) !important;
  height: 2px !important;
}
[data-baseweb="tab-border"] {
  display: none !important;
}

/* Expanders */
div[data-testid="stExpander"] {
  border: 1px solid var(--border) !important;
  border-radius: 5px !important;
  background: var(--surface) !important;
  box-shadow: none !important;
}
div[data-testid="stExpander"] summary {
  font-size: 0.82rem !important;
  font-weight: 500 !important;
  color: var(--ink-secondary) !important;
  padding: 0.55rem 0.8rem !important;
}
div[data-testid="stExpander"] summary:hover {
  color: var(--ink) !important;
}

/* Forms clean borderless wrapper */
div[data-testid="stForm"] {
  border: none !important;
  padding: 0 !important;
  background: transparent !important;
}

/* Radio & checkboxes */
[data-testid="stRadio"] > div {
  gap: 0.35rem !important;
}
[data-testid="stRadio"] label p,
[data-testid="stCheckbox"] label p,
[data-testid="stToggle"] label p {
  font-size: 0.83rem !important;
  color: var(--ink) !important;
}
[data-testid="stWidgetLabel"] p {
  font-size: 0.78rem !important;
  font-weight: 500 !important;
  color: var(--ink-secondary) !important;
  margin-bottom: 0.15rem !important;
}

/* Dividers */
hr {
  border: none !important;
  border-top: 1px solid var(--border) !important;
  margin: 0.9rem 0 !important;
}

/* Alerts muted */
[data-testid="stAlert"] {
  font-size: 0.82rem !important;
  border-radius: 5px !important;
  border: 1px solid var(--border) !important;
  background: var(--surface) !important;
  color: var(--ink-secondary) !important;
  padding: 0.55rem 0.8rem !important;
}

/* Custom components */
.sb-brand {
  padding-bottom: 0.9rem;
  border-bottom: 1px solid var(--border);
  margin-bottom: 1rem;
}
.sb-brand-name {
  font-size: 0.98rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ink);
  line-height: 1.2;
}
.sb-brand-meta {
  font-family: var(--mono);
  font-size: 0.68rem;
  color: var(--ink-muted);
  margin-top: 3px;
  letter-spacing: 0.02em;
}
.sb-section {
  font-family: var(--mono);
  font-size: 0.66rem;
  font-weight: 600;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ink-muted);
  margin: 0.95rem 0 0.45rem 0;
}
.sb-status {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 0.76rem;
  color: var(--ink-secondary);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 0.42rem 0.6rem;
  margin: 0.4rem 0 0.6rem 0;
}
.sb-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  flex-shrink: 0;
}
.dot-preview { background: #B45309; }
.dot-live { background: #15803D; }
.dot-idle { background: #A1A1AA; }

/* Page header */
.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  margin-bottom: 1rem;
}
.app-title {
  font-size: 1.55rem !important;
  font-weight: 700 !important;
  letter-spacing: -0.028em !important;
  color: var(--ink) !important;
  margin: 0 !important;
  padding: 0 !important;
  line-height: 1.15 !important;
}
.app-subtitle {
  font-size: 0.88rem;
  color: var(--ink-secondary);
  margin: 0.3rem 0 0 0;
}
.mode-pill {
  font-family: var(--mono);
  font-size: 0.7rem;
  font-weight: 500;
  color: var(--ink-secondary);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 0.28rem 0.58rem;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

/* Status strip */
.stat-strip {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  margin-bottom: 1.15rem;
  overflow: hidden;
}
.stat-cell {
  padding: 0.68rem 0.95rem;
  border-right: 1px solid var(--border);
}
.stat-cell:last-child {
  border-right: none;
}
.stat-label {
  font-family: var(--mono);
  font-size: 0.65rem;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--ink-muted);
}
.stat-value {
  font-family: var(--sans);
  font-size: 1.18rem;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--ink);
  margin-top: 2px;
  letter-spacing: -0.02em;
}
.stat-value.mono {
  font-family: var(--mono);
  font-size: 0.96rem;
  font-weight: 500;
  padding-top: 3px;
}

/* Subtle context notice */
.notice-bar {
  font-size: 0.79rem;
  color: var(--warn-ink);
  background: var(--warn-bg);
  border: 1px solid var(--warn-border);
  border-radius: 5px;
  padding: 0.48rem 0.78rem;
  margin-bottom: 1rem;
}

/* Question card */
.q-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-top: 2.5px solid var(--accent);
  border-radius: 6px;
  padding: 1.15rem 1.3rem 1.1rem 1.3rem;
  margin: 0.6rem 0 0.85rem 0;
}
.q-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.65rem;
}
.q-index {
  font-family: var(--mono);
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--accent);
  background: var(--accent-soft);
  padding: 0.14rem 0.45rem;
  border-radius: 3px;
  letter-spacing: 0.03em;
}
.q-tag {
  font-family: var(--mono);
  font-size: 0.69rem;
  color: var(--ink-secondary);
  background: var(--surface-muted);
  border: 1px solid var(--border);
  padding: 0.12rem 0.42rem;
  border-radius: 3px;
}
.q-cite {
  font-family: var(--mono);
  font-size: 0.69rem;
  color: var(--ink-muted);
}
.q-text {
  font-size: 1.09rem;
  font-weight: 500;
  line-height: 1.5;
  color: var(--ink);
  letter-spacing: -0.01em;
  margin: 0;
}

/* Source code excerpt */
.src-block {
  font-family: var(--mono);
  font-size: 0.76rem;
  line-height: 1.55;
  color: #27272A;
  background: #F8F8F6;
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 0.65rem 0.8rem;
  white-space: pre-wrap;
  word-break: break-word;
  margin: 0;
}

/* Evaluation card */
.eval-header-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin: 1.15rem 0 0.55rem 0;
  padding-bottom: 0.35rem;
  border-bottom: 1px solid var(--border);
}
.eval-section-title {
  font-family: var(--mono);
  font-size: 0.71rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--ink-secondary);
}
.eval-delta {
  font-family: var(--mono);
  font-size: 0.73rem;
  color: var(--ink-muted);
}
.eval-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
  height: 100%;
}
.eval-card.accent {
  border-top: 2.5px solid var(--accent);
}
.eval-top {
  padding: 0.9rem 1.05rem 0.75rem 1.05rem;
  border-bottom: 1px solid var(--border);
}
.eval-model-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  margin-bottom: 0.5rem;
}
.eval-model-name {
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--ink);
}
.eval-model-sub {
  font-family: var(--mono);
  font-size: 0.67rem;
  color: var(--ink-muted);
}
.eval-score-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}
.score-num {
  font-size: 1.6rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.03em;
  line-height: 1;
}
.score-denom {
  font-size: 0.9rem;
  font-weight: 400;
  color: var(--ink-muted);
  margin-left: 2px;
}
.verdict-chip {
  font-family: var(--mono);
  font-size: 0.69rem;
  font-weight: 500;
  padding: 0.2rem 0.48rem;
  border-radius: 3px;
  border: 1px solid;
}
.tone-good { color: var(--good-ink); background: var(--good-bg); border-color: var(--good-border); }
.tone-warn { color: var(--warn-ink); background: var(--warn-bg); border-color: var(--warn-border); }
.tone-bad  { color: var(--bad-ink); background: var(--bad-bg); border-color: var(--bad-border); }
.bar-track {
  width: 100%;
  height: 4px;
  background: var(--surface-muted);
  border-radius: 2px;
  margin-top: 0.6rem;
  overflow: hidden;
}
.bar-fill-good { height: 100%; background: #166534; }
.bar-fill-warn { height: 100%; background: #B45309; }
.bar-fill-bad  { height: 100%; background: #991B1B; }

.eval-field {
  padding: 0.7rem 1.05rem;
  border-bottom: 1px solid var(--border);
}
.eval-field:last-child {
  border-bottom: none;
}
.eval-field.model-answer {
  background: #FAFBFD;
}
.field-label {
  font-family: var(--mono);
  font-size: 0.64rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--ink-muted);
  margin-bottom: 0.25rem;
}
.field-body {
  font-size: 0.855rem;
  line-height: 1.5;
  color: var(--ink);
  margin: 0;
}
.eval-foot {
  padding: 0.5rem 1.05rem;
  background: var(--surface-muted);
  font-family: var(--mono);
  font-size: 0.67rem;
  color: var(--ink-muted);
  border-top: 1px solid var(--border);
}

/* Empty state */
.empty-panel {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 2.3rem 1.5rem;
  text-align: center;
  margin-top: 0.5rem;
}
.empty-title {
  font-size: 0.96rem;
  font-weight: 600;
  color: var(--ink);
  margin: 0 0 0.3rem 0;
}
.empty-desc {
  font-size: 0.84rem;
  color: var(--ink-secondary);
  max-width: 440px;
  margin: 0 auto;
  line-height: 1.5;
}

/* Weak spots table */
.weak-table {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
  margin-bottom: 1.15rem;
}
.weak-row {
  display: grid;
  grid-template-columns: 1.6fr 2fr 90px;
  align-items: center;
  gap: 1rem;
  padding: 0.68rem 1rem;
  border-bottom: 1px solid var(--border);
}
.weak-row:last-child { border-bottom: none; }
.weak-row.head {
  background: var(--surface-muted);
  font-family: var(--mono);
  font-size: 0.65rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--ink-muted);
  padding: 0.48rem 1rem;
}
.weak-topic-name {
  font-size: 0.85rem;
  font-weight: 500;
  color: var(--ink);
}
.weak-count {
  font-family: var(--mono);
  font-size: 0.78rem;
  color: var(--ink-secondary);
  text-align: right;
  font-variant-numeric: tabular-nums;
}

/* Study sheet (printable paper handout) */
.paper-sheet {
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: 4px;
  padding: 2rem 2.25rem;
  margin-top: 0.8rem;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}
.paper-kicker {
  font-family: var(--mono);
  font-size: 0.67rem;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ink-muted);
}
.paper-title {
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--ink);
  margin: 0.2rem 0 0.7rem 0;
  padding-bottom: 0.65rem;
  border-bottom: 1.5px solid var(--ink);
}
.paper-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  font-family: var(--mono);
  font-size: 0.74rem;
  color: var(--ink-secondary);
  margin-bottom: 1.2rem;
}
.paper-item {
  border-top: 1px solid var(--border);
  padding: 0.9rem 0;
}
.paper-q-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 1rem;
  margin-bottom: 0.45rem;
}
.paper-q {
  font-size: 0.93rem;
  font-weight: 600;
  color: var(--ink);
  line-height: 1.4;
}
.paper-score {
  font-family: var(--mono);
  font-size: 0.73rem;
  font-weight: 600;
  white-space: nowrap;
  padding: 0.14rem 0.42rem;
  border-radius: 3px;
  border: 1px solid;
}
.paper-line {
  font-size: 0.84rem;
  line-height: 1.48;
  color: #27272A;
  margin: 0.28rem 0;
}
.paper-line b {
  font-family: var(--mono);
  font-size: 0.68rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-muted);
  margin-right: 0.4rem;
}
.history-row {
  padding: 0.15rem 0;
}
.history-field {
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--ink);
  margin: 0.35rem 0;
}
.history-label {
  font-family: var(--mono);
  font-size: 0.65rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.07em;
  color: var(--ink-muted);
  display: block;
  margin-bottom: 0.12rem;
}
</style>
""",
    unsafe_allow_html=True,
)


# ==============================================================================
# DATA & PREVIEW BANK (4 authentic TM4C123GH6PM oral-defense scenarios)
# ==============================================================================
SAMPLE_DOC_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_embedded_project.md"

DIFFICULTY_LABELS = {
    "Lenient": "Chill",
    "Strict": "Strict",
    "Panel": "Final Boss",
}

PREVIEW_QUESTIONS = [
    {
        "question": "Why did you wire the lamp relay in parallel with the manual wall switch, while the plug relay is wired in series with the live wire?",
        "context": "[CSE411s_Home_Appliances_Control.md lines 5-7]\n- Controls a 220 V lamp via a relay wired in parallel with the manual wall switch (so the wall switch keeps working even when the relay is OFF).\n- Controls a 220 V power plug via a relay wired in series with the live wire (zero power when OFF).",
        "citations": [{"source": "CSE411s_Home_Appliances_Control.md", "start_line": 5, "end_line": 7}],
        "targeted_weak_topic": None,
        "demo_eval_trained": {
            "score_out_of_10": 5,
            "verdict": "Partially Correct",
            "missing_concept": "You missed the functional requirement: parallel gives two live paths so the manual wall switch keeps working when the relay is OFF, while series cuts the live wire so the plug has zero power when disabled.",
            "ready_to_say_answer": "We put the lamp relay's COM/NO contacts in parallel across the manual switch so either path completes the circuit. For the power plug, we need full isolation when disabled, so we cut the live wire and placed the relay contacts in series.",
            "follow_up_question": "If the manual wall switch is already ON and the phone sends LAMP:0, does the lamp turn off?",
            "weak_topic": "Relay Wiring Topology",
        },
        "demo_eval_base": {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Good high-level answer. You could mention electrical safety and user convenience for additional completeness.",
            "ready_to_say_answer": "The lamp relay is wired in parallel to work alongside the manual switch, and the plug relay is in series to control power.",
            "follow_up_question": "What other components are used in your home automation system?",
            "weak_topic": "Relay Control",
        },
    },
    {
        "question": "Where does the constant 0x13 in SYSCTL_RCGCGPIO_R |= 0x13 come from, and what happens if you write to GPIO_PORTA_DIR_R immediately afterward without polling PRGPIO?",
        "context": "[CSE411s_Home_Appliances_Control.md lines 20, 33]\ninit_hardware(): Enables clocks for Ports A, B, E (RCGCGPIO |= 0x13), UART1, and ADC0. Waits on SYSCTL_PR* ready flags to avoid Bus Faults.\nSYSCTL_RCGCGPIO_R |= 0x13 -> binary 0001 0011 (Port A bit 0, Port B bit 1, Port E bit 4).",
        "citations": [{"source": "CSE411s_Home_Appliances_Control.md", "start_line": 33, "end_line": 34}],
        "targeted_weak_topic": "TM4C Register Bitmasks",
        "demo_eval_trained": {
            "score_out_of_10": 3,
            "verdict": "Needs Work",
            "missing_concept": "0x13 must be broken into binary (0001 0011): bit 0 = Port A (0x01), bit 1 = Port B (0x02), bit 4 = Port E (0x10). You also missed that skipping SYSCTL_PRGPIO_R triggers a Bus Fault exception before the peripheral clock stabilizes.",
            "ready_to_say_answer": "0x13 is 0001 0011 in binary, which enables clocks for Port A (bit 0), Port B (bit 1), and Port E (bit 4). Waiting on SYSCTL_PRGPIO_R ensures the clocks are ready; writing earlier causes a Bus Fault on the Cortex-M4.",
            "follow_up_question": "How would you verify during debugging that your MCU hit a Bus Fault rather than getting stuck in a polling loop?",
            "weak_topic": "TM4C Clock Gating",
        },
        "demo_eval_base": {
            "score_out_of_10": 7,
            "verdict": "Partially Correct",
            "missing_concept": "Right direction mentioning GPIO clock setup. Consider specifying the exact binary bit positions.",
            "ready_to_say_answer": "0x13 turns on the clocks for the ports needed by the project, and waiting ensures they initialize properly.",
            "follow_up_question": "Which ports are connected to your sensors?",
            "weak_topic": "GPIO Setup",
        },
    },
    {
        "question": "Walk through the calculation that gives UART1_IBRD_R = 104 and UART1_FBRD_R = 11 for the HC-05 at 9600 baud. Why is there a 16 in the denominator?",
        "context": "[CSE411s_Home_Appliances_Control.md line 34]\nUART1_IBRD_R = 104, UART1_FBRD_R = 11: At 16 MHz and 9600 baud, BRD = 16,000,000 / (16 * 9600) = 104.1667. Integer = 104, fractional = round(0.1667 * 64) = 11.",
        "citations": [{"source": "CSE411s_Home_Appliances_Control.md", "start_line": 34, "end_line": 35}],
        "targeted_weak_topic": None,
        "demo_eval_trained": {
            "score_out_of_10": 6,
            "verdict": "Partially Correct",
            "missing_concept": "You got the integer divider right, but the 16 in the denominator is the default 16x UART oversampling factor (not the 16 MHz system clock), and the fractional register uses round(0.1667 * 64) = 11.",
            "ready_to_say_answer": "BRD = 16,000,000 / (16 * 9600) = 104.1667, where the 16 is UART's default 16x oversampling mode. We store 104 in IBRD and scale the fraction by 64 (0.1667 * 64 = 10.67, rounded to 11) for FBRD.",
            "follow_up_question": "What happens to the actual baud rate if you enable the 80 MHz PLL without updating IBRD and FBRD?",
            "weak_topic": "UART Baud Rate Math",
        },
        "demo_eval_base": {
            "score_out_of_10": 8,
            "verdict": "Strong",
            "missing_concept": "Nice explanation of the baud rate registers. Adding the oversampling note would make it even stronger.",
            "ready_to_say_answer": "We divide the clock by 16 times the baud rate to get the integer and fractional parts for IBRD and FBRD.",
            "follow_up_question": "What baud rate does the HC-05 module use by default?",
            "weak_topic": "UART Configuration",
        },
    },
    {
        "question": "Why did you poll a 1 ms SysTick counter inside while(1) instead of calling Delay_ms(1000) for the temperature reading?",
        "context": "[CSE411s_Home_Appliances_Control.md lines 28, 36-38]\nmain(): Non-blocking while(1) loop polling UART1 RX and a 1 ms SysTick counter (RELOAD = 16000 - 1, CTRL = 0x05, poll bit 16 0x10000). Door check every 50 ms, temperature every 1000 ms.",
        "citations": [{"source": "CSE411s_Home_Appliances_Control.md", "start_line": 28, "end_line": 28}],
        "targeted_weak_topic": "Non-Blocking Timing",
        "demo_eval_trained": {
            "score_out_of_10": 4,
            "verdict": "Needs Work",
            "missing_concept": "The real issue is responsiveness, not timer accuracy. Delay_ms(1000) blocks the CPU for a full second, dropping or delaying Bluetooth commands and door transitions. Polling bit 16 keeps UART live while timing 50 ms and 1000 ms tasks.",
            "ready_to_say_answer": "A blocking Delay_ms(1000) freezes the loop for an entire second, so incoming UART1 commands and door changes get missed. Polling the 1 ms SysTick COUNT flag (bit 16) keeps the loop non-blocking so commands respond immediately while periodic reads still run on schedule.",
            "follow_up_question": "Why is NVIC_ST_RELOAD_R set to 16000 - 1 instead of 16000?",
            "weak_topic": "Non-Blocking Timing",
        },
        "demo_eval_base": {
            "score_out_of_10": 7,
            "verdict": "Partially Correct",
            "missing_concept": "Good point about SysTick being better for timing. You could also mention multitasking benefits.",
            "ready_to_say_answer": "SysTick is more reliable than Delay_ms and lets the loop handle temperature and door checks better.",
            "follow_up_question": "What clock frequency does the TM4C123 run on by default?",
            "weak_topic": "Timers",
        },
    },
]


# ==============================================================================
# API & UTILITY HELPERS
# ==============================================================================
def esc(val: object) -> str:
    return html.escape(str(val if val is not None else ""))


def auth_headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def extract_uploaded_text(uploaded_file) -> str:
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()
    if name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            return "\n\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as e:
            return f"[PDF extraction error: {e}]"
    return raw.decode("utf-8", errors="ignore")


def api_post(base_url: str, path: str, api_key: str, payload: dict, timeout: int = 120) -> dict:
    resp = requests.post(
        base_url.rstrip("/") + path,
        json=payload,
        headers=auth_headers(api_key),
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()


def api_get(base_url: str, path: str, timeout: int = 15) -> dict:
    resp = requests.get(base_url.rstrip("/") + path, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def score_tone(score: int) -> str:
    if score >= 8:
        return "good"
    if score >= 5:
        return "warn"
    return "bad"


def format_citations(citations: Optional[List[dict]]) -> str:
    if not citations:
        return ""
    return ", ".join(
        f"{c['source']}:{c['start_line']}-{c['end_line']}" for c in citations
    )


def build_eval_card_html(
    title: str,
    subtitle: str,
    ev: dict,
    citations: Optional[List[dict]] = None,
    accent: bool = False,
) -> str:
    score = int(ev.get("score_out_of_10", 0))
    tone = score_tone(score)
    pct = max(0, min(100, score * 10))
    accent_cls = " accent" if accent else ""
    cite_str = format_citations(citations)
    foot_html = (
        f'<div class="eval-foot">Topic: {esc(ev.get("weak_topic", "General"))}'
        + (f' &nbsp;&middot;&nbsp; Source: {esc(cite_str)}' if cite_str else "")
        + "</div>"
    )
    return f"""
<div class="eval-card{accent_cls}">
  <div class="eval-top">
    <div class="eval-model-row">
      <span class="eval-model-name">{esc(title)}</span>
      <span class="eval-model-sub">{esc(subtitle)}</span>
    </div>
    <div class="eval-score-row">
      <div class="score-num">{score}<span class="score-denom">/10</span></div>
      <span class="verdict-chip tone-{tone}">{esc(ev.get("verdict", "—"))}</span>
    </div>
    <div class="bar-track"><div class="bar-fill-{tone}" style="width:{pct}%;"></div></div>
  </div>
  <div class="eval-field">
    <div class="field-label">Gap identified</div>
    <p class="field-body">{esc(ev.get("missing_concept", ""))}</p>
  </div>
  <div class="eval-field model-answer">
    <div class="field-label">Recommended answer</div>
    <p class="field-body">{esc(ev.get("ready_to_say_answer", ""))}</p>
  </div>
  <div class="eval-field">
    <div class="field-label">Likely follow-up</div>
    <p class="field-body">{esc(ev.get("follow_up_question", ""))}</p>
  </div>
  {foot_html}
</div>
"""


def build_study_sheet_md(history: List[dict], weak_topics: Dict[str, int], avg_score) -> str:
    weak_sorted = sorted(weak_topics.items(), key=lambda x: x[1], reverse=True)
    lines = [
        "# Defense Bench — Post-Session Study Sheet",
        "",
        f"- Questions practiced: {len(history)}",
        f"- Average score: {avg_score} / 10",
        f"- Weak spots: {', '.join(f'{k} ({v}x)' for k, v in weak_sorted) if weak_sorted else 'None'}",
        "",
    ]
    for i, h in enumerate(history, start=1):
        ev = h["eval"]
        lines.extend([
            f"## Q{i}. {h['question']}",
            f"- Score: {ev['score_out_of_10']}/10 ({ev['verdict']})",
            f"- Topic: {ev['weak_topic']}",
            f"- Gap: {ev['missing_concept']}",
            f"- Model answer: {ev['ready_to_say_answer']}",
            f"- Follow-up: {ev['follow_up_question']}",
            "",
        ])
    return "\n".join(lines)


def build_study_sheet_html(history: List[dict], weak_topics: Dict[str, int], avg_score, session_id: str) -> str:
    weak_sorted = sorted(weak_topics.items(), key=lambda x: x[1], reverse=True)
    weak_str = ", ".join(f"{k} ({v}x)" for k, v in weak_sorted) if weak_sorted else "None flagged"
    items_html = []
    for i, h in enumerate(history, start=1):
        ev = h["eval"]
        s = int(ev.get("score_out_of_10", 0))
        tone = score_tone(s)
        items_html.append(
            f"""
<div class="paper-item">
  <div class="paper-q-head">
    <div class="paper-q">Q{i}. {esc(h['question'])}</div>
    <span class="paper-score tone-{tone}">{s}/10 &middot; {esc(ev.get('verdict', '—'))}</span>
  </div>
  <p class="paper-line"><b>Topic</b>{esc(ev.get('weak_topic', 'General'))}</p>
  <p class="paper-line"><b>Your answer</b>{esc(h.get('student_answer', ''))}</p>
  <p class="paper-line"><b>Gap</b>{esc(ev.get('missing_concept', ''))}</p>
  <p class="paper-line"><b>Say instead</b>{esc(ev.get('ready_to_say_answer', ''))}</p>
</div>
"""
        )
    return f"""
<div class="paper-sheet">
  <div class="paper-kicker">Defense Bench &middot; Session {esc(session_id)}</div>
  <div class="paper-title">Post-Session Oral Defense Review</div>
  <div class="paper-stats">
    <span>PRACTICED: {len(history)}</span>
    <span>MEAN SCORE: {esc(avg_score)} / 10</span>
    <span>WEAK TOPICS: {esc(weak_str)}</span>
  </div>
  {''.join(items_html)}
</div>
"""


# ==============================================================================
# SESSION STATE
# ==============================================================================
defaults = {
    "session_id": str(uuid.uuid4())[:8],
    "current_q": None,
    "history": [],
    "weak_topics": {},
    "last_result": None,
    "compare_result": None,
    "demo_idx": 0,
    "study_sheet_ready": False,
    "study_sheet_md": None,
    "conn_status": "idle",       # idle | ok | err
    "conn_detail": "Not connected",
    "adapter_loaded": False,
    "indexed_label": "No files indexed",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
<div class="sb-brand">
  <div class="sb-brand-name">Defense Bench</div>
  <div class="sb-brand-meta">oral-defense simulator &middot; v1.0</div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="sb-section">Connection</div>', unsafe_allow_html=True)
    offline_mode = st.toggle(
        "Local preview mode",
        value=True,
        help="Use static TM4C123 sample evaluations when no Kaggle server is running.",
    )

    base_url = st.text_input(
        "Backend URL",
        value="",
        placeholder="https://xxxx.ngrok-free.dev",
        disabled=offline_mode,
    )
    api_key = st.text_input(
        "Bearer token",
        value="el-zatoona-secret-key",
        type="password",
        disabled=offline_mode,
    )

    if offline_mode:
        st.markdown(
            '<div class="sb-status"><span class="sb-dot dot-preview"></span>'
            '<span>Preview mode &middot; static sample data</span></div>',
            unsafe_allow_html=True,
        )
    else:
        dot_cls = "dot-live" if st.session_state.conn_status == "ok" else "dot-idle"
        st.markdown(
            f'<div class="sb-status"><span class="sb-dot {dot_cls}"></span>'
            f'<span>{esc(st.session_state.conn_detail)}</span></div>',
            unsafe_allow_html=True,
        )
        if st.button("Test endpoint", use_container_width=True):
            if not base_url.strip():
                st.session_state.conn_status = "err"
                st.session_state.conn_detail = "Enter backend URL first"
            else:
                try:
                    info = api_get(base_url, "/health")
                    st.session_state.conn_status = "ok"
                    st.session_state.adapter_loaded = bool(info.get("adapter_loaded"))
                    adapter_note = "adapter loaded" if st.session_state.adapter_loaded else "base only"
                    st.session_state.conn_detail = f"Connected ({adapter_note})"
                except Exception:
                    st.session_state.conn_status = "err"
                    st.session_state.conn_detail = "Endpoint unreachable"
            st.rerun()

    st.markdown('<div class="sb-section">Grading</div>', unsafe_allow_html=True)
    diff_choice = st.radio(
        "Examiner strictness",
        options=list(DIFFICULTY_LABELS.keys()),
        index=1,
        horizontal=True,
    )
    difficulty = DIFFICULTY_LABELS[diff_choice]

    use_trained_ta = st.toggle(
        "Use QLoRA adapter",
        value=True,
        help="Disable to grade using the untrained base model.",
    )
    compare_side_by_side = st.checkbox(
        "Compare base vs. adapter",
        value=True,
        help="Run both models on the same answer side by side.",
    )

    st.markdown('<div class="sb-section">Project Context</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Source files or PDF slides",
        type=["py", "c", "h", "cpp", "java", "md", "txt", "pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    c_idx, c_sample = st.columns(2)
    with c_idx:
        if st.button("Index files", use_container_width=True):
            if not uploaded_files:
                st.caption("Select a file above first.")
            elif offline_mode:
                st.session_state.indexed_label = f"{len(uploaded_files)} file(s) staged (preview)"
                st.rerun()
            else:
                try:
                    docs = [
                        {"filename": f.name, "content": extract_uploaded_text(f)}
                        for f in uploaded_files
                    ]
                    res = api_post(
                        base_url,
                        "/ingest",
                        api_key,
                        {"session_id": st.session_state.session_id, "files": docs, "clear_existing": True},
                    )
                    st.session_state.indexed_label = f"{len(docs)} file(s) · {res['total_chunks']} chunks"
                    st.rerun()
                except Exception as e:
                    st.caption(f"Upload failed: {e}")

    with c_sample:
        if st.button("Load sample", use_container_width=True, help="Load CSE411s TM4C123GH6PM demo project"):
            if offline_mode:
                st.session_state.demo_idx = 0
                st.session_state.indexed_label = "CSE411s TM4C123 sample"
                st.rerun()
            elif SAMPLE_DOC_PATH.exists():
                try:
                    content = SAMPLE_DOC_PATH.read_text(encoding="utf-8")
                    res = api_post(
                        base_url,
                        "/ingest",
                        api_key,
                        {
                            "session_id": st.session_state.session_id,
                            "files": [{"filename": "CSE411s_Home_Appliances_Control.md", "content": content}],
                            "clear_existing": True,
                        },
                    )
                    st.session_state.indexed_label = f"TM4C123 · {res['total_chunks']} chunks"
                    st.rerun()
                except Exception as e:
                    st.caption(f"Failed: {e}")

    st.caption(f"Context: {st.session_state.indexed_label}")
    st.markdown("---")
    if st.button("Reset session", use_container_width=True):
        if not offline_mode and base_url.strip():
            try:
                api_post(base_url, "/reset", api_key, {"session_id": st.session_state.session_id})
            except Exception:
                pass
        st.session_state.current_q = None
        st.session_state.history = []
        st.session_state.weak_topics = {}
        st.session_state.last_result = None
        st.session_state.compare_result = None
        st.session_state.study_sheet_ready = False
        st.session_state.study_sheet_md = None
        st.session_state.demo_idx = 0
        st.rerun()


# ==============================================================================
# MAIN WORKSPACE
# ==============================================================================
answered = len(st.session_state.history)
avg_num = (
    round(sum(h["eval"]["score_out_of_10"] for h in st.session_state.history) / answered, 1)
    if answered
    else None
)
avg_str = f"{avg_num:.1f} / 10" if avg_num is not None else "—"

if offline_mode:
    pill_html = '<span class="mode-pill"><span class="sb-dot dot-preview"></span>PREVIEW &middot; LOCAL</span>'
elif st.session_state.conn_status == "ok":
    lbl = "LIVE &middot; ADAPTER" if (use_trained_ta and st.session_state.adapter_loaded) else "LIVE &middot; BASE MODEL"
    pill_html = f'<span class="mode-pill"><span class="sb-dot dot-live"></span>{lbl}</span>'
else:
    pill_html = '<span class="mode-pill"><span class="sb-dot dot-idle"></span>LIVE &middot; DISCONNECTED</span>'

st.markdown(
    f"""
<div class="app-header">
  <div>
    <h1 class="app-title">Defense Bench</h1>
    <p class="app-subtitle">Practice oral project defenses grounded in your own source files and lab notes.</p>
  </div>
  {pill_html}
</div>
<div class="stat-strip">
  <div class="stat-cell">
    <div class="stat-label">Session</div>
    <div class="stat-value mono">{esc(st.session_state.session_id)}</div>
  </div>
  <div class="stat-cell">
    <div class="stat-label">Answered</div>
    <div class="stat-value">{answered}</div>
  </div>
  <div class="stat-cell">
    <div class="stat-label">Mean score</div>
    <div class="stat-value">{avg_str}</div>
  </div>
  <div class="stat-cell">
    <div class="stat-label">Weak topics</div>
    <div class="stat-value">{len(st.session_state.weak_topics)}</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

if offline_mode:
    st.markdown(
        '<div class="notice-bar">'
        'Local preview is active using pre-recorded CSE411s (TM4C123GH6PM) sample evaluations. '
        'Switch it off in the sidebar and enter your Kaggle ngrok URL to run live inference.'
        '</div>',
        unsafe_allow_html=True,
    )

review_label = f"Review ({answered})" if answered else "Review"
tab_practice, tab_review, tab_sheet = st.tabs(["Practice", review_label, "Study sheet"])


# ------------------------------------------------------------------------------
# TAB 1: PRACTICE
# ------------------------------------------------------------------------------
with tab_practice:
    col_hint, col_btn = st.columns([3.4, 1.1], vertical_alignment="bottom")
    with col_hint:
        topic_hint = st.text_input(
            "Topic focus (optional)",
            placeholder="e.g. UART baud rate, relay wiring, SysTick",
        )
    with col_btn:
        ask_clicked = st.button("Ask question", type="primary", use_container_width=True)

    if ask_clicked:
        st.session_state.last_result = None
        st.session_state.compare_result = None
        if offline_mode:
            item = PREVIEW_QUESTIONS[st.session_state.demo_idx % len(PREVIEW_QUESTIONS)]
            st.session_state.demo_idx += 1
            st.session_state.current_q = item
            if st.session_state.indexed_label == "No files indexed":
                st.session_state.indexed_label = "CSE411s TM4C123 sample"
        else:
            if not base_url.strip():
                st.warning("Enter your Kaggle backend URL in the sidebar, or turn on Local preview mode.")
            else:
                with st.spinner("Retrieving project context and drafting question..."):
                    try:
                        res = api_post(
                            base_url,
                            "/ask",
                            api_key,
                            {
                                "session_id": st.session_state.session_id,
                                "difficulty": difficulty,
                                "topic_hint": topic_hint.strip() or None,
                                "use_trained_ta": use_trained_ta,
                            },
                        )
                        st.session_state.current_q = res
                    except Exception as e:
                        st.error(f"Could not generate question: {e}")

    cur = st.session_state.current_q
    if cur:
        q_num = answered + (0 if st.session_state.last_result else 1)
        cite_str = format_citations(cur.get("citations"))
        weak_note = (
            f'<span class="q-tag">Follow-up on: {esc(cur["targeted_weak_topic"])}</span>'
            if cur.get("targeted_weak_topic")
            else ""
        )
        cite_html = f'<span class="q-cite">{esc(cite_str)}</span>' if cite_str else ""

        st.markdown(
            (
                f'<div class="q-card">'
                f'<div class="q-meta">'
                f'<span class="q-index">Q{q_num:02d}</span>'
                f'<span class="q-tag">{esc(diff_choice.upper())}</span>'
                f'{weak_note}'
                f'{cite_html}'
                f'</div>'
                f'<p class="q-text">{esc(cur["question"])}</p>'
                f'</div>'
            ),
            unsafe_allow_html=True,
        )

        with st.expander("Inspect retrieved source excerpt"):
            st.markdown(f'<pre class="src-block">{esc(cur.get("context", ""))}</pre>', unsafe_allow_html=True)

        with st.form("answer_form"):
            student_answer = st.text_area(
                "Your answer",
                height=112,
                placeholder="Write the explanation you would give out loud to the examiner — include numbers, registers, or trade-offs.",
            )
            c_sub, c_spacer = st.columns([1.15, 3.35])
            with c_sub:
                submit = st.form_submit_button("Submit answer", type="primary", use_container_width=True)

        if submit:
            if not student_answer.strip():
                st.warning("Write an answer before submitting.")
            elif offline_mode:
                low_ans = student_answer.lower().strip()
                no_ans = any(p in low_ans for p in ("i don't know", "i dont know", "idk", "no idea", "dunno", "forgot", "no clue")) or len(low_ans.split()) < 3
                if no_ans:
                    zero_ev = {
                        "score_out_of_10": 0,
                        "verdict": "No Answer",
                        "missing_concept": "No technical answer was given — saying you don't know scores 0/10 in an oral defense.",
                        "ready_to_say_answer": cur["demo_eval_trained"]["ready_to_say_answer"],
                        "follow_up_question": cur["demo_eval_trained"]["follow_up_question"],
                        "weak_topic": cur["demo_eval_trained"]["weak_topic"],
                    }
                    ev_trained = zero_ev
                    ev_base = zero_ev
                else:
                    ev_trained = cur["demo_eval_trained"]
                    ev_base = cur["demo_eval_base"]
                chosen = ev_trained if use_trained_ta else ev_base
                st.session_state.last_result = {
                    "evaluation": chosen,
                    "citations": cur.get("citations", []),
                    "mode": "trained_ta" if use_trained_ta else "base_model",
                }
                if compare_side_by_side:
                    st.session_state.compare_result = {"base": ev_base, "trained": ev_trained}
                st.session_state.history.append({
                    "question": cur["question"],
                    "student_answer": student_answer.strip(),
                    "eval": chosen,
                })
                if chosen["score_out_of_10"] <= 7:
                    wt = chosen["weak_topic"]
                    st.session_state.weak_topics[wt] = st.session_state.weak_topics.get(wt, 0) + 1
                st.rerun()
            else:
                with st.spinner("Evaluating response..."):
                    try:
                        if compare_side_by_side:
                            res_base = api_post(
                                base_url,
                                "/evaluate",
                                api_key,
                                {
                                    "session_id": st.session_state.session_id,
                                    "difficulty": difficulty,
                                    "question": cur["question"],
                                    "student_answer": student_answer.strip(),
                                    "context": cur.get("context", ""),
                                    "use_trained_ta": False,
                                },
                            )
                            res_trained = api_post(
                                base_url,
                                "/evaluate",
                                api_key,
                                {
                                    "session_id": st.session_state.session_id,
                                    "difficulty": difficulty,
                                    "question": cur["question"],
                                    "student_answer": student_answer.strip(),
                                    "context": cur.get("context", ""),
                                    "use_trained_ta": True,
                                },
                            )
                            st.session_state.compare_result = {
                                "base": res_base["evaluation"],
                                "trained": res_trained["evaluation"],
                            }
                            st.session_state.last_result = res_trained
                            st.session_state.weak_topics = res_trained.get("weak_topics", {})
                            st.session_state.history.append({
                                "question": cur["question"],
                                "student_answer": student_answer.strip(),
                                "eval": res_trained["evaluation"],
                            })
                        else:
                            res = api_post(
                                base_url,
                                "/evaluate",
                                api_key,
                                {
                                    "session_id": st.session_state.session_id,
                                    "difficulty": difficulty,
                                    "question": cur["question"],
                                    "student_answer": student_answer.strip(),
                                    "context": cur.get("context", ""),
                                    "use_trained_ta": use_trained_ta,
                                },
                            )
                            st.session_state.last_result = res
                            st.session_state.compare_result = None
                            st.session_state.weak_topics = res.get("weak_topics", st.session_state.weak_topics)
                            st.session_state.history.append({
                                "question": cur["question"],
                                "student_answer": student_answer.strip(),
                                "eval": res["evaluation"],
                            })
                        st.rerun()
                    except Exception as e:
                        st.error(f"Evaluation failed: {e}")

        # Evaluation output
        if st.session_state.compare_result:
            ev_b = st.session_state.compare_result["base"]
            ev_t = st.session_state.compare_result["trained"]
            delta = int(ev_t.get("score_out_of_10", 0)) - int(ev_b.get("score_out_of_10", 0))
            delta_txt = (
                f"Delta: {delta:+d} pts (adapter graded more strictly)"
                if delta < 0
                else (f"Delta: {delta:+d} pts" if delta > 0 else "Delta: 0 pts")
            )
            st.markdown(
                f"""
<div class="eval-header-row">
  <span class="eval-section-title">Evaluation comparison</span>
  <span class="eval-delta">{delta_txt}</span>
</div>
""",
                unsafe_allow_html=True,
            )
            col_b, col_t = st.columns(2, gap="medium")
            with col_b:
                st.markdown(
                    build_eval_card_html("Base model", "Qwen2.5-7B 4-bit", ev_b, accent=False),
                    unsafe_allow_html=True,
                )
            with col_t:
                st.markdown(
                    build_eval_card_html(
                        "Fine-tuned examiner",
                        "Qwen2.5-7B + QLoRA",
                        ev_t,
                        citations=cur.get("citations"),
                        accent=True,
                    ),
                    unsafe_allow_html=True,
                )
        elif st.session_state.last_result:
            is_trained = st.session_state.last_result.get("mode") == "trained_ta"
            st.markdown(
                """
<div class="eval-header-row">
  <span class="eval-section-title">Evaluation</span>
</div>
""",
                unsafe_allow_html=True,
            )
            st.markdown(
                build_eval_card_html(
                    "Fine-tuned examiner" if is_trained else "Base model",
                    "Qwen2.5-7B + QLoRA" if is_trained else "Qwen2.5-7B 4-bit",
                    st.session_state.last_result["evaluation"],
                    citations=cur.get("citations"),
                    accent=is_trained,
                ),
                unsafe_allow_html=True,
            )
    else:
        st.markdown(
            """
<div class="empty-panel">
  <p class="empty-title">No active question</p>
  <p class="empty-desc">
    Click <strong>Ask question</strong> to pull a grounded prompt from the loaded project files.
    Missed topics (7/10 or below) are logged automatically and revisited on follow-up turns.
  </p>
</div>
""",
            unsafe_allow_html=True,
        )


# ------------------------------------------------------------------------------
# TAB 2: REVIEW & WEAK SPOTS
# ------------------------------------------------------------------------------
with tab_review:
    if not st.session_state.weak_topics and not st.session_state.history:
        st.markdown(
            """
<div class="empty-panel">
  <p class="empty-title">Nothing recorded yet</p>
  <p class="empty-desc">
    Submit answers in the Practice tab to populate your weak-topic breakdown and question transcript.
  </p>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        if st.session_state.weak_topics:
            max_miss = max(st.session_state.weak_topics.values())
            rows_html = [
                '<div class="weak-row head"><div>Topic</div><div>Relative frequency</div><div style="text-align:right;">Misses</div></div>'
            ]
            for topic, count in sorted(st.session_state.weak_topics.items(), key=lambda x: x[1], reverse=True):
                pct = max(12, int(round(100 * count / max_miss)))
                rows_html.append(
                    f'<div class="weak-row">'
                    f'<div class="weak-topic-name">{esc(topic)}</div>'
                    f'<div class="bar-track" style="margin:0;"><div class="bar-fill-bad" style="width:{pct}%;"></div></div>'
                    f'<div class="weak-count">{count}</div>'
                    f'</div>'
                )
            st.markdown(
                '<div class="eval-section-title" style="margin-bottom:0.45rem;">Weak topics (score &le; 7/10)</div>'
                f'<div class="weak-table">{"".join(rows_html)}</div>',
                unsafe_allow_html=True,
            )

        if st.session_state.history:
            st.markdown(
                '<div class="eval-section-title" style="margin:0.8rem 0 0.45rem 0;">Session transcript</div>',
                unsafe_allow_html=True,
            )
            for i, h in enumerate(st.session_state.history, start=1):
                ev = h["eval"]
                header = f"Q{i:02d}  —  {ev['score_out_of_10']}/10 ({ev['verdict']})  ·  {h['question']}"
                with st.expander(header):
                    st.markdown(
                        f"""
<div class="history-row">
  <div class="history-field"><span class="history-label">Your answer</span>{esc(h['student_answer'])}</div>
  <div class="history-field"><span class="history-label">Gap identified</span>{esc(ev['missing_concept'])}</div>
  <div class="history-field"><span class="history-label">Recommended answer</span>{esc(ev['ready_to_say_answer'])}</div>
</div>
""",
                        unsafe_allow_html=True,
                    )


# ------------------------------------------------------------------------------
# TAB 3: STUDY SHEET
# ------------------------------------------------------------------------------
with tab_sheet:
    c_gen, c_dl, c_sp = st.columns([1.55, 1.35, 2.1])
    with c_gen:
        gen_clicked = st.button("Generate study sheet", type="primary", use_container_width=True)

    if gen_clicked:
        if not st.session_state.history:
            st.info("Answer at least one question in Practice before generating a study sheet.")
        elif offline_mode:
            st.session_state.study_sheet_md = build_study_sheet_md(
                st.session_state.history,
                st.session_state.weak_topics,
                avg_num if avg_num is not None else "—",
            )
            st.session_state.study_sheet_ready = True
        else:
            try:
                res = api_post(
                    base_url,
                    "/zatoona",
                    api_key,
                    {"session_id": st.session_state.session_id},
                )
                st.session_state.study_sheet_md = res["summary_markdown"]
                st.session_state.study_sheet_ready = True
            except Exception as e:
                st.error(f"Could not generate study sheet: {e}")

    if st.session_state.study_sheet_ready and st.session_state.study_sheet_md:
        with c_dl:
            st.download_button(
                "Download .md",
                data=st.session_state.study_sheet_md,
                file_name=f"defense_review_{st.session_state.session_id}.md",
                mime="text/markdown",
                use_container_width=True,
            )

        if st.session_state.history:
            st.markdown(
                build_study_sheet_html(
                    st.session_state.history,
                    st.session_state.weak_topics,
                    avg_num if avg_num is not None else "—",
                    st.session_state.session_id,
                ),
                unsafe_allow_html=True,
            )
        else:
            st.markdown(st.session_state.study_sheet_md)
    else:
        st.markdown(
            """
<div class="empty-panel">
  <p class="empty-title">No study sheet generated yet</p>
  <p class="empty-desc">
    Complete a few practice questions, then generate a clean post-session handout with your
    missed topics, original answers, and suggested phrasing.
  </p>
</div>
""",
            unsafe_allow_html=True,
        )
