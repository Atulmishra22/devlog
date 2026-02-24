"""
Utility helpers – auth decorators, response builders, validators.
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from flask import current_app, jsonify, request
from flask_security import current_user

# Re-export so callers only need to import from app.utils
__all__ = [
    "success", "error", "paginate",
    "login_required", "admin_required", "moderator_required", "mod_or_admin_required",
    "owner_required",
    "get_json_or_400", "require_fields",
]

# ---------------------------------------------------------------------------
# Response helpers
# ---------------------------------------------------------------------------

def success(data: Any = None, message: str = "OK", status: int = 200):
    payload: dict[str, Any] = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    return jsonify(payload), status


def error(message: str, status: int = 400, details: Any = None):
    payload: dict[str, Any] = {"success": False, "error": message}
    if details is not None:
        payload["details"] = details
    return jsonify(payload), status


def paginate(query, page: int, per_page: int, serializer: Callable):
    """Run a SQLAlchemy paginate and return a standard envelope."""
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        "items": [serializer(item) for item in pagination.items],
        "meta": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }


# ---------------------------------------------------------------------------
# Auth decorators  (thin wrappers around Flask-Security-Too)
# ---------------------------------------------------------------------------

def login_required(fn: Callable) -> Callable:
    """Require a valid auth token in the Authorization header."""

    @wraps(fn)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            return error("Authentication required", 401)
        if current_user.is_suspended:
            return error("Your account has been suspended.", 403)
        return fn(*args, **kwargs)

    return decorated


def admin_required(fn: Callable) -> Callable:
    """Require the 'admin' role."""

    @wraps(fn)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            return error("Authentication required", 401)
        if current_user.is_suspended:
            return error("Your account has been suspended.", 403)
        if not current_user.has_role("admin"):
            return error("Admin access required", 403)
        return fn(*args, **kwargs)

    return decorated


def moderator_required(fn: Callable) -> Callable:
    """Require the 'moderator' role."""

    @wraps(fn)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            return error("Authentication required", 401)
        if current_user.is_suspended:
            return error("Your account has been suspended.", 403)
        if not current_user.has_role("moderator"):
            return error("Moderator access required", 403)
        return fn(*args, **kwargs)

    return decorated


def mod_or_admin_required(fn: Callable) -> Callable:
    """Require 'moderator' OR 'admin' role."""

    @wraps(fn)
    def decorated(*args: Any, **kwargs: Any) -> Any:
        if not current_user.is_authenticated:
            return error("Authentication required", 401)
        if current_user.is_suspended:
            return error("Your account has been suspended.", 403)
        if not (current_user.has_role("admin") or current_user.has_role("moderator")):
            return error("Staff access required", 403)
        return fn(*args, **kwargs)

    return decorated


def owner_required(model_class, id_param: str = "project_id"):  # type: ignore[type-arg]
    """
    Decorator factory.  Checks that ``current_user`` owns the resource
    identified by *id_param* in the URL rule.

    Usage::

        @owner_required(Project, "project_id")
        def update_project(project_id):
            ...
    """

    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def decorated(*args: Any, **kwargs: Any) -> Any:
            if not current_user.is_authenticated:
                return error("Authentication required", 401)
            resource_id = kwargs.get(id_param)
            obj = model_class.query.get_or_404(resource_id)
            if obj.owner_id != current_user.id:
                return error("You are not the owner of this resource", 403)
            return fn(*args, **kwargs)

        return decorated

    return decorator


# ---------------------------------------------------------------------------
# Input validation helpers
# ---------------------------------------------------------------------------

def get_json_or_400() -> dict:
    """Return parsed JSON body or abort with 400."""
    data = request.get_json(silent=True)
    if data is None:
        raise ValueError("Request body must be valid JSON with Content-Type: application/json")
    return data


def require_fields(data: dict, *fields: str) -> list[str]:
    """Return list of missing required fields."""
    return [f for f in fields if not data.get(f)]
