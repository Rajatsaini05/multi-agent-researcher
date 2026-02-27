import streamlit as st
from ui.utils import start_research, check_health


def render_research_form() -> tuple[str | None, str | None]:
    """
    Renders the research topic input form.
    Returns (job_id, topic) if submitted, (None, None) otherwise.
    """
    # Health check banner
    health = check_health()
    if health.get("status") != "healthy":
        st.warning(
            f"⚠️ API status: `{health.get('status', 'unknown')}` — "
            "make sure the backend is running."
        )

    st.markdown("### 🔍 Start New Research")

    with st.form("research_form", clear_on_submit=False):
        topic = st.text_area(
            "Research Topic",
            placeholder=(
                "Examples:\n"
                "• How does RAG improve LLM accuracy in enterprise applications?\n"
                "• The current state of multimodal AI models in 2024\n"
                "• Impact of autonomous AI agents on software development workflows"
            ),
            height=120,
            help="Be specific — a focused topic produces better reports than a broad one.",
        )

        col1, col2, col3 = st.columns([2, 2, 1])
        with col3:
            submitted = st.form_submit_button(
                "🚀 Research",
                use_container_width=True,
                type="primary",
            )

    if submitted:
        if not topic or len(topic.strip()) < 10:
            st.error("Please enter a more specific research topic (at least 10 characters).")
            return None, None

        with st.spinner("Creating research job..."):
            try:
                response = start_research(topic.strip())
                job_id = response["job_id"]
                st.success(f"✅ Research started! Job ID: `{job_id}`")
                return job_id, topic.strip()
            except Exception as e:
                st.error(f"❌ Failed to start research: {e}")
                return None, None

    return None, None
