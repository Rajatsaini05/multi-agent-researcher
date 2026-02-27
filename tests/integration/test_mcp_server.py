import pytest
from unittest.mock import patch, AsyncMock, MagicMock


class TestMCPTools:
    @pytest.mark.asyncio
    @patch("src.mcp_server.tools.web_search.get_tavily_client")
    async def test_web_search_returns_results(self, mock_get_client):
        """Web search tool should return structured results."""
        from src.mcp_server.tools.web_search import web_search

        mock_client = MagicMock()
        mock_client.search.return_value = {
            "answer": "Test answer",
            "results": [
                {"title": "Result 1", "url": "https://example.com", "content": "Content 1", "score": 0.9}
            ],
        }
        mock_get_client.return_value = mock_client

        result = await web_search("test query", max_results=3)

        assert result["query"] == "test query"
        assert "results" in result
        assert len(result["results"]) == 1
        assert result["source"] == "tavily"

    @pytest.mark.asyncio
    @patch("src.mcp_server.tools.wikipedia.get_wiki_client")
    async def test_wikipedia_fetch_found(self, mock_get_client):
        """Wikipedia tool should return structured page data."""
        from src.mcp_server.tools.wikipedia import wikipedia_fetch

        mock_page = MagicMock()
        mock_page.exists.return_value = True
        mock_page.title = "Python (programming language)"
        mock_page.summary = "Python is a programming language. It is widely used."
        mock_page.fullurl = "https://en.wikipedia.org/wiki/Python"
        mock_page.sections = []

        mock_wiki = MagicMock()
        mock_wiki.page.return_value = mock_page
        mock_get_client.return_value = mock_wiki

        result = await wikipedia_fetch("Python programming language")

        assert result["found"] is True
        assert result["title"] == "Python (programming language)"
        assert result["source"] == "wikipedia"

    @pytest.mark.asyncio
    @patch("src.mcp_server.tools.wikipedia.get_wiki_client")
    async def test_wikipedia_fetch_not_found(self, mock_get_client):
        """Wikipedia tool should handle missing pages gracefully."""
        from src.mcp_server.tools.wikipedia import wikipedia_fetch

        mock_page = MagicMock()
        mock_page.exists.return_value = False
        mock_wiki = MagicMock()
        mock_wiki.page.return_value = mock_page
        mock_get_client.return_value = mock_wiki

        result = await wikipedia_fetch("zzz_nonexistent_topic_xyz")

        assert result["found"] is False
        assert "error" in result
