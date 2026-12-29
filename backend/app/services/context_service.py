from app.core.config import get_settings
from app.services.retrieval_service import Result


def build_context(results: list[Result]) -> tuple[str, list[dict]]:
    """Number each passage so an answer can point back to its source."""
    limit = get_settings().rag_max_context_chars
    blocks, sources, length = [], [], 0
    for result in results:
        number = len(blocks) + 1
        page = f", page {result.page_number}" if result.page_number else ""
        block = f"[{number}] {result.filename}{page}\n{result.content}"
        extra = len(block) + (2 if blocks else 0)
        if length + extra > limit:
            continue
        blocks.append(block)
        length += extra
        sources.append({"number": number, "document_id": result.document_id,
                        "chunk_id": result.chunk_id, "filename": result.filename,
                        "page_number": result.page_number, "distance": result.distance})
    return "\n\n".join(blocks), sources