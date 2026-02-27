import streamlit as st
import time
from ui.utils import get_job_status


AGENT_ICONS = {
    "orchestrator": "🧠",
    "web_search_agent": "🌐",
    "summarizer_agent": "📝",
    "report_agent": "📄",
    "document_agent": "📁",
    "system": "⚙️",
}

STATUS_COLORS = {
    "pending": "🟡",
    "running": "🔵",
    "completed": "🟢",
    "failed": "🔴",
}


def render_status_tracker(job_id: str) -> tuple[str, dict | None]:
    """
    Polls and displays job progress.
    Returns (status, status_data) — caller uses status to decide next steps.
    """
    try:
        data = get_job_status(job_id)
    except Exception as e:
        st.warning(f"Status check failed: {e}")
        return "unknown", None

    status = data.get("status", "unknown")
    badge = STATUS_COLORS.get(status, "⚪")

    # Status header
    col1, col2 = st.columns([3, 1])
    with col1:
        current_agent = data.get("current_agent") or "—"
        agent_icon = AGENT_ICONS.get(current_agent, "🤖")
        st.markdown(f"**Status:** {badge} `{status.upper()}`  |  **Active Agent:** {agent_icon} `{current_agent}`")
    with col2:
        st.caption(f"Updated: {data.get('updated_at', '')[:19]}")

    # Progress timeline
    logs = data.get("progress_log", [])
    if logs:
        st.markdown("**Agent Activity:**")
        # Show most recent logs at the top
        for entry in reversed(logs[-10:]):
            agent = entry.get("agent") or "system"
            icon = AGENT_ICONS.get(agent, "🤖")
            msg = entry.get("message", "")
            timestamp = entry.get("timestamp", "")[:19]
            st.markdown(
                f"<small style='color:gray'>{timestamp}</small> {icon} **{agent}**: {msg}",
                unsafe_allow_html=True,
            )

    # Error display
    if data.get("error"):
        st.error(f"Error: {data['error']}")

    return status, data
