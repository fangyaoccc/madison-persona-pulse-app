import json
import time
from datetime import datetime
from typing import Dict, Any, List

import streamlit as st

from madison_client import call_madison_agent

APP_TITLE = "Persona Pulse"
APP_TAGLINE = "Make emotional strategy actionable — without technical prompts."

# -----------------------------
# Helpers
# -----------------------------
def init_state() -> None:
    if "history" not in st.session_state:
        st.session_state.history = []  # type: List[Dict[str, Any]]
    if "last_result" not in st.session_state:
        st.session_state.last_result = ""
    if "last_inputs" not in st.session_state:
        st.session_state.last_inputs = {}

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def add_to_history(inputs: Dict[str, Any], result: str) -> None:
    st.session_state.history.insert(
        0,
        {
            "timestamp": now_str(),
            "inputs": inputs,
            "result": result,
        },
    )

def export_payload() -> bytes:
    payload = {
        "app": APP_TITLE,
        "exported_at": now_str(),
        "last_inputs": st.session_state.get("last_inputs", {}),
        "last_result": st.session_state.get("last_result", ""),
        "history": st.session_state.get("history", []),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")

def parse_uploaded_brief(uploaded_file) -> Dict[str, str]:
    """
    Accepts a .txt file (simple brand brief) and tries to extract fields.
    Format suggestion:
      Goal: ...
      Audience: ...
      Tone: ...
      Challenge: ...
    """
    text = uploaded_file.read().decode("utf-8", errors="ignore")
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    data = {"goal": "", "audience": "", "tone": "", "challenge": ""}

    for ln in lines:
        lower = ln.lower()
        if lower.startswith("goal:"):
            data["goal"] = ln.split(":", 1)[1].strip()
        elif lower.startswith("audience:"):
            data["audience"] = ln.split(":", 1)[1].strip()
        elif lower.startswith("tone:"):
            data["tone"] = ln.split(":", 1)[1].strip()
        elif lower.startswith("challenge:"):
            data["challenge"] = ln.split(":", 1)[1].strip()

    # If nothing matched, treat full text as challenge.
    if not any(data.values()):
        data["challenge"] = text.strip()

    return data

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title=f"{APP_TITLE} | Streamlit App",
    page_icon="🧠",
    layout="wide",
)

init_state()

# -----------------------------
# Header
# -----------------------------
st.title(f"🧠 {APP_TITLE}")
st.caption(APP_TAGLINE)

# -----------------------------
# Sidebar - Product-like controls
# -----------------------------
with st.sidebar:
    st.header("Settings")
    mode = st.selectbox(
        "Mode",
        ["Quick Insight", "Deep Strategy"],
        help="Quick Insight = faster output. Deep Strategy = more structured guidance.",
    )

    tone = st.selectbox(
        "Desired Tone",
        ["Supportive", "Strategic", "Confident", "Playful", "Minimal"],
        index=1,
    )

    st.divider()
    st.subheader("Import Brand Brief")
    uploaded = st.file_uploader("Upload a .txt brief", type=["txt"])
    imported = None
    if uploaded is not None:
        imported = parse_uploaded_brief(uploaded)
        st.success("Brief imported. You can review/edit on the main form.")

    st.divider()
    st.subheader("History & Export")
    if st.button("Clear history", use_container_width=True):
        st.session_state.history = []
        st.toast("History cleared.", icon="🧹")

    st.download_button(
        "Download JSON export",
        data=export_payload(),
        file_name=f"persona_pulse_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json",
        use_container_width=True,
    )

# -----------------------------
# Main - Tabs
# -----------------------------
tab_run, tab_history, tab_about = st.tabs(["Run", "History", "About"])

