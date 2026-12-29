import sys
from pathlib import Path

import pymupdf

from app.services.extractors import EXTRACTORS, ExtractionError, extract_text


def show(name: str, data: bytes, file_type: str):
    try:
        text = extract_text(data, file_type)
        print(f"\n{name}: OK, {len(text)} characters\n{text[:200]}")
    except ExtractionError as error:
        print(f"\n{name}: REJECTED - {error}")


for path in Path(sys.argv[1]).iterdir():
    file_type = path.suffix.lower().lstrip(".")
    if file_type in EXTRACTORS:
        show(path.name, path.read_bytes(), file_type)

blank = pymupdf.open()
blank.new_page()
show("blank.pdf", blank.tobytes(), "pdf")
show("damaged.pdf", b"not a pdf", "pdf")
show("damaged.docx", b"not a word file", "docx")
show("empty.txt", b"", "txt")