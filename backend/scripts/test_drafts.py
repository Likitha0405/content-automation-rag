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


admin, editor, other = (httpx.Client(base_url=BASE, timeout=180) for _ in range(3))
admin.post("/auth/register", json=account("draftadmin"))
admin.post("/auth/login", json=account("draftadmin"))
for c, name in ((editor, "drafteditor"), (other, "draftother")):
    admin.post("/users", json={**account(name), "role": "editor"})
    c.post("/auth/login", json=account(name))

path = Path(sys.argv[1]) / "sample_business.txt"
doc = editor.post("/documents/upload", files={"file": (path.name, path.read_bytes())}).json()
found = editor.post("/search/semantic", json={"query": "What products are sold?"}).json()
draft = {"platform": "x", "topic": "Introducing the brand", "objective": "brand_awareness",
         "tone": "friendly", "content_type": "brand_story", "content": "My edited post.",
         "hashtags": ["Nivara Botanics"], "source_chunk_ids": [found["results"][0]["chunk_id"]]}

r = editor.post("/content/drafts", json=draft)
body = r.json()
check("draft saved", r.status_code == 201 and body["status"] == "draft")
check("edited text and source kept",
      body.get("content") == "My edited post." and body["sources"][0]["document_name"] == path.name)
check("owner lists it", editor.get("/content/drafts").json()["total"] == 1)
check("admin lists it", admin.get("/content/drafts").json()["total"] == 1)
check("other editor cannot see it", other.get("/content/drafts").json()["total"] == 0)
check("cannot use another user's source", other.post("/content/drafts", json=draft).status_code == 422)
check("too long rejected",
      editor.post("/content/drafts", json={**draft, "content": "a" * 600}).status_code == 422)
admin.delete(f"/documents/{doc['id']}")