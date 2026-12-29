ADMIN, EDITOR, VIEWER = "admin", "editor", "viewer"

VIEWER_PERMISSIONS = {"dashboard:view", "content:view_approved", "analytics:view"}
EDITOR_PERMISSIONS = VIEWER_PERMISSIONS | {"content:write", "documents:write", "publishing:manage"}
ADMIN_PERMISSIONS = EDITOR_PERMISSIONS | {"content:approve", "users:manage", "settings:manage", "documents:manage_all"}

ROLE_PERMISSIONS = {
    ADMIN: ADMIN_PERMISSIONS,
    EDITOR: EDITOR_PERMISSIONS,
    VIEWER: VIEWER_PERMISSIONS,
}


def has_permission(role: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())