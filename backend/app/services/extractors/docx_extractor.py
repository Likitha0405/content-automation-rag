import io
import zipfile

from docx import Document
from docx.table import Table

from app.services.extractors.errors import ExtractionError

MAX_UNZIPPED = 50 * 1024 * 1024


def extract_docx(data: bytes) -> str:
    # A .docx is a zip file, so refuse ones that expand to a huge size
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if sum(item.file_size for item in archive.infolist()) > MAX_UNZIPPED:
            raise ExtractionError("The document is too large when opened")

    lines = []
    for block in Document(io.BytesIO(data)).iter_inner_content():  # keeps the order
        if isinstance(block, Table):
            for row in block.rows:
                lines.append(" | ".join(cell.text.strip() for cell in row.cells))
        else:
            lines.append(block.text)

    text = "\n".join(line for line in lines if line.strip(" |"))
    if not text:
        raise ExtractionError("No text found in this document")
    return text