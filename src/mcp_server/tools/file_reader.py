import os
import PyPDF2
from pathlib import Path
from src.config import logger


ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE_MB = 10


async def file_reader(file_path: str, max_pages: int = 20) -> dict:
    """
    Read content from PDF or text files.
    Returns structured content with page-level data for PDFs.
    """
    logger.info(f"[FileReader] Reading: {file_path!r}")

    path = Path(file_path)

    # Validation
    if not path.exists():
        return {"file": file_path, "error": "File not found", "content": ""}

    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        return {
            "file": file_path,
            "error": f"Unsupported file type: {path.suffix}. Allowed: {ALLOWED_EXTENSIONS}",
            "content": "",
        }

    file_size_mb = os.path.getsize(path) / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        return {
            "file": file_path,
            "error": f"File too large ({file_size_mb:.1f}MB). Max: {MAX_FILE_SIZE_MB}MB",
            "content": "",
        }

    try:
        if path.suffix.lower() == ".pdf":
            return await _read_pdf(path, max_pages)
        else:
            return await _read_text(path)

    except Exception as e:
        logger.error(f"[FileReader] Failed: {e}")
        return {"file": file_path, "error": str(e), "content": ""}


async def _read_pdf(path: Path, max_pages: int) -> dict:
    pages = []
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        total_pages = len(reader.pages)
        pages_to_read = min(total_pages, max_pages)

        for i in range(pages_to_read):
            text = reader.pages[i].extract_text() or ""
            if text.strip():
                pages.append({"page": i + 1, "content": text.strip()})

    full_content = "\n\n".join([p["content"] for p in pages])
    logger.info(f"[FileReader] PDF read: {len(pages)} pages")

    return {
        "file": str(path),
        "type": "pdf",
        "total_pages": total_pages,
        "pages_read": len(pages),
        "pages": pages,
        "content": full_content,
        "source": "file_reader",
    }


async def _read_text(path: Path) -> dict:
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    logger.info(f"[FileReader] Text read: {len(content)} chars")
    return {
        "file": str(path),
        "type": path.suffix.lstrip("."),
        "content": content,
        "char_count": len(content),
        "source": "file_reader",
    }
