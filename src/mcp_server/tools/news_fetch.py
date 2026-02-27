from __future__ import annotations
from newsapi import NewsApiClient
from datetime import datetime, timedelta
from src.config import settings, logger

_client = None


def get_news_client():
    global _client
    if _client is None:
        _client = NewsApiClient(api_key=settings.news_api_key)
    return _client


async def news_fetch(query: str, days_back: int = 7, max_articles: int = 5) -> dict:
    logger.info(f"[News] Fetching: {query!r}")
    try:
        client = get_news_client()
        from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        response = client.get_everything(
            q=query,
            from_param=from_date,
            language="en",
            sort_by="relevancy",
            page_size=max_articles,
        )
        articles = []
        for article in response.get("articles", [])[:max_articles]:
            articles.append({
                "title": article.get("title", ""),
                "source": article.get("source", {}).get("name", ""),
                "author": article.get("author", "Unknown"),
                "description": article.get("description", ""),
                "url": article.get("url", ""),
                "published_at": article.get("publishedAt", ""),
                "content": article.get("content", "")[:500],
            })
        logger.info(f"[News] Returned {len(articles)} articles")
        return {"query": query, "total_results": response.get("totalResults", 0), "articles": articles, "source": "newsapi"}
    except Exception as e:
        logger.error(f"[News] Failed: {e}")
        return {"query": query, "error": str(e), "articles": [], "source": "newsapi"}
