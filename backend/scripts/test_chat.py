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
admin.post("/auth/register", json=account("chatadmin"))
admin.post("/auth/login", json=account("chatadmin"))
for c, name, role in ((editor, "chateditor", "editor"), (other, "chatother", "editor"), (viewer, "chatviewer", "viewer")):
    admin.post("/users", json={**account(name), "role": role})
    c.post("/auth/login", json=account(name))

path = Path(sys.argv[1]) / "sample_business.txt"
doc = editor.post("/documents/upload", files={"file": (path.name, path.read_bytes())}).json()
ask = {"question": "What is the brand voice of Nivara Botanics?", "top_k": 5}

r = editor.post("/ai/chat", json=ask)
body = r.json()
print("Status:", r.status_code, "\nAnswer:", body.get("answer") or body.get("message"))
check("answer with sources", r.status_code == 200 and body["context_used"] and body["sources"])

r = editor.post("/ai/chat", json={"question": "What is the capital of France?"}).json()
check("unrelated question uses no context", r.get("context_used") is False and r.get("sources") == [])
r = other.post("/ai/chat", json=ask).json()
check("other editor gets no sources", r.get("sources") == [])
check("other editor cannot name the document",
      other.post("/ai/chat", json={**ask, "document_id": doc["id"]}).status_code == 404)
check("viewer gets 403", viewer.post("/ai/chat", json=ask).status_code == 403)
check("guest gets 401", guest.post("/ai/chat", json=ask).status_code == 401)
check("empty question rejected", editor.post("/ai/chat", json={"question": "  "}).status_code == 422)
check("bad top_k rejected", editor.post("/ai/chat", json={**ask, "top_k": 99}).status_code == 422)
admin.delete(f"/documents/{doc['id']}")