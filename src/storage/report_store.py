import json
import os
from pathlib import Path
from datetime import datetime
from src.config import settings, logger


async def save_report(job_id: str, topic: str, report: dict) -> str:
    """
    Save the final report in both JSON and Markdown formats.
    Returns the path to the markdown file.
    """
    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    safe_topic = "".join(c if c.isalnum() or c in "-_ " else "_" for c in topic)[:50]
    base_name = f"{timestamp}_{safe_topic}_{job_id[:8]}"

    # Save JSON (machine-readable)
    json_path = reports_dir / f"{base_name}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"job_id": job_id, "topic": topic, "report": report}, f, indent=2)

    # Save Markdown (human-readable)
    md_path = reports_dir / f"{base_name}.md"
    md_content = _report_to_markdown(topic, report)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.info(f"[ReportStore] Saved report: {md_path}")
    return str(md_path)


def _report_to_markdown(topic: str, report: dict) -> str:
    """Convert the structured report dict to clean Markdown."""
    lines = []

    lines.append(f"# Research Report: {topic}")
    lines.append(f"\n*Generated: {report.get('generated_at', 'Unknown')}*\n")
    lines.append("---\n")

    # Executive Summary
    lines.append("## Executive Summary\n")
    lines.append(report.get("executive_summary", "") + "\n")

    # Main Sections
    for section in report.get("sections", []):
        lines.append(f"\n## {section.get('title', 'Section')}\n")
        lines.append(section.get("content", "") + "\n")
        if section.get("sources"):
            lines.append("\n**Sources:**")
            for src in section["sources"]:
                lines.append(f"- {src}")
            lines.append("")

    # Key Findings
    lines.append("\n## Key Findings\n")
    for finding in report.get("key_findings", []):
        lines.append(f"- {finding}")

    # Conclusion
    lines.append(f"\n## Conclusion\n\n{report.get('conclusion', '')}\n")

    # Limitations
    lines.append(f"\n## Limitations\n\n{report.get('limitations', '')}\n")

    # Sources
    if report.get("sources_used"):
        lines.append("\n## Sources\n")
        for source in report["sources_used"]:
            lines.append(f"- {source}")

    return "\n".join(lines)


async def load_report(report_path: str) -> dict | None:
    """Load a saved report from its JSON file."""
    # Convert md path to json path
    json_path = report_path.replace(".md", ".json")
    if not os.path.exists(json_path):
        logger.warning(f"[ReportStore] Report not found: {json_path}")
        return None

    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)
