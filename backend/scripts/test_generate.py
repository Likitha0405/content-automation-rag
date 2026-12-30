import secrets
import sys
from pathlib import Path

import httpx
from sqlalchemy import inspect

from app.core.database import engine

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)


def check(name, ok):
    print(("PASS: " if ok else "FAIL: ") + name)


def account(name):
    return {"full_name": f"Test {name}", "email": f"{name}-{tag}@example.com", "password": password}


columns = {c["name"] for c in inspect(engine).get_columns("generated_content")}
check("new database columns", {"objective", "audience", "headline"} <= columns)

admin, editor, other, viewer, guest = (httpx.Client(base_url=BASE, timeout=180) for _ in range(5))
admin.post("/auth/register", json=account("genadmin"))
admin.post("/auth/login", json=account("genadmin"))
for c, name, role in ((editor, "geneditor", "editor"), (other, "genother", "editor"), (viewer, "genviewer", "viewer")):
    admin.post("/users", json={**account(name), "role": role})
    c.post("/auth/login", json=account(name))

path = Path(sys.argv[1]) / "sample_business.txt"
doc = editor.post("/documents/upload", files={"file": (path.name, path.read_bytes())}).json()
ask = {"platform": "instagram", "topic": "Simple daily-care routine", "objective": "educational",
       "audience": "working professionals", "tone": "friendly",
       "content_type": "educational_post", "variations": 2}

check("other editor generates nothing", other.post("/content/generate", json=ask).json()["generated_content"] == [])
check("viewer gets 403", viewer.post("/content/generate", json=ask).status_code == 403)
check("guest gets 401", guest.post("/content/generate", json=ask).status_code == 401)
check("too many variations rejected", editor.post("/content/generate", json={**ask, "variations": 9}).status_code == 422)

r = editor.post("/content/generate", json=ask)
body = r.json()
items = body.get("generated_content", [])
check("two variations with sources", len(items) == 2 and bool(body.get("sources")))
print("Status:", r.status_code, "|", body.get("message"))
for item in items:
    print(f"\n--- {item['headline']} ({item['character_count']} characters)")
    print(item["content"], "\nCTA:", item["call_to_action"], "\n", item["hashtags"])
    print("Warnings:", item["warnings"])
admin.delete(f"/documents/{doc['id']}")