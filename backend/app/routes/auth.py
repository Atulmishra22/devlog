"""
Auth routes – Register, Login, Logout, Profile update
Uses Flask-Security-Too token authentication (Bearer token in header).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from flask import Blueprint, current_app, request
from flask_security import current_user, verify_password
from flask_security.utils import hash_password, login_user, logout_user

from app.extensions import db
from app.models import User
from app.utils import error, get_json_or_400, login_required, require_fields, success

auth_bp = Blueprint("auth", __name__)


# ---------------------------------------------------------------------------
# POST /api/auth/register
# ---------------------------------------------------------------------------
@auth_bp.post("/register")
def register():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "username", "email", "password")
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", 400)

    username: str = data["username"].strip()
    email: str = data["email"].strip().lower()
    password: str = data["password"]

    # Validate length
    if len(username) < 3 or len(username) > 64:
        return error("Username must be 3–64 characters.", 400)
    if len(password) < current_app.config.get("SECURITY_PASSWORD_LENGTH_MIN", 8):
        return error("Password must be at least 8 characters.", 400)
    if len(password) > 1000:
        return error("Password must not exceed 1000 characters.", 400)

    # Uniqueness checks
    if User.query.filter_by(email=email).first():
        return error("An account with that email already exists.", 409)
    if User.query.filter_by(username=username).first():
        return error("Username is already taken.", 409)

    ds = current_app.user_datastore
    user = ds.create_user(
        username=username,
        email=email,
        password=hash_password(password),
        fs_uniquifier=uuid.uuid4().hex,
        active=True,
        confirmed_at=datetime.now(timezone.utc),
    )
    ds.add_role_to_user(user, "user")
    db.session.commit()

    return success(user.to_public_dict(), "Account created successfully", 201)


# ---------------------------------------------------------------------------
# POST /api/auth/login
# ---------------------------------------------------------------------------
@auth_bp.post("/login")
def login():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "email", "password")
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", 400)

    email = data["email"].strip().lower()
    password = data["password"]

    # DoS guard – bcrypt_sha256 handles any length, but cap input at 1000 chars.
    if len(password) > 1000:
        return error("Invalid email or password.", 401)

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password):
        return error("Invalid email or password.", 401)

    if not user.active:
        return error("Your account has been deactivated.", 403)

    if user.is_suspended:
        reason = user.suspended_reason or "Contact support for details."
        return error(f"Your account has been suspended. {reason}", 403)

    # Update last_login
    user.last_login_at = datetime.now(timezone.utc)
    db.session.commit()

    # Flask-Security-Too generates an auth token via get_auth_token()
    login_user(user)
    token = user.get_auth_token()

    return success(
        {
            "token": token,
            "user": user.to_public_dict(),
        },
        "Login successful",
    )


# ---------------------------------------------------------------------------
# POST /api/auth/logout
# ---------------------------------------------------------------------------
@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return success(message="Logged out successfully")


# ---------------------------------------------------------------------------
# GET /api/auth/me
# ---------------------------------------------------------------------------
@auth_bp.get("/me")
@login_required
def me():
    return success(current_user.to_public_dict())


# ---------------------------------------------------------------------------
# PATCH /api/auth/me  – update bio / avatar
# ---------------------------------------------------------------------------
@auth_bp.patch("/me")
@login_required
def update_me():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    user: User = current_user._get_current_object()  # type: ignore[attr-defined]

    if "bio" in data:
        user.bio = data["bio"][:500] if data["bio"] else None
    if "avatar_url" in data:
        user.avatar_url = data["avatar_url"][:512] if data["avatar_url"] else None
    if "username" in data:
        new_name = data["username"].strip()
        if new_name != user.username:
            if User.query.filter_by(username=new_name).first():
                return error("Username is already taken.", 409)
            user.username = new_name

    db.session.commit()
    return success(user.to_public_dict(), "Profile updated")


# ---------------------------------------------------------------------------
# POST /api/auth/change-password
# ---------------------------------------------------------------------------
@auth_bp.post("/change-password")
@login_required
def change_password():
    try:
        data = get_json_or_400()
    except ValueError as exc:
        return error(str(exc), 400)

    missing = require_fields(data, "current_password", "new_password")
    if missing:
        return error(f"Missing required fields: {', '.join(missing)}", 400)

    user: User = current_user._get_current_object()  # type: ignore[attr-defined]
    cur_pwd = data["current_password"]
    if len(cur_pwd) > 1000 or not verify_password(cur_pwd, user.password):
        return error("Current password is incorrect.", 401)

    min_len = current_app.config.get("SECURITY_PASSWORD_LENGTH_MIN", 8)
    new_pwd = data["new_password"]
    if len(new_pwd) < min_len:
        return error(f"New password must be at least {min_len} characters.", 400)
    if len(new_pwd) > 1000:
        return error("Password must not exceed 1000 characters.", 400)

    user.password = hash_password(new_pwd)
    # Rotate fs_uniquifier to invalidate old tokens
    user.fs_uniquifier = uuid.uuid4().hex
    db.session.commit()

    return success(message="Password changed. Please log in again.")
