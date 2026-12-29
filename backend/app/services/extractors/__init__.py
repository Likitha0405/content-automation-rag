import logging

from app.services.extractors.docx_extractor import extract_docx
from app.services.extractors.errors import ExtractionError
from app.services.extractors.pdf_extractor import extract_pdf
from app.services.extractors.txt_extractor import extract_txt

EXTRACTORS = {"pdf": extract_pdf, "docx": extract_docx, "txt": extract_txt}


def extract_text(data: bytes, file_type: str) -> str:
    try:
        text = EXTRACTORS[file_type](data)
    except ExtractionError:
        raise
    except Exception as exc:  # damaged or fake files
        logging.getLogger("app.extraction").warning("Extraction failed: %s", type(exc).__name__)
        raise ExtractionError("The file is damaged or cannot be read")
    return text.replace("\x00", "").strip(" \t\r\n")  # keeps PDF page breaks