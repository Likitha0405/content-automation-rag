import secrets
import sys
from pathlib import Path

import httpx

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)


def check(name, response, expected, extra=True):
    ok = response.status_code == expected and extra
    print(("PASS: " if ok else f"FAIL ({response.status_code}): ") + name)


def account(name):
    return {"full_name": f"Test {name}", "email": f"{name}-{tag}@example.com", "password": password}


admin, editor, other, viewer, outsider = (httpx.Client(base_url=BASE, timeout=180) for _ in range(5))
for c, name in ((admin, "flowadmin"), (outsider, "flowoutsider")):
    c.post("/auth/register", json=account(name))
    c.post("/auth/login", json=account(name))
for c, name, role in ((editor, "floweditor", "editor"), (other, "flowother", "editor"), (viewer, "flowviewer", "viewer")):
    admin.post("/users", json={**account(name), "role": role})
    c.post("/auth/login", json=account(name))

path = Path(sys.argv[1]) / "sample_business.txt"
doc = editor.post("/documents/upload", files={"file": (path.name, path.read_bytes())}).json()
chunk = editor.post("/search/semantic", json={"query": "What products are sold?"}).json()["results"][0]["chunk_id"]
draft = {"platform": "instagram", "topic": "Workflow test", "objective": "educational", "tone": "friendly",
         "content_type": "educational_post", "content": "Edited text", "original_content": "AI text",
         "source_chunk_ids": [chunk]}
new_id = editor.post("/content/drafts", json=draft).json()["id"]
url = f"/content/{new_id}"
change = {"title": "New title", "content": "Changed text", "hashtags": ["Daily Care"], "call_to_action": ""}

r = editor.get(url)
check("original AI text kept", r, 200, r.json().get("original_content") == "AI text")
check("other editor cannot see draft", other.get(url), 404)
check("viewer cannot see draft", viewer.get(url), 404)
check("other workspace cannot see it", outsider.get(url), 404)
r = editor.put(url, json=change)
check("owner edits", r, 200, r.json().get("hashtags") == ["#DailyCare"])
check("cannot approve a draft", admin.post(f"{url}/approve"), 409)
check("submit", editor.post(f"{url}/submit"), 200)
check("editor cannot edit while pending", editor.put(url, json=change), 409)
check("editor cannot approve", editor.post(f"{url}/approve"), 403)
check("reject needs a reason", admin.post(f"{url}/reject", json={"reason": " "}), 422)
r = admin.post(f"{url}/reject", json={"reason": "Shorten the opening"})
check("admin rejects", r, 200, r.json().get("reviewer") == "Test flowadmin")
r = editor.put(url, json={**change, "content": "Revised text"})
check("revising returns to draft", r, 200, r.json().get("status") == "draft")
check("resubmit", editor.post(f"{url}/submit"), 200)
r = admin.post(f"{url}/approve")
check("admin approves", r, 200, r.json().get("status") == "approved" and bool(r.json().get("reviewed_at")))
r = viewer.get(url)
check("viewer sees approved, no actions", r, 200, r.json().get("actions") == [])
check("viewer cannot edit", viewer.put(url, json=change), 403)
check("approved cannot be deleted", admin.delete(url), 409)
r = editor.put(url, json={**change, "content": "Changed after approval"})
check("editing approved removes approval", r, 200, r.json().get("status") == "draft")
editor.post(f"{url}/submit")
admin.post(f"{url}/approve")
r = admin.get("/content", params={"status": "approved", "platform": "instagram", "search": "after approval"})
check("filter and search", r, 200, r.json().get("total") == 1 and r.json()["counts"].get("approved") == 1)
check("editor cannot archive", editor.post(f"{url}/archive"), 403)
check("admin archives", admin.post(f"{url}/archive"), 200)
check("archived cannot be edited", admin.put(url, json=change), 409)
check("admin deletes archived", admin.delete(url), 204)
second = editor.post("/content/drafts", json=draft).json()["id"]
check("editor deletes own draft", editor.delete(f"/content/{second}"), 204)
admin.delete(f"/documents/{doc['id']}")