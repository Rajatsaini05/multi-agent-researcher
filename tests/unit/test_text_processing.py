import pytest
from src.utils.text_processing import chunk_text, clean_text, truncate_text


class TestChunkText:
    def test_basic_chunking(self):
        text = " ".join([f"word{i}" for i in range(600)])
        chunks = chunk_text(text, chunk_size=100, overlap=10)
        assert len(chunks) > 1
        assert all(isinstance(c, str) for c in chunks)

    def test_empty_text_returns_empty(self):
        assert chunk_text("") == []
        assert chunk_text("   ") == []

    def test_short_text_is_single_chunk(self):
        text = "This is a short sentence."
        chunks = chunk_text(text, chunk_size=500)
        assert len(chunks) == 1


class TestCleanText:
    def test_removes_excess_whitespace(self):
        result = clean_text("hello   world")
        assert "   " not in result

    def test_handles_empty_string(self):
        assert clean_text("") == ""


class TestTruncateText:
    def test_short_text_unchanged(self):
        text = "Short text."
        assert truncate_text(text, max_chars=1000) == text

    def test_long_text_truncated(self):
        text = "word " * 1000
        result = truncate_text(text, max_chars=100)
        assert len(result) <= 110  # some leeway for sentence boundary
