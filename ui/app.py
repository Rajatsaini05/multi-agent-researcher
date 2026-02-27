"""
Multi-Agent Research Assistant — Streamlit UI
Uses the component modules for a clean, maintainable structure.
"""

import os
import sys

# ensure the package root is on sys.path when running as a script
pkg_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if pkg_root not in sys.path:
    sys.path.insert(0, pkg_root)

import streamlit as st
import time

from ui.components import (
    render_research_form,
    render_status_tracker,
    render_report_viewer,
)

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.title("🔬 Research Assistant")
    st.markdown("**Powered by:**")
    st.markdown("- 🧠 GPT-4o / Claude 3.5 (fallback)")
    st.markdown("- 🔗 LangGraph Multi-Agent")
    st.markdown("- 📡 MCP Server (Anthropic Protocol)")
    st.markdown("- 🗃️ ChromaDB + BERT RAG")
    st.markdown("- 🌐 Tavily + Wikipedia + NewsAPI")
    st.divider()
    st.markdown("**Architecture:** Supervisor Pattern")
    st.markdown("**Agents:** Orchestrator → WebSearch → Summarizer → Report")
    st.divider()

    # Reset button
    if st.button("🔄 New Research", use_container_width=True):
        for key in ["job_id", "topic", "completed"]:
            st.session_state.pop(key, None)
        st.rerun()

# ── Main Page ─────────────────────────────────────────────────
st.title("Multi-Agent Research Assistant")
st.markdown(
    "Enter a research topic — multiple AI agents will collaborate to gather, "
    "analyze, and produce a cited research report."
)

# ── State machine ─────────────────────────────────────────────
if "job_id" not in st.session_state:
    # STEP 1: Show input form
    job_id, topic = render_research_form()
    if job_id:
        st.session_state["job_id"] = job_id
        st.session_state["topic"] = topic
        st.session_state["completed"] = False
        st.rerun()

    # Show architecture info when idle
    st.divider()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("**1. 🧠 Orchestrator**")
        st.caption("Breaks topic into subtasks and routes to the right agent")
    with col2:
        st.markdown("**2. 🌐 Web Search**")
        st.caption("Fetches data via Tavily, Wikipedia, and NewsAPI through MCP")
    with col3:
        st.markdown("**3. 📝 Summarizer**")
        st.caption("Uses BERT + ChromaDB RAG to structure the gathered findings")
    with col4:
        st.markdown("**4. 📄 Report Agent**")
        st.caption("Synthesizes everything into a cited, structured report")

else:
    # STEP 2: Show progress tracker
    job_id = st.session_state["job_id"]
    topic = st.session_state.get("topic", "")

    st.subheader(f"🔍 Researching: *{topic}*")
    st.caption(f"Job ID: `{job_id}`")

    if not st.session_state.get("completed"):
        status_container = st.container()
        with status_container:
            while True:
                status, data = render_status_tracker(job_id)

                if status == "completed":
                    st.session_state["completed"] = True
                    st.balloons()
                    st.rerun()
                    break
                elif status == "failed":
                    st.error("Research failed. Check logs or try again.")
                    break
                else:
                    time.sleep(4)
                    st.rerun()
                    break  # Streamlit rerun handles the loop
    else:
        # STEP 3: Show completed report
        status, _ = render_status_tracker(job_id)
        render_report_viewer(job_id, topic)
