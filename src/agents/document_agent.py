"""
Document Agent — reads and processes uploaded documents (PDF, TXT, MD).
Uses the file_reader MCP tool and stores extracted content in ChromaDB.
"""

from langchain_core.messages import SystemMessage, HumanMessage
from src.llm.client import get_llm_with_fallback
from src.mcp_server.tools.file_reader import file_reader
from src.vectordb.store import store_findings
from src.config import logger


DOCUMENT_AGENT_SYSTEM_PROMPT = """You are a Document Analysis Agent.
Your job is to extract the most important information from documents and structure it clearly.
Focus on: key claims, data points, conclusions, methodology (if academic), and direct quotes that matter.
Ignore boilerplate, headers, footers, and repetitive content.
"""


class DocumentAgent:
    """
    Reads uploaded files and extracts structured content.
    Designed to work alongside WebSearchAgent — documents provide
    primary source data that web search supplements.
    """

    def __init__(self):
        self.llm = get_llm_with_fallback(temperature=0.1)

    async def analyze_document(self, file_path: str) -> dict:
        """Read and extract content from a single file."""
        logger.info(f"[DocumentAgent] Reading: {file_path!r}")
        result = await file_reader(file_path)

        if result.get("error"):
            logger.warning(f"[DocumentAgent] File error: {result['error']}")
            return {"success": False, "error": result["error"], "content": ""}

        return {"success": True, "content": result.get("content", ""), "file": file_path}

    async def run(self, job_id: str, topic: str, file_paths: list[str]) -> dict:
        """
        Process all provided documents and store their content in ChromaDB.
        Returns a summary of what was extracted.
        """
        if not file_paths:
            logger.info("[DocumentAgent] No documents to process")
            return {"processed": 0, "gathered": []}

        gathered = []

        for file_path in file_paths:
            doc_result = await self.analyze_document(file_path)
            if not doc_result["success"]:
                continue

            raw_content = doc_result["content"]
            if not raw_content.strip():
                continue

            # Ask LLM to extract key information relevant to the research topic
            extraction_prompt = f"""
Research Topic: {topic}

Document content (first 4000 chars):
{raw_content[:4000]}

Extract the most relevant information for the research topic.
Return a clean, structured summary of key points, data, and conclusions.
            """

            try:
                response = await self.llm.ainvoke([
                    SystemMessage(content=DOCUMENT_AGENT_SYSTEM_PROMPT),
                    HumanMessage(content=extraction_prompt),
                ])
                extracted = response.content

                store_findings(
                    job_id=job_id,
                    content=extracted,
                    source=f"document:{file_path}",
                    agent="document_agent",
                    metadata={"file_path": file_path},
                )

                gathered.append({
                    "file": file_path,
                    "content_preview": extracted[:500],
                })
                logger.info(f"[DocumentAgent] ✓ Processed: {file_path}")

            except Exception as e:
                logger.error(f"[DocumentAgent] LLM extraction failed for {file_path}: {e}")

        return {"processed": len(gathered), "gathered": gathered}
