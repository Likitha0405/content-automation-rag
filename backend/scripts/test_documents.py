import io
import secrets

import docx
import httpx
import pymupdf

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)
TEXT = "Green Leaf Bakery sells fresh bread in Mysuru."


def client():
    return httpx.Client(base_url=BASE, timeout=90)


def check(name, ok):
    print(("PASS: " if ok else "FAIL: ") + name)


def account(name):
    return {"full_name": f"Test {name}", "email": f"{name}-{tag}@example.com", "password": password}


def sign_in(c, name):
    c.post("/auth/login", json=account(name))


def upload(c, name, data):
    return c.post("/documents/upload", files={"file": (name, data)})


def make_pdf(text):
    pdf = pymupdf.open()
    page = pdf.new_page()
    if text:
        page.insert_text((72, 72), text)
    return pdf.tobytes()


def make_docx(text):
    buffer = io.BytesIO()
    document = docx.Document()
    document.add_paragraph(text)
    document.save(buffer)
    return buffer.getvalue()


admin, editor, other, viewer, outsider, guest = (client() for _ in range(6))
for c, name in ((admin, "docadmin"), (outsider, "outsider")):
    c.post("/auth/register", json=account(name))
    sign_in(c, name)
for c, name, role in ((editor, "editor", "editor"), (other, "other", "editor"), (viewer, "viewer", "viewer")):
    admin.post("/users", json={**account(name), "role": role})
    sign_in(c, name)

ids = []
for name, data in (("a.pdf", make_pdf(TEXT)), ("b.docx", make_docx(TEXT)), ("c.txt", TEXT.encode())):
    r = upload(editor, name, data)
    check(f"upload {name}", r.status_code == 201 and r.json()["status"] == "ready")
    ids.append(r.json().get("id"))
    text = editor.get(f"/documents/{ids[-1]}/text").json().get("text", "")
    check(f"text of {name}", "Green Leaf Bakery" in text)

check("unsupported type rejected", upload(editor, "x.exe", b"MZ123").status_code == 415)
check("fake PDF rejected", upload(editor, "x.pdf", b"hello").status_code == 415)
check("oversized file rejected", upload(editor, "x.txt", b"a" * (11 * 1024 * 1024)).status_code == 413)
check("empty file rejected", upload(editor, "x.txt", b"").status_code == 400)
r = upload(editor, "blank.pdf", make_pdf(""))
check("blank PDF marked failed", r.status_code == 201 and r.json()["status"] == "failed")

url = f"/documents/{ids[0]}"
check("owner sees 4 documents", editor.get("/documents").json()["total"] == 4)
check("filter by type", editor.get("/documents", params={"file_type": "txt"}).json()["total"] == 1)
check("details have word count", editor.get(url).json().get("word_count", 0) > 0)
check("other editor sees none", other.get("/documents").json()["total"] == 0)
check("other editor gets 404", other.get(f"{url}/text").status_code == 404)
check("other editor cannot delete", other.delete(url).status_code == 404)
check("admin can read it", admin.get(f"{url}/text").status_code == 200)
check("other workspace gets 404", outsider.get(url).status_code == 404)
check("viewer gets 403", viewer.get("/documents").status_code == 403)
check("guest gets 401", guest.get("/documents").status_code == 401)

check("owner deletes", editor.delete(url).status_code == 204)
check("deleted document is gone", editor.get(url).status_code == 404)
for item in admin.get("/documents", params={"page_size": 50}).json()["items"]:
    admin.delete(f"/documents/{item['id']}")
check("cleanup", admin.get("/documents").json()["total"] == 0)