with tab_run:
    col_left, col_right = st.columns([1.1, 0.9], gap="large")

    with col_left:
        st.subheader("Inputs")

        # Prefill from imported brief if exists
        default_goal = (imported or {}).get("goal", "")
        default_audience = (imported or {}).get("audience", "")
        default_tone = (imported or {}).get("tone", "")
        default_challenge = (imported or {}).get("challenge", "")

        goal = st.text_input(
            "Goal",
            value=default_goal,
            placeholder="e.g., improve brand trust, clarify positioning, write a launch message",
        )

        audience = st.text_input(
            "Target Audience",
            value=default_audience,
            placeholder="e.g., Gen Z creators, first-time founders, B2B SaaS marketers",
        )

        # tone in main form: allow override from sidebar
        tone_override = st.text_input(
            "Tone (optional override)",
            value=default_tone,
            placeholder=f"Leave empty to use sidebar tone: {tone}",
        )

        challenge = st.text_area(
            "Challenge / Prompt",
            value=default_challenge,
            height=180,
            placeholder="Describe the situation, context, or what you want help with...",
        )

        # Advanced (optional) toggles
        with st.expander("Advanced options"):
            include_framework = st.checkbox("Include structured framework output", value=(mode == "Deep Strategy"))
            include_examples = st.checkbox("Include example lines/copy suggestions", value=True)
            verbosity = st.slider("Verbosity", 1, 5, 3)

        run = st.button("Generate Insight", type="primary", use_container_width=True)

    with col_right:
        st.subheader("Output")

        if run:
            # Basic validation
            missing = []
            if not goal.strip():
                missing.append("Goal")
            if not audience.strip():
                missing.append("Target Audience")
            if not challenge.strip():
                missing.append("Challenge / Prompt")

            if missing:
                st.error(f"Please fill in: {', '.join(missing)}")
            else:
                final_tone = tone_override.strip() if tone_override.strip() else tone

                # Build a richer prompt envelope (product-like)
                prompt = (
                    f"Mode: {mode}\n"
                    f"Goal: {goal}\n"
                    f"Audience: {audience}\n"
                    f"Tone: {final_tone}\n"
                    f"Options: framework={include_framework}, examples={include_examples}, verbosity={verbosity}\n\n"
                    f"User challenge:\n{challenge}\n"
                )

                with st.status("Running Persona Pulse…", expanded=False) as status:
                    time.sleep(0.2)  # small UX delay (optional)
                    result = call_madison_agent(
                        prompt=prompt,
                        goal=goal,
                        audience=audience,
                        tone=final_tone,
                    )
                    status.update(label="Done", state="complete")

                st.session_state.last_result = result
                st.session_state.last_inputs = {
                    "mode": mode,
                    "goal": goal,
                    "audience": audience,
                    "tone": final_tone,
                    "include_framework": include_framework,
                    "include_examples": include_examples,
                    "verbosity": verbosity,
                    "challenge": challenge,
                }
                add_to_history(st.session_state.last_inputs, result)

        # Always show last result if exists
        if st.session_state.last_result:
            st.text_area("Latest Result", value=st.session_state.last_result, height=360)
            st.download_button(
                "Download latest result (.txt)",
                data=st.session_state.last_result.encode("utf-8"),
                file_name=f"persona_pulse_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain",
                use_container_width=True,
            )
        else:
            st.info("Run the tool to generate your first insight.")

with tab_history:
    st.subheader("Run History")
    if not st.session_state.history:
        st.info("No history yet. Go to the Run tab and generate an insight.")
    else:
        for idx, item in enumerate(st.session_state.history):
            with st.expander(f"{idx+1}. {item['timestamp']} — {item['inputs'].get('goal','(no goal)')}", expanded=False):
                st.write("**Inputs**")
                st.json(item["inputs"])
                st.write("**Result**")
                st.code(item["result"], language="text")

with tab_about:
    st.subheader("About Persona Pulse")
    st.write(
        """
Persona Pulse is an AI-powered emotional strategy assistant designed for non-technical creators and teams.
It turns simple inputs (goal, audience, tone, challenge) into structured, actionable brand guidance.

**Why it feels more like a product now:**
- A clean multi-tab interface
- Import a quick brand brief (.txt)
- History of runs with expandable details
- Export results and history for portfolio evidence
"""
    )
    st.markdown("**Live Tool:** " + "https://madison-persona-pulse-app-aikbgyceoqnqwdpssdmuf8.streamlit.app/")
