from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import ServiceError
from app.core.permissions import has_permission
from app.core.platforms import PLATFORMS, clean_hashtags, compose, post_length
from app.models import AuditLog, GeneratedContent, User


def _visible(actor: User) -> list:
    filters = [GeneratedContent.team_id == actor.team_id]
    if has_permission(actor.role, "content:approve"):  # admin sees everything here
        return filters
    approved = GeneratedContent.status == "approved"
    if has_permission(actor.role, "content:write"):  # editor: own plus approved
        return filters + [or_(GeneratedContent.created_by == actor.id, approved)]
    return filters + [approved]  # viewer


def allowed_actions(actor: User, item: GeneratedContent) -> list[str]:
    """The one place that decides who can do what, in which status."""
    admin = has_permission(actor.role, "content:approve")
    mine = has_permission(actor.role, "content:write") and item.created_by == actor.id
    status = item.status
    rules = {
        "edit": (admin and status != "archived") or (mine and status in ("draft", "rejected", "approved")),
        "submit": status in ("draft", "rejected") and (admin or mine),
        "approve": admin and status == "pending_approval",
        "reject": admin and status == "pending_approval",
        "archive": admin and status == "approved",
        "delete": (admin and status != "approved") or (mine and status in ("draft", "rejected")),
    }
    return [action for action, allowed in rules.items() if allowed]


def _name(db: Session, user_id: int | None) -> str:
    user = db.get(User, user_id) if user_id else None
    return user.profile.full_name if user and user.profile else ""


def to_dict(db: Session, actor: User, item: GeneratedContent) -> dict:
    return {
        "id": item.id, "platform": item.platform, "content_type": item.content_type,
        "objective": item.objective, "audience": item.audience, "tone": item.tone,
        "topic": item.topic, "title": item.headline or item.topic, "content": item.body,
        "original_content": item.original_body, "hashtags": (item.hashtags or "").split(),
        "call_to_action": item.call_to_action or "", "status": item.status,
        "sources": item.sources, "author": _name(db, item.created_by),
        "reviewer": _name(db, item.reviewed_by), "reviewed_at": item.reviewed_at,
        "rejection_reason": item.rejection_reason, "created_at": item.created_at,
        "updated_at": item.updated_at, "actions": allowed_actions(actor, item),
        "character_limit": PLATFORMS[item.platform].max_chars,
    }


def get_item(db: Session, actor: User, content_id: int, lock: bool = False) -> GeneratedContent:
    query = select(GeneratedContent).where(GeneratedContent.id == content_id, *_visible(actor))
    if lock:  # stops two people changing the same post at once
        query = query.with_for_update()
    item = db.scalar(query)
    if item is None:
        raise ServiceError(404, "Content not found")
    return item


def _require(actor: User, item: GeneratedContent, action: str) -> None:
    if action in allowed_actions(actor, item):
        return
    admin = has_permission(actor.role, "content:approve")
    mine = has_permission(actor.role, "content:write") and item.created_by == actor.id
    if not admin and (action in ("approve", "reject", "archive") or not mine):
        raise ServiceError(403, "You do not have permission to do this")
    raise ServiceError(409, f"You cannot {action} content that is {item.status.replace('_', ' ')}")


def _log(db: Session, actor: User, item: GeneratedContent, action: str) -> None:
    db.add(AuditLog(team_id=actor.team_id, actor_id=actor.id, target_user_id=item.created_by,
                    action=action, details={"content_id": item.id}))


def _clear_review(item: GeneratedContent) -> None:
    item.reviewed_by = item.reviewed_at = item.approved_by = None


def list_content(db: Session, actor: User, platform, status, content_type,
                 search: str, sort: str, page: int, size: int) -> dict:
    base = _visible(actor)
    counts = dict(db.execute(select(GeneratedContent.status, func.count())
                             .where(*base).group_by(GeneratedContent.status)).all())
    filters = list(base)
    if platform:
        filters.append(GeneratedContent.platform == platform)
    if status:
        filters.append(GeneratedContent.status == status)
    if content_type:
        filters.append(GeneratedContent.content_type == content_type)
    if search.strip():
        word = search.strip()
        filters.append(or_(*[column.icontains(word, autoescape=True) for column in
                             (GeneratedContent.headline, GeneratedContent.topic, GeneratedContent.body)]))
    order = GeneratedContent.updated_at if sort == "updated" else GeneratedContent.created_at
    total = db.scalar(select(func.count(GeneratedContent.id)).where(*filters))
    items = db.scalars(select(GeneratedContent).where(*filters)
                       .order_by(order.desc(), GeneratedContent.id.desc())
                       .offset((page - 1) * size).limit(size)).all()
    return {"items": [to_dict(db, actor, i) for i in items], "total": total,
            "page": page, "page_size": size, "counts": counts}


def update(db: Session, actor: User, content_id: int, data) -> dict:
    item = get_item(db, actor, content_id, lock=True)
    _require(actor, item, "edit")
    platform = PLATFORMS[item.platform]
    tags = clean_hashtags(data.hashtags, platform.max_hashtags)
    text = data.content.strip()
    if not text:
        raise ServiceError(422, "Post text cannot be empty")
    if post_length(item.platform, compose(text, data.call_to_action, tags)) > platform.max_chars:
        raise ServiceError(422, f"Too long for {platform.name}. The limit is {platform.max_chars}")
    new = (data.title.strip(), text, " ".join(tags), data.call_to_action.strip())
    if new != (item.headline or "", item.body, item.hashtags or "", item.call_to_action or ""):
        item.headline, item.body, item.hashtags, item.call_to_action = new
        if item.status in ("approved", "rejected"):  # changed text needs a new review
            item.status = "draft"
            _clear_review(item)
    db.commit()
    db.refresh(item)
    return to_dict(db, actor, item)


def change_status(db: Session, actor: User, content_id: int, action: str, reason: str = "") -> dict:
    item = get_item(db, actor, content_id, lock=True)
    _require(actor, item, action)
    if action == "submit":
        item.status, item.rejection_reason = "pending_approval", None
        _clear_review(item)
    elif action == "archive":
        item.status = "archived"
    else:  # approve or reject
        item.status = "approved" if action == "approve" else "rejected"
        item.reviewed_by, item.reviewed_at = actor.id, func.now()
        item.approved_by = actor.id if action == "approve" else None
        item.rejection_reason = reason if action == "reject" else None
    _log(db, actor, item, f"content_{action}")
    db.commit()
    db.refresh(item)
    return to_dict(db, actor, item)


def delete(db: Session, actor: User, content_id: int) -> None:
    item = get_item(db, actor, content_id, lock=True)
    _require(actor, item, "delete")
    _log(db, actor, item, "content_delete")
    db.delete(item)
    db.commit()