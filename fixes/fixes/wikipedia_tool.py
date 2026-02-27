from __future__ import annotations
import wikipediaapi
from src.config import logger

_wiki = None


def get_wiki_client():
    global _wiki
    if _wiki is None:
        _wiki = wikipediaapi.Wikipedia(
            language="en",
            user_agent="MultiAgentResearcher/1.0",
        )
    return _wiki


async def wikipedia_fetch(topic: str, sentences: int = 10) -> dict:
    logger.info(f"[Wikipedia] Fetching: {topic!r}")
    try:
        wiki = get_wiki_client()
        page = wiki.page(topic)
        if not page.exists():
            return {"topic": topic, "found": False, "error": f"No Wikipedia page found for '{topic}'", "source": "wikipedia"}

        sections = []
        for section in page.sections:
            if section.text.strip():
                sections.append({"title": section.title, "content": section.text[:1000]})

        summary_sentences = ". ".join(page.summary.split(". ")[:sentences])
        logger.info(f"[Wikipedia] Found: {page.title}")
        return {
            "topic": topic,
            "found": True,
            "title": page.title,
            "summary": summary_sentences,
            "url": page.fullurl,
            "sections": sections[:5],
            "source": "wikipedia",
        }
    except Exception as e:
        logger.error(f"[Wikipedia] Failed: {e}")
        return {"topic": topic, "found": False, "error": str(e), "source": "wikipedia"}
