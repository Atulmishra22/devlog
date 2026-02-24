"""
Comment routes.
"""

from __future__ import annotations

from flask import Blueprint, current_app, request
from flask_security import current_user
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Comment, Log, User
from app.utils import (
    error,
    get_json_or_400,
    login_required,
    paginate,
    require_fields,
    success,
)

comments_bp = Blueprint("comments", __name__)


# ---------------------------------------------------------------------------
# GET /api/comments/log/<log_id>
# ---------------------------------------------------------------------------
@comments_bp.get("/log/<int:log_id>")
def list_comments(log_id: int):
    log = Log.query.options(
        joinedload(Log.project)
    ).get_or_404(log_id)
    if not log.project.is_public:
        if not current_user.is_authenticated or log.project.owner_id != current_user.id:
            return error("This project is private.", 403)

    page = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("COMMENTS_PER_PAGE", 10)
    query = Comment.query.filter_by(log_id=log_id).options(
        joinedload(Comment.author).selectinload(User.roles)
    ).order_by(Comment.created_at.asc())
    result = paginate(query, page, per_page, lambda c: c.to_dict())
    return success(result)


# ---------------------------------------------------------------------------
# POST /api/comments/log/<log_id>
# ---------------------------------------------------------------------------
@comments_bp.post("/log/<int:log_id>")
@login_required
def create_comment(log_id: int):
    log = Log.query.options(
        joinedload(Log.project)
    ).get_or_404(log_id)
    if not log.project.is_public and log.project.owner_id != current_user.id:
        return error("Project not found.", 404)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "body")
    if missing:
        return error("Comment body is required.", 400)

    comment = Comment(
        body=data["body"],
        author_id=current_user.id,
        log_id=log_id,
    )
    db.session.add(comment)
    db.session.commit()
    return success(comment.to_dict(), "Comment posted", 201)


# ---------------------------------------------------------------------------
# PATCH /api/comments/<comment_id>
# ---------------------------------------------------------------------------
@comments_bp.patch("/<int:comment_id>")
@login_required
def update_comment(comment_id: int):
    comment = Comment.query.get_or_404(comment_id)
    if comment.author_id != current_user.id:
        return error("You can only edit your own comments.", 403)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    if "body" in data:
        comment.body = data["body"]

    db.session.commit()
    return success(comment.to_dict(), "Comment updated")


# ---------------------------------------------------------------------------
# DELETE /api/comments/<comment_id>
# ---------------------------------------------------------------------------
@comments_bp.delete("/<int:comment_id>")
@login_required
def delete_comment(comment_id: int):
    comment = Comment.query.options(
        joinedload(Comment.log).joinedload(Log.project)
    ).get_or_404(comment_id)
    is_owner = comment.author_id == current_user.id
    is_project_owner = comment.log.project.owner_id == current_user.id
    if not (is_owner or is_project_owner):
        return error("You can't delete this comment.", 403)

    db.session.delete(comment)
    db.session.commit()
    return success(message="Comment deleted")
