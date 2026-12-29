import secrets
import sys
from pathlib import Path

import httpx

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)


def check(name, ok):
    print(("PASS: " if ok else "FAIL: ") + name)


def account(name):
    return {"full_name": f"Test {name}", "email": f"{name}-{tag}@example.com", "password": password}


admin, editor, other, viewer, guest = (httpx.Client(base_url=BASE, timeout=180) for _ in range(5))
admin.post("/auth/register", json=account("ragadmin"))
admin.post("/auth/login", json=account("ragadmin"))
for c, name, role in ((editor, "rageditor", "editor"), (other, "ragother", "editor"), (viewer, "ragviewer", "viewer")):
    admin.post("/users", json={**account(name), "role": role})
    c.post("/auth/login", json=account(name))

path = Path(sys.argv[1]) / "sample_business.txt"
doc = editor.post("/documents/upload", files={"file": (path.name, path.read_bytes())}).json()
ask = {"query": "What products does Nivara Botanics sell?"}

r = editor.post("/search/semantic", json=ask).json()
check("search returns results", r["count"] > 0 and r["results"][0]["filename"] == path.name)
check("no embeddings returned", "embedding" not in r["results"][0])
check("top_k is respected", editor.post("/search/semantic", json={**ask, "top_k": 1}).json()["count"] == 1)

r = editor.post("/rag/retrieve", json=ask).json()
check("context has sources", r["status"] == "found" and r["context"].startswith("[1] "))
check("context within limit", len(r["context"]) <= 4000)
r = editor.post("/rag/retrieve", json={"query": "What is the capital of France?"}).json()
check("unrelated question is empty", r["status"] == "no_relevant_context" and r["context"] == "")

check("other editor finds nothing", other.post("/search/semantic", json=ask).json()["count"] == 0)
check("other editor cannot filter to it",
      other.post("/rag/retrieve", json={**ask, "document_id": doc["id"]}).status_code == 404)
check("admin finds it", admin.post("/search/semantic", json=ask).json()["count"] > 0)
check("viewer gets 403", viewer.post("/search/semantic", json=ask).status_code == 403)
check("guest gets 401", guest.post("/rag/retrieve", json=ask).status_code == 401)
check("blank question rejected", editor.post("/search/semantic", json={"query": "   "}).status_code == 422)

admin.delete(f"/documents/{doc['id']}")
check("deleted document not searchable", editor.post("/search/semantic", json=ask).json()["count"] == 0)