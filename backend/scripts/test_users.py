import secrets

import httpx

BASE = "http://127.0.0.1:8000/api/v1"
tag, password = secrets.token_hex(4), secrets.token_urlsafe(12)


def client():
    return httpx.Client(base_url=BASE, timeout=60)


def check(name, response, expected):
    result = "PASS" if response.status_code == expected else f"FAIL (got {response.status_code})"
    print(f"{result}: {name}")
    return response


def account(role):
    return {"full_name": f"Test {role}", "email": f"{role}-{tag}@example.com", "password": password}


def sign_in(c, role):
    c.post("/auth/login", json=account(role))


admin, editor, viewer, outsider, guest = (client() for _ in range(5))

admin.post("/auth/register", json=account("admin"))
sign_in(admin, "admin")
me = admin.get("/auth/me").json()

new_editor = check("Admin adds editor", admin.post("/users", json={**account("editor"), "role": "editor"}), 201).json()
new_viewer = check("Admin adds viewer", admin.post("/users", json={**account("viewer"), "role": "viewer"}), 201).json()
editor_url, viewer_url = f"/users/{new_editor['id']}", f"/users/{new_viewer['id']}"
sign_in(editor, "editor")
sign_in(viewer, "viewer")

check("Admin lists users", admin.get("/users", params={"search": tag}), 200)
check("Admin renames a user", admin.put(editor_url, json={"full_name": "Renamed Editor"}), 200)
check("Guest is blocked", guest.get("/users"), 401)
check("Editor cannot list users", editor.get("/users"), 403)
check("Viewer cannot add users", viewer.post("/users", json=account("extra")), 403)
check("Viewer cannot rename others", viewer.put(editor_url, json={"full_name": "Hacked"}), 403)
check("Viewer cannot promote itself", viewer.patch(f"{viewer_url}/role", json={"role": "admin"}), 403)
check("Admin cannot change own role", admin.patch(f"/users/{me['id']}/role", json={"role": "viewer"}), 400)
check("Admin cannot deactivate self", admin.delete(f"/users/{me['id']}"), 400)

outsider.post("/auth/register", json=account("outsider"))
sign_in(outsider, "outsider")
check("Other workspace cannot see user", outsider.get(editor_url), 404)

check("Admin assigns a role", admin.patch(f"{viewer_url}/role", json={"role": "editor"}), 200)
check("Admin deactivates", admin.patch(f"{editor_url}/status", json={"is_active": False}), 200)
check("Deactivated user is signed out", editor.get("/auth/me"), 401)
check("Admin reactivates", admin.patch(f"{editor_url}/status", json={"is_active": True}), 200)