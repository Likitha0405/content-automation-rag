import pymupdf

from app.services.extractors.errors import ExtractionError

MAX_PAGES = 300


def extract_pdf(data: bytes) -> str:
    with pymupdf.open(stream=data, filetype="pdf") as pdf:
        if pdf.needs_pass:
            raise ExtractionError("This PDF is password protected")
        if pdf.page_count > MAX_PAGES:
            raise ExtractionError(f"PDF has more than {MAX_PAGES} pages")
        # \f marks page breaks, so later steps can tell which page text came from
        text = "\f".join(page.get_text() for page in pdf)
    if not text.strip():
        raise ExtractionError("No text found. Scanned PDFs are not supported yet")
    return text