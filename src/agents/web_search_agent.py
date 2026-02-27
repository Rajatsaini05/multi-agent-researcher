"""
Web Search Agent — gathers information using MCP tools.
Decides which tool to use, executes searches, stores in ChromaDB.
"""

import json
from langchain_core.messages import SystemMessage, HumanMessage
from src.llm.client import get_llm_with_fallback
from src.llm.prompts.agents import WEB_SEARCH_AGENT_SYSTEM_PROMPT
from src.mcp_server.tools.web_search import web_search
from src.mcp_server.tools.wikipedia import wikipedia_fetch
from src.mcp_server.tools.news_fetch import news_fetch
from src.vectordb.store import store_findings, check_existing
from src.config import settings, logger


class WebSearchAgent:
    """
    Searches the web using MCP-exposed tools.
    Automatically picks the best tool for each query.
    Deduplicates via vector similarity check before storing.
    """

    TOOL_MAP = {
        "web_search": web_search,
        "wikipedia_fetch": wikipedia_fetch,
        "news_fetch": news_fetch,
    }

    def __init__(self):
        self.llm = get_llm_with_fallback(temperature=0.1)

    async def _plan_searches(self, topic: str, subtask: str) -> list[dict]:
        """Ask the LLM to plan which searches to run and with which tool."""
        prompt = f"""
Topic: {topic}
Subtask: {subtask}

Plan 2-3 targeted searches. For each, pick the best tool:
- web_search: current facts, recent developments, technical details
- wikipedia_fetch: background context, definitions, established knowledge
- news_fetch: very recent news within the last week

Return ONLY valid JSON in this format:
{{"searches": [{{"tool": "web_search", "query": "specific query here"}}]}}
        """
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=WEB_SEARCH_AGENT_SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ])
            clean = response.content.strip().replace("```json", "").replace("```", "")
            plan = json.loads(clean)
            return plan.get("searches", [])[:3]
        except Exception as e:
            logger.warning(f"[WebSearchAgent] Search planning failed ({e}), using default")
            return [{"tool": "web_search", "query": subtask}]

    async def run(self, job_id: str, topic: str, subtask: str) -> dict:
        """
        Execute the web search subtask.
        Returns gathered content list and sources.
        """
        searches = await self._plan_searches(topic, subtask)
        gathered = []
        all_sources = []

        for search in searches:
            tool_name = search.get("tool", "web_search")
            query = search.get("query", subtask)

            if tool_name not in self.TOOL_MAP:
                logger.warning(f"[WebSearchAgent] Unknown tool: {tool_name}")
                continue

            # Skip if we already have very similar content
            if check_existing(job_id, query):
                logger.info(f"[WebSearchAgent] Skipping duplicate query: {query!r}")
                continue

            try:
                tool_fn = self.TOOL_MAP[tool_name]

                if tool_name == "web_search":
                    result = await tool_fn(query, max_results=settings.max_search_results)
                    content = "\n\n".join([
                        f"Title: {r['title']}\nURL: {r['url']}\nContent: {r['content']}"
                        for r in result.get("results", [])
                    ])
                    sources = [r["url"] for r in result.get("results", []) if r.get("url")]

                elif tool_name == "wikipedia_fetch":
                    result = await tool_fn(query)
                    if not result.get("found"):
                        logger.warning(f"[WebSearchAgent] Wikipedia not found: {query!r}")
                        continue
                    content = f"{result.get('title', '')}\n\n{result.get('summary', '')}"
                    for section in result.get("sections", [])[:3]:
                        content += f"\n\n{section['title']}:\n{section['content']}"
                    sources = [result.get("url", "")] if result.get("url") else []

                elif tool_name == "news_fetch":
                    result = await tool_fn(query)
                    articles = result.get("articles", [])
                    content = "\n\n".join([
                        f"Title: {a['title']}\nSource: {a['source']}\n{a.get('description', '')}"
                        for a in articles
                    ])
                    sources = [a["url"] for a in articles if a.get("url")]

                if content and content.strip():
                    store_findings(
                        job_id=job_id,
                        content=content,
                        source=tool_name,
                        agent="web_search_agent",
                        metadata={"query": query},
                    )
                    gathered.append({
                        "tool": tool_name,
                        "query": query,
                        "content": content[:2000],
                    })
                    all_sources.extend(sources)
                    logger.info(f"[WebSearchAgent] ✓ {tool_name} | {query!r}")

            except Exception as e:
                logger.error(f"[WebSearchAgent] Tool {tool_name!r} failed for {query!r}: {e}")

        return {"gathered": gathered, "sources": all_sources}
