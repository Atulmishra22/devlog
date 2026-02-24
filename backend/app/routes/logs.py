"""
Log entry routes  (progress updates for a project).
"""

from __future__ import annotations

from flask import Blueprint, current_app, request
from flask_security import current_user
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Comment, Log, Project, User
from app.utils import (
    error,
    get_json_or_400,
    login_required,
    paginate,
    require_fields,
    success,
)

logs_bp = Blueprint("logs", __name__)


# ---------------------------------------------------------------------------
# GET /api/logs/project/<project_id>  – list logs for a project
# ---------------------------------------------------------------------------
@logs_bp.get("/project/<int:project_id>")
def list_logs(project_id: int):
    project = Project.query.get_or_404(project_id)
    if not project.is_public:
        if not current_user.is_authenticated or project.owner_id != current_user.id:
            return error("This project is private.", 403)

    page = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("LOGS_PER_PAGE", 20)

    is_staff = current_user.is_authenticated and (
        current_user.has_role("admin") or current_user.has_role("moderator")
    )
    query = Log.query.filter_by(project_id=project_id)
    # Hide hidden entries from regular users (owner can still see their own)
    if not is_staff and not (current_user.is_authenticated and project.owner_id == current_user.id):
        query = query.filter_by(is_hidden=False)
    query = query.order_by(Log.created_at.desc())
    result = paginate(query, page, per_page, lambda l: l.to_dict())
    return success(result)


# ---------------------------------------------------------------------------
# POST /api/logs/project/<project_id>  – create log
# ---------------------------------------------------------------------------
@logs_bp.post("/project/<int:project_id>")
@login_required
def create_log(project_id: int):
    project = Project.query.get_or_404(project_id)
    if project.owner_id != current_user.id:
        return error("You don't own this project.", 403)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "content")
    if missing:
        return error("Log content is required.", 400)

    log = Log(
        title=data.get("title", "")[:200],
        content=data["content"],
        mood=data.get("mood"),
        project_id=project_id,
    )
    db.session.add(log)
    db.session.commit()

    return success(log.to_dict(), "Log entry created", 201)


# ---------------------------------------------------------------------------
# GET /api/logs/<log_id>
# ---------------------------------------------------------------------------
@logs_bp.get("/<int:log_id>")
def get_log(log_id: int):
    log = Log.query.options(
        joinedload(Log.project),
        selectinload(Log.comments).joinedload(Comment.author).selectinload(User.roles),
    ).get_or_404(log_id)
    project = log.project
    if not project.is_public:
        if not current_user.is_authenticated or project.owner_id != current_user.id:
            return error("This project is private.", 403)
    return success(log.to_dict(include_comments=True))


# ---------------------------------------------------------------------------
# PATCH /api/logs/<log_id>
# ---------------------------------------------------------------------------
@logs_bp.patch("/<int:log_id>")
@login_required
def update_log(log_id: int):
    log = Log.query.options(joinedload(Log.project)).get_or_404(log_id)
    if log.project.owner_id != current_user.id:
        return error("You don't own this log.", 403)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    for field in ("title", "content", "mood"):
        if field in data:
            setattr(log, field, data[field])

    db.session.commit()
    return success(log.to_dict(), "Log updated")


# ---------------------------------------------------------------------------
# DELETE /api/logs/<log_id>
# ---------------------------------------------------------------------------
@logs_bp.delete("/<int:log_id>")
@login_required
def delete_log(log_id: int):
    log = Log.query.options(joinedload(Log.project)).get_or_404(log_id)
    if log.project.owner_id != current_user.id:
        return error("You don't own this log.", 403)

    db.session.delete(log)
    db.session.commit()
    return success(message="Log entry deleted")
