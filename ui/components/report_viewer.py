import streamlit as st
from ui.utils import get_report


def render_report_viewer(job_id: str, topic: str) -> None:
    """
    Fetches and renders the final research report in a clean tabbed layout.
    """
    try:
        data = get_report(job_id)
    except Exception as e:
        st.error(f"Failed to load report: {e}")
        return

    if data.get("status") != "completed":
        st.info("Report is not ready yet.")
        return

    report = data.get("report")
    if not report:
        st.warning("Report data is empty.")
        return

    # ── Report Header ────────────────────────────────────────
    st.divider()
    st.markdown(f"## 📄 Research Report")
    st.markdown(f"**Topic:** {report.get('topic', topic)}")
    st.caption(f"Generated: {report.get('generated_at', 'Unknown')}")

    # ── Executive Summary ─────────────────────────────────────
    exec_summary = report.get("executive_summary", "")
    if exec_summary:
        st.info(f"**Executive Summary:** {exec_summary}")

    # ── Tabs ──────────────────────────────────────────────────
    sections = report.get("sections", [])
    key_findings = report.get("key_findings", [])
    conclusion = report.get("conclusion", "")
    limitations = report.get("limitations", "")
    sources = report.get("sources_used", [])

    tab_labels = ["📊 Full Report", "💡 Key Findings", "📚 Sources"]
    tabs = st.tabs(tab_labels)

    with tabs[0]:
        if sections:
            for section in sections:
                with st.expander(f"📌 {section.get('title', 'Section')}", expanded=True):
                    st.markdown(section.get("content", ""))
                    sec_sources = section.get("sources", [])
                    if sec_sources:
                        st.caption("Sources: " + " · ".join(sec_sources[:3]))
        else:
            st.warning("No sections found in the report.")

        if conclusion:
            st.markdown("---")
            st.markdown("### Conclusion")
            st.markdown(conclusion)

        if limitations:
            st.markdown("### Limitations")
            st.caption(limitations)

    with tabs[1]:
        if key_findings:
            for i, finding in enumerate(key_findings, 1):
                st.markdown(f"**{i}.** {finding}")
        else:
            st.info("No key findings extracted.")

    with tabs[2]:
        if sources:
            st.markdown(f"**{len(sources)} sources used:**")
            for src in sources:
                if src.startswith("http"):
                    st.markdown(f"- [{src}]({src})")
                else:
                    st.markdown(f"- {src}")
        else:
            st.info("Source URLs are embedded within each section.")

    # ── Download Button ───────────────────────────────────────
    st.divider()
    report_md = _report_to_markdown(report, topic)
    st.download_button(
        label="⬇️ Download Report (Markdown)",
        data=report_md,
        file_name=f"research_{job_id[:8]}.md",
        mime="text/markdown",
    )


def _report_to_markdown(report: dict, topic: str) -> str:
    """Convert report dict to downloadable Markdown string."""
    lines = [f"# Research Report: {topic}\n"]
    lines.append(f"*Generated: {report.get('generated_at', '')}*\n\n---\n")
    lines.append(f"## Executive Summary\n\n{report.get('executive_summary', '')}\n")

    for section in report.get("sections", []):
        lines.append(f"\n## {section.get('title', '')}\n\n{section.get('content', '')}\n")

    if report.get("key_findings"):
        lines.append("\n## Key Findings\n")
        for f in report["key_findings"]:
            lines.append(f"- {f}")

    if report.get("conclusion"):
        lines.append(f"\n## Conclusion\n\n{report['conclusion']}\n")

    if report.get("limitations"):
        lines.append(f"\n## Limitations\n\n{report['limitations']}\n")

    if report.get("sources_used"):
        lines.append("\n## Sources\n")
        for src in report["sources_used"]:
            lines.append(f"- {src}")

    return "\n".join(lines)
