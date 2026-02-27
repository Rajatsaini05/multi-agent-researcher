"""
Report Service — handles report formatting, summarization, and utilities.
Separate from storage (which handles file I/O) and research_service (which runs the pipeline).
"""

from datetime import datetime
from src.config import logger


def format_report_markdown(report: dict, topic: str) -> str:
    """
    Convert a FinalReport dict to clean Markdown string.
    Used for both file storage and API response rendering.
    """
    lines = []

    lines.append(f"# Research Report: {topic}\n")
    lines.append(f"*Generated: {report.get('generated_at', datetime.utcnow().isoformat())}*\n")
    lines.append("---\n")

    # Executive Summary
    lines.append("## Executive Summary\n")
    lines.append(report.get("executive_summary", "_Not available_") + "\n")

    # Main Sections
    for section in report.get("sections", []):
        lines.append(f"\n## {section.get('title', 'Section')}\n")
        lines.append(section.get("content", "") + "\n")
        sources = section.get("sources", [])
        if sources:
            lines.append("\n**Sources:**")
            for src in sources[:5]:
                lines.append(f"- {src}")
            lines.append("")

    # Key Findings
    findings = report.get("key_findings", [])
    if findings:
        lines.append("\n## Key Findings\n")
        for f in findings:
            lines.append(f"- {f}")

    # Conclusion
    conclusion = report.get("conclusion", "")
    if conclusion:
        lines.append(f"\n## Conclusion\n\n{conclusion}\n")

    # Limitations
    limitations = report.get("limitations", "")
    if limitations:
        lines.append(f"\n## Limitations\n\n{limitations}\n")

    # Sources
    sources_used = report.get("sources_used", [])
    if sources_used:
        lines.append("\n## Sources\n")
        for src in sources_used:
            lines.append(f"- {src}")

    return "\n".join(lines)


def get_report_summary(report: dict) -> dict:
    """
    Returns a lightweight summary of a report.
    Used for listing reports without loading full content.
    """
    sections = report.get("sections", [])
    return {
        "executive_summary": report.get("executive_summary", "")[:300],
        "section_count": len(sections),
        "section_titles": [s.get("title", "") for s in sections],
        "key_findings_count": len(report.get("key_findings", [])),
        "sources_count": len(report.get("sources_used", [])),
        "generated_at": report.get("generated_at", ""),
    }


def validate_report(report: dict) -> tuple[bool, list[str]]:
    """
    Validate that a generated report has all required fields.
    Returns (is_valid, list_of_issues).
    """
    issues = []
    required_fields = ["topic", "executive_summary", "sections", "key_findings", "conclusion"]

    for field in required_fields:
        if not report.get(field):
            issues.append(f"Missing or empty field: '{field}'")

    if report.get("sections") and len(report["sections"]) < 2:
        issues.append("Report has fewer than 2 sections — likely incomplete")

    if report.get("key_findings") and len(report["key_findings"]) < 3:
        issues.append("Fewer than 3 key findings — may be insufficient")

    is_valid = len(issues) == 0
    if not is_valid:
        logger.warning(f"[ReportService] Report validation failed: {issues}")

    return is_valid, issues
