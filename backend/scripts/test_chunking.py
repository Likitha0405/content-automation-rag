import sys
from pathlib import Path

from app.services.chunking_service import split_text
from app.services.embedding_service import get_model
from app.services.extractors import EXTRACTORS, extract_text

tokenizer = get_model().tokenizer

for path in Path(sys.argv[1]).iterdir():
    file_type = path.suffix.lower().lstrip(".")
    if file_type not in EXTRACTORS:
        continue
    chunks = split_text(extract_text(path.read_bytes(), file_type), file_type)
    sizes = [len(c.text) for c in chunks]
    tokens = max(len(tokenizer(c.text)["input_ids"]) for c in chunks)
    print(f"{path.name}: {len(chunks)} chunks, sizes {sizes}, most tokens {tokens}")

long_text = " ".join(f"This is sentence number {i}." for i in range(100))
first, second = split_text(long_text, "txt")[:2]
print("Overlap works:", second.text.split(".")[0] in first.text)
print("Empty text gives:", split_text("   \n  ", "txt"))