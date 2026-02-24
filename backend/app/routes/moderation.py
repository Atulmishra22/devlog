"""
Moderation routes.
Accessible to both 'moderator' and 'admin' roles.
"""

from __future__ import annotations

from datetime import datetime, timezone

from flask import Blueprint, request
from flask_security import current_user

from app.extensions import db
from app.models import Comment, Log, Project
from app.utils import (
    error,
    get_json_or_400,
    mod_or_admin_required,
    paginate,
    success,
)

mod_bp = Blueprint("moderation", __name__)


# ---------------------------------------------------------------------------
# GET /api/moderation/queue  – hidden logs + recent flagged activity
# ---------------------------------------------------------------------------
@mod_bp.get("/queue")
@mod_or_admin_required
def moderation_queue():
    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 50)

    hidden_logs = Log.query.filter_by(is_hidden=True).order_by(Log.hidden_at.desc())
    result = paginate(hidden_logs, page, per_page, lambda l: {
        **l.to_dict(),
        "project_title": l.project.title if l.project else None,
        "owner_username": l.project.owner.username if l.project and l.project.owner else None,
    })
    return success(result)


# ---------------------------------------------------------------------------
# GET /api/moderation/logs  – recent logs for review
# ---------------------------------------------------------------------------
@mod_bp.get("/logs")
@mod_or_admin_required
def recent_logs():
    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 50)

    query = Log.query.order_by(Log.created_at.desc())
    result = paginate(query, page, per_page, lambda l: {
        **l.to_dict(),
        "project_title": l.project.title if l.project else None,
        "owner_username": l.project.owner.username if l.project and l.project.owner else None,
    })
    return success(result)


# ---------------------------------------------------------------------------
# GET /api/moderation/comments  – recent comments for review
# ---------------------------------------------------------------------------
@mod_bp.get("/comments")
@mod_or_admin_required
def recent_comments():
    page     = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 50)

    query = Comment.query.order_by(Comment.created_at.desc())
    result = paginate(query, page, per_page, lambda c: {
        **c.to_dict(),
        "project_id": c.log.project_id if c.log else None,
        "project_title": c.log.project.title if c.log and c.log.project else None,
    })
    return success(result)


# ---------------------------------------------------------------------------
# POST /api/moderation/logs/<id>/hide
# ---------------------------------------------------------------------------
@mod_bp.post("/logs/<int:log_id>/hide")
@mod_or_admin_required
def hide_log(log_id: int):
    log = Log.query.get_or_404(log_id)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    log.is_hidden = True
    log.hidden_reason = data.get("reason", "Removed by moderation team.")
    log.hidden_at = datetime.now(timezone.utc)
    db.session.commit()
    return success(log.to_dict(), "Log hidden")


# ---------------------------------------------------------------------------
# POST /api/moderation/logs/<id>/unhide
# ---------------------------------------------------------------------------
@mod_bp.post("/logs/<int:log_id>/unhide")
@mod_or_admin_required
def unhide_log(log_id: int):
    log = Log.query.get_or_404(log_id)
    log.is_hidden = False
    log.hidden_reason = None
    log.hidden_at = None
    db.session.commit()
    return success(log.to_dict(), "Log restored")


# ---------------------------------------------------------------------------
# DELETE /api/moderation/logs/<id>
# ---------------------------------------------------------------------------
@mod_bp.delete("/logs/<int:log_id>")
@mod_or_admin_required
def mod_delete_log(log_id: int):
    log = Log.query.get_or_404(log_id)
    db.session.delete(log)
    db.session.commit()
    return success(message="Log deleted by moderation")


# ---------------------------------------------------------------------------
# DELETE /api/moderation/comments/<id>
# ---------------------------------------------------------------------------
@mod_bp.delete("/comments/<int:comment_id>")
@mod_or_admin_required
def mod_delete_comment(comment_id: int):
    comment = Comment.query.get_or_404(comment_id)
    db.session.delete(comment)
    db.session.commit()
    return success(message="Comment deleted by moderation")
