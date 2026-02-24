"""
Public user profile routes.
"""

from __future__ import annotations

from flask import Blueprint
from sqlalchemy.orm import joinedload, selectinload

from app.models import Project, User
from app.utils import error, success

users_bp = Blueprint("users", __name__)


@users_bp.get("/<string:username>")
def get_user_profile(username: str):
    user = User.query.options(
        joinedload(User.roles)
    ).filter_by(username=username).first_or_404()
    public_projects = (
        Project.query.filter_by(owner_id=user.id, is_public=True)
        .order_by(Project.updated_at.desc())
        .all()
    )
    data = user.to_public_dict()
    data["projects"] = [p.to_dict() for p in public_projects]
    return success(data)


@users_bp.get("/")
def list_users():
    """Optional – leaderboard / member list."""
    users = User.query.options(
        selectinload(User.roles)
    ).filter_by(active=True).order_by(User.created_at.desc()).limit(50).all()
    return success([u.to_public_dict() for u in users])
