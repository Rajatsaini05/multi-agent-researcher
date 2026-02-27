import re
from src.config import settings


def chunk_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    """
    Split text into overlapping chunks for embedding.
    Uses word-boundary chunking — better than naive character splitting.
    """
    chunk_size = chunk_size or settings.chunk_size
    overlap = overlap or settings.chunk_overlap

    if not text or not text.strip():
        return []

    # Clean the text first
    text = clean_text(text)
    words = text.split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start += chunk_size - overlap  # sliding window with overlap

    return chunks


def clean_text(text: str) -> str:
    """Remove noise from scraped/extracted text."""
    if not text:
        return ""

    # Collapse excessive whitespace and newlines
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r" {2,}", " ", text)

    # Remove non-printable characters
    text = re.sub(r"[^\x20-\x7E\n]", "", text)

    return text.strip()


def truncate_text(text: str, max_chars: int = 3000) -> str:
    """Truncate text to a max character limit, ending on a sentence boundary."""
    if len(text) <= max_chars:
        return text

    truncated = text[:max_chars]
    # Find last sentence boundary
    last_period = truncated.rfind(".")
    if last_period > max_chars * 0.7:  # only cut at sentence if reasonably close
        return truncated[:last_period + 1]

    return truncated + "..."


def extract_key_sentences(text: str, n: int = 5) -> str:
    """
    Simple extractive summarization — returns first N non-empty sentences.
    Used to create quick summaries before full LLM summarization.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text)
    key = [s.strip() for s in sentences if len(s.strip()) > 30][:n]
    return " ".join(key)
