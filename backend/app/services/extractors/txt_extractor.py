from app.services.extractors.errors import ExtractionError


def extract_txt(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):  # Notepad's "UTF-16"
        encodings = ["utf-16"]
    elif b"\x00" in data:
        raise ExtractionError("This does not look like a text file")
    else:
        encodings = ["utf-8-sig", "cp1252"]  # cp1252 is the older Windows encoding

    for encoding in encodings:
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ExtractionError("Unsupported text encoding. Save the file as UTF-8")

    if not text.strip():
        raise ExtractionError("The file is empty")
    return text