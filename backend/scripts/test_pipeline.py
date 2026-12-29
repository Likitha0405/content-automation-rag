import secrets
import sys
from pathlib import Path

import httpx
import pymupdf
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.models import Document, DocumentChunk
from app.services import processing_service
from app.services.embedding_service import embed_texts

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)


def check(name, ok):
    print(("PASS: " if ok else "FAIL: ") + name)


def account(name):
    return {"full_name": f"Test {name}", "email": f"{name}-{tag}@example.com", "password": password}


def count(document_id):
    with Session(engine) as db:
        return db.scalar(select(func.count(DocumentChunk.id))
                         .where(DocumentChunk.document_id == document_id))


admin, editor, other = (httpx.Client(base_url=BASE, timeout=180) for _ in range(3))
admin.post("/auth/register", json=account("pipeadmin"))
admin.post("/auth/login", json=account("pipeadmin"))
for c, name in ((editor, "pipeeditor"), (other, "pipeother")):
    admin.post("/users", json={**account(name), "role": "editor"})
    c.post("/auth/login", json=account(name))

folder, ids = Path(sys.argv[1]), []
for name in ("sample_business.pdf", "sample_business.docx", "sample_business.txt"):
    doc = editor.post("/documents/upload",
                      files={"file": (name, (folder / name).read_bytes())}).json()
    check(f"{name}: {doc.get('chunk_count')} chunks", doc.get("status") == "ready" and doc["chunk_count"] > 0)
    ids.append(doc["id"])

first, url = ids[0], f"/documents/{ids[0]}"
with Session(engine) as db:
    rows = db.scalars(select(DocumentChunk).where(DocumentChunk.document_id.in_(ids))).all()
    check("all vectors have 384 numbers", all(len(r.embedding) == 384 for r in rows))
    check("chunks have user and model", all(r.user_id and r.embedding_model for r in rows))

before = count(first)
r = editor.post(f"{url}/process")
check("reprocessing makes no duplicates", r.status_code == 200 and count(first) == before)
check("processing details", editor.get(f"{url}/processing").json()["chunk_count"] == before)
items = editor.get(f"{url}/chunks", params={"page_size": 2}).json()["items"]
check("chunks are paged, without vectors", len(items) == min(2, before) and "embedding" not in items[0])
check("other editor cannot process", other.post(f"{url}/process").status_code == 404)
check("other editor cannot read chunks", other.get(f"{url}/chunks").status_code == 404)


def broken(texts):
    raise RuntimeError("simulated model error")


original, processing_service.embed_texts = processing_service.embed_texts, broken
with Session(engine) as db:
    document = db.get(Document, first)
    processing_service.process_document(db, document)
    check("failure keeps old chunks",
          count(first) == before and "Reprocessing failed" in (document.error_message or ""))
processing_service.embed_texts = original

blank = pymupdf.open()
blank.new_page()
doc = editor.post("/documents/upload", files={"file": ("blank.pdf", blank.tobytes())}).json()
check("blank PDF fails with no chunks", doc["status"] == "failed" and doc["chunk_count"] == 0)

queries = ["What products does the brand sell?", "What tone should posts use?",
           "How can customers contact the company?"]
with Session(engine) as db:
    for query, vector in zip(queries, embed_texts(queries)):
        distance = DocumentChunk.embedding.cosine_distance(vector)
        content, value = db.execute(
            select(DocumentChunk.content, distance)
            .where(DocumentChunk.document_id == ids[2]).order_by(distance).limit(1)
        ).one()
        print(f"\nQ: {query}\nDistance {value:.3f}: {content[:250]}\n")

check("delete removes chunks", editor.delete(url).status_code == 204 and count(first) == 0)
for item in admin.get("/documents", params={"page_size": 50}).json()["items"]:
    admin.delete(f"/documents/{item['id']}")
check("cleanup", admin.get("/documents").json()["total"] == 0)