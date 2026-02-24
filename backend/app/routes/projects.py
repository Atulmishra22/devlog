"""
Project CRUD routes.
"""

from __future__ import annotations

from flask import Blueprint, current_app, request
from flask_security import current_user
from sqlalchemy.orm import joinedload, selectinload

from app.extensions import db
from app.models import Log, Project, Star, User
from app.utils import (
    error,
    get_json_or_400,
    login_required,
    paginate,
    require_fields,
    success,
)

projects_bp = Blueprint("projects", __name__)


# ---------------------------------------------------------------------------
# GET /api/projects  – public feed (paginated, filterable)
# ---------------------------------------------------------------------------
@projects_bp.get("/")
def list_projects():
    page = request.args.get("page", 1, type=int)
    per_page = current_app.config.get("PROJECTS_PER_PAGE", 12)
    search = request.args.get("q", "").strip()
    tech = request.args.get("tech", "").strip()
    status = request.args.get("status", "").strip()

    query = Project.query.filter_by(is_public=True).options(
        joinedload(Project.owner).selectinload(User.roles),
    )

    if search:
        query = query.filter(
            Project.title.ilike(f"%{search}%")
            | Project.description.ilike(f"%{search}%")  # type: ignore[operator]
        )
    if tech:
        query = query.filter(Project.tech_stack.ilike(f"%{tech}%"))
    if status:
        query = query.filter_by(status=status)

    query = query.order_by(Project.updated_at.desc())

    uid = current_user.id if current_user.is_authenticated else None
    result = paginate(
        query, page, per_page,
        lambda p: p.to_dict(starred_by=uid)
    )
    return success(result)


# ---------------------------------------------------------------------------
# GET /api/projects/mine  – owner's own projects
# ---------------------------------------------------------------------------
@projects_bp.get("/mine")
@login_required
def my_projects():
    page = request.args.get("page", 1, type=int)
    default_per_page = current_app.config.get("PROJECTS_PER_PAGE", 12)
    per_page = min(request.args.get("per_page", default_per_page, type=int), 100)

    query = Project.query.filter_by(owner_id=current_user.id).options(
        joinedload(Project.owner).selectinload(User.roles),
    ).order_by(
        Project.updated_at.desc()
    )
    result = paginate(query, page, per_page, lambda p: p.to_dict(starred_by=current_user.id))
    return success(result)


# ---------------------------------------------------------------------------
# POST /api/projects  – create
# ---------------------------------------------------------------------------
@projects_bp.post("/")
@login_required
def create_project():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "title")
    if missing:
        return error("Project title is required.", 400)

    tech_stack = data.get("tech_stack")
    if isinstance(tech_stack, list):
        tech_stack = ", ".join(tech_stack)

    project = Project(
        title=data["title"].strip()[:140],
        description=data.get("description", ""),
        tech_stack=tech_stack,
        repo_url=data.get("repo_url"),
        live_url=data.get("live_url"),
        is_public=data.get("is_public", True),
        status=data.get("status", "active"),
        owner_id=current_user.id,
    )
    db.session.add(project)
    db.session.commit()

    return success(project.to_dict(starred_by=current_user.id), "Project created", 201)


# ---------------------------------------------------------------------------
# GET /api/projects/<id>
# ---------------------------------------------------------------------------
@projects_bp.get("/<int:project_id>")
def get_project(project_id: int):
    project = Project.query.options(
        joinedload(Project.owner).selectinload(User.roles),
        selectinload(Project.logs),
    ).filter(Project.id == project_id).first_or_404()
    if not project.is_public:
        if not current_user.is_authenticated or project.owner_id != current_user.id:
            return error("This project is private.", 403)

    uid = current_user.id if current_user.is_authenticated else None
    return success(project.to_dict(include_logs=True, starred_by=uid))


# ---------------------------------------------------------------------------
# PATCH /api/projects/<id>
# ---------------------------------------------------------------------------
@projects_bp.patch("/<int:project_id>")
@login_required
def update_project(project_id: int):
    project = Project.query.get_or_404(project_id)
    if project.owner_id != current_user.id:
        return error("You don't own this project.", 403)

    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    for field in ("title", "description", "repo_url", "live_url", "status"):
        if field in data:
            setattr(project, field, data[field])

    if "tech_stack" in data:
        ts = data["tech_stack"]
        project.tech_stack = ", ".join(ts) if isinstance(ts, list) else ts

    if "is_public" in data:
        project.is_public = bool(data["is_public"])

    db.session.commit()
    return success(project.to_dict(starred_by=current_user.id), "Project updated")


# ---------------------------------------------------------------------------
# DELETE /api/projects/<id>
# ---------------------------------------------------------------------------
@projects_bp.delete("/<int:project_id>")
@login_required
def delete_project(project_id: int):
    project = Project.query.get_or_404(project_id)
    if project.owner_id != current_user.id:
        return error("You don't own this project.", 403)

    db.session.delete(project)
    db.session.commit()
    return success(message="Project deleted")


# ---------------------------------------------------------------------------
# POST /api/projects/<id>/star  – toggle star
# ---------------------------------------------------------------------------
@projects_bp.post("/<int:project_id>/star")
@login_required
def toggle_star(project_id: int):
    project = Project.query.get_or_404(project_id)
    if not project.is_public and project.owner_id != current_user.id:
        return error("Project not found.", 404)

    existing = Star.query.filter_by(
        user_id=current_user.id, project_id=project_id
    ).first()

    if existing:
        db.session.delete(existing)
        db.session.commit()
        return success({"starred": False, "star_count": project.star_count}, "Unstarred")
    else:
        star = Star(user_id=current_user.id, project_id=project_id)
        db.session.add(star)
        db.session.commit()
        return success({"starred": True, "star_count": project.star_count}, "Starred")
