import pytest
from src.services.report_service import validate_report, get_report_summary, format_report_markdown


SAMPLE_REPORT = {
    "topic": "AI Agents in 2024",
    "executive_summary": "AI agents are transforming software development.",
    "sections": [
        {"title": "Overview", "content": "AI agents are autonomous systems...", "sources": ["https://example.com"]},
        {"title": "Applications", "content": "They are used in many domains...", "sources": []},
    ],
    "key_findings": [
        "Agents can use tools",
        "LangGraph is popular",
        "MCP standardizes tool access",
    ],
    "conclusion": "The future of AI is agentic.",
    "limitations": "This research covers only 2024.",
    "sources_used": ["https://example.com", "https://wikipedia.org"],
    "generated_at": "2024-01-01T00:00:00",
}


class TestValidateReport:
    def test_valid_report_passes(self):
        is_valid, issues = validate_report(SAMPLE_REPORT)
        assert is_valid is True
        assert issues == []

    def test_missing_field_fails(self):
        incomplete = {**SAMPLE_REPORT, "executive_summary": ""}
        is_valid, issues = validate_report(incomplete)
        assert is_valid is False
        assert any("executive_summary" in i for i in issues)

    def test_too_few_sections_warns(self):
        sparse = {**SAMPLE_REPORT, "sections": [{"title": "Only", "content": "One", "sources": []}]}
        is_valid, issues = validate_report(sparse)
        assert is_valid is False


class TestGetReportSummary:
    def test_returns_summary_dict(self):
        summary = get_report_summary(SAMPLE_REPORT)
        assert summary["section_count"] == 2
        assert summary["key_findings_count"] == 3
        assert summary["sources_count"] == 2
        assert len(summary["executive_summary"]) <= 300


class TestFormatMarkdown:
    def test_contains_topic(self):
        md = format_report_markdown(SAMPLE_REPORT, "AI Agents in 2024")
        assert "AI Agents in 2024" in md

    def test_contains_all_sections(self):
        md = format_report_markdown(SAMPLE_REPORT, "test")
        assert "Overview" in md
        assert "Applications" in md
        assert "Key Findings" in md
        assert "Conclusion" in md
