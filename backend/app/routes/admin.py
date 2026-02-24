"""
Admin-only routes.
All endpoints require the 'admin' role.
"""

from __future__ import annotations

from datetime import datetime, timezone

from flask import Blueprint, request
from flask_security import current_user
from sqlalchemy.orm import selectinload

from app.extensions import db
from app.models import Announcement, Comment, Log, Project, User
from app.utils import (
    admin_required,
    error,
    get_json_or_400,
    paginate,
    success,
)

admin_bp = Blueprint("admin", __name__)


# ---------------------------------------------------------------------------
# GET /api/admin/stats
# ---------------------------------------------------------------------------
@admin_bp.get("/stats")
@admin_required
def stats():
    total_users     = User.query.count()
    active_users    = User.query.filter_by(active=True, is_suspended=False).count()
    suspended_users = User.query.filter_by(is_suspended=True).count()
    total_projects  = Project.query.count()
    public_projects = Project.query.filter_by(is_public=True).count()
    total_logs      = Log.query.count()
    hidden_logs     = Log.query.filter_by(is_hidden=True).count()
    total_comments  = Comment.query.count()

    return success({
        "users": {
            "total": total_users,
            "active": active_users,
            "suspended": suspended_users,
        },
        "projects": {
            "total": total_projects,
            "public": public_projects,
        },
        "logs": {
            "total": total_logs,
            "hidden": hidden_logs,
        },
        "comments": {
            "total": total_comments,
        },
    })


# ---------------------------------------------------------------------------
# GET /api/admin/users  – paginated + searchable user list
# ---------------------------------------------------------------------------
@admin_bp.get("/users")
@admin_required
def list_users():
    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    q        = request.args.get("q", "").strip()
    role     = request.args.get("role", "").strip()

    query = User.query.options(selectinload(User.roles))
    if q:
        query = query.filter(
            User.username.ilike(f"%{q}%") | User.email.ilike(f"%{q}%")
        )

    query = query.order_by(User.created_at.desc())
    result = paginate(query, page, per_page, lambda u: u.to_admin_dict())
    return success(result)


# ---------------------------------------------------------------------------
# PATCH /api/admin/users/<id>/suspend
# ---------------------------------------------------------------------------
@admin_bp.patch("/users/<int:user_id>/suspend")
@admin_required
def suspend_user(user_id: int):
    if user_id == current_user.id:
        return error("You cannot suspend yourself.", 400)

    user = User.query.get_or_404(user_id)
    if user.has_role("admin"):
        return error("Cannot suspend another admin.", 403)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    user.is_suspended = True
    user.suspended_at = datetime.now(timezone.utc)
    user.suspended_reason = data.get("reason", "Suspended by admin.")
    db.session.commit()
    return success(user.to_admin_dict(), "User suspended")


# ---------------------------------------------------------------------------
# PATCH /api/admin/users/<id>/activate
# ---------------------------------------------------------------------------
@admin_bp.patch("/users/<int:user_id>/activate")
@admin_required
def activate_user(user_id: int):
    user = User.query.get_or_404(user_id)
    user.is_suspended = False
    user.suspended_at = None
    user.suspended_reason = None
    user.active = True
    db.session.commit()
    return success(user.to_admin_dict(), "User activated")


# ---------------------------------------------------------------------------
# DELETE /api/admin/users/<id>
# ---------------------------------------------------------------------------
@admin_bp.delete("/users/<int:user_id>")
@admin_required
def delete_user(user_id: int):
    if user_id == current_user.id:
        return error("You cannot delete yourself.", 400)

    user = User.query.get_or_404(user_id)
    if user.has_role("admin"):
        return error("Cannot delete another admin.", 403)

    db.session.delete(user)
    db.session.commit()
    return success(message="User deleted")


# ---------------------------------------------------------------------------
# PATCH /api/admin/users/<id>/set-role
# ---------------------------------------------------------------------------
@admin_bp.patch("/users/<int:user_id>/set-role")
@admin_required
def set_user_role(user_id: int):
    from app.extensions import db as _db  # noqa
    from flask import current_app

    user = User.query.get_or_404(user_id)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    role_name = data.get("role", "").strip()
    if role_name not in ("user", "moderator"):
        return error("Role must be 'user' or 'moderator'.", 400)

    ds = current_app.user_datastore
    # Remove non-admin roles and apply new one
    for r in list(user.roles):
        if r.name != "admin":
            ds.remove_role_from_user(user, r)
    ds.add_role_to_user(user, role_name)
    db.session.commit()

    return success(user.to_admin_dict(), f"Role set to '{role_name}'")


# ---------------------------------------------------------------------------
# DELETE /api/admin/projects/<id>  – remove any project
# ---------------------------------------------------------------------------
@admin_bp.delete("/projects/<int:project_id>")
@admin_required
def admin_delete_project(project_id: int):
    project = Project.query.get_or_404(project_id)
    db.session.delete(project)
    db.session.commit()
    return success(message="Project deleted by admin")


# ---------------------------------------------------------------------------
# DELETE /api/admin/logs/<id>  – remove any log
# ---------------------------------------------------------------------------
@admin_bp.delete("/logs/<int:log_id>")
@admin_required
def admin_delete_log(log_id: int):
    log = Log.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    return success(message="Log deleted by admin")


# ---------------------------------------------------------------------------
# DELETE /api/admin/comments/<id>  – remove any comment
# ---------------------------------------------------------------------------
@admin_bp.delete("/comments/<int:comment_id>")
@admin_required
def admin_delete_comment(comment_id: int):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    return success(message="Comment deleted by admin")


# ---------------------------------------------------------------------------
# Announcements
# ---------------------------------------------------------------------------
@admin_bp.get("/announcements")
def list_announcements():
    """Public — anyone can read active announcements."""
    items = (
        Announcement.query
        .filter_by(is_active=True)
        .order_by(Announcement.created_at.desc())
        .limit(5)
        .all()
    )
    return success([a.to_dict() for a in items])


@admin_bp.post("/announcements")
@admin_required
def create_announcement():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    if not data.get("title") or not data.get("body"):
        return error("Title and body are required.", 400)

    ann = Announcement(
        title=data["title"].strip()[:200],
        body=data["body"].strip(),
        is_active=data.get("is_active", True),
        author_id=current_user.id,
    )
    db.session.add(ann)
    db.session.commit()
    return success(ann.to_dict(), "Announcement posted", 201)


@admin_bp.delete("/announcements/<int:ann_id>")
@admin_required
def delete_announcement(ann_id: int):
    ann = Announcement.query.get_or_404(ann_id)
    db.session.delete(ann)
    db.session.commit()
    return success(message="Announcement deleted")
