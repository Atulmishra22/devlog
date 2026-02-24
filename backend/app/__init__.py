"""
DevLog – Application Factory
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import click
from flask import Flask, jsonify
from flask_security import SQLAlchemyUserDatastore, hash_password


from app.extensions import cors, db, mail, migrate, security
from config import get_config


def create_app(env: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(env))

    # ── Register extensions ───────────────────────────────────────────────
    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=app.config["CORS_SUPPORTS_CREDENTIALS"],
        expose_headers=["Content-Type", "Authorization", "X-Auth-Token"],
        allow_headers=["Content-Type", "Authorization", "X-Auth-Token"],
    )

    # ── Flask-Security-Too ────────────────────────────────────────────────
    from app.models import Role, User  # noqa: PLC0415

    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(
        app,
        user_datastore,
        register_blueprint=False,   # We register our own auth routes
    )
    app.user_datastore = user_datastore  # type: ignore[attr-defined]

    # ── Register blueprints ───────────────────────────────────────────────
    from app.routes.auth import auth_bp          # noqa: PLC0415
    from app.routes.projects import projects_bp  # noqa: PLC0415
    from app.routes.logs import logs_bp          # noqa: PLC0415
    from app.routes.comments import comments_bp  # noqa: PLC0415
    from app.routes.users import users_bp        # noqa: PLC0415
    from app.routes.admin import admin_bp        # noqa: PLC0415
    from app.routes.moderation import mod_bp     # noqa: PLC0415

    app.register_blueprint(auth_bp,     url_prefix="/api/auth")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(logs_bp,     url_prefix="/api/logs")
    app.register_blueprint(comments_bp, url_prefix="/api/comments")
    app.register_blueprint(users_bp,    url_prefix="/api/users")
    app.register_blueprint(admin_bp,    url_prefix="/api/admin")
    app.register_blueprint(mod_bp,      url_prefix="/api/moderation")

    # ── Create tables + seed on first run ─────────────────────────────────
    with app.app_context():
        db.create_all()                          # idempotent: creates missing tables only
        _seed_roles(user_datastore)
        _seed_default_admin(app, user_datastore)

    # ── CLI commands ──────────────────────────────────────────────────────
    _register_cli(app, user_datastore)

    # ── Global error handlers ─────────────────────────────────────────────
    _register_error_handlers(app)

    return app


def _seed_roles(datastore: SQLAlchemyUserDatastore) -> None:
    """Create default roles if they don't exist yet."""
    for name, desc in [
        ("admin", "Full platform access"),
        ("moderator", "Content moderation access"),
        ("user", "Regular member"),
    ]:
        if not datastore.find_role(name):
            datastore.create_role(name=name, description=desc)
    db.session.commit()


def _seed_default_admin(
    app: Flask,
    datastore: SQLAlchemyUserDatastore,
) -> None:
    """
    Create the default admin account on first boot.

    Reads credentials from environment variables:
        ADMIN_EMAIL    – required to activate seeding
        ADMIN_PASSWORD – required to activate seeding
        ADMIN_USERNAME – optional, defaults to "admin"

    Safe to call on every startup: skips silently if the user already exists
    or if the env vars are not set.
    """
    email    = os.environ.get("ADMIN_EMAIL", "").strip()
    password = os.environ.get("ADMIN_PASSWORD", "").strip()
    username = os.environ.get("ADMIN_USERNAME", "admin").strip()

    if not email or not password:
        return  # Not configured – skip (e.g. CI, testing)

    if datastore.find_user(email=email):
        return  # Already exists – nothing to do

    admin_role = datastore.find_role("admin")
    user_role  = datastore.find_role("user")

    datastore.create_user(
        email=email,
        username=username,
        password=hash_password(password),
        roles=[admin_role, user_role],
        active=True,
        confirmed_at=datetime.now(timezone.utc),
    )
    db.session.commit()
    app.logger.info("Admin account created: %s (%s)", username, email)


def _register_cli(app: Flask, datastore: SQLAlchemyUserDatastore) -> None:
    """Register custom flask CLI commands."""

    @app.cli.command("create-admin")
    @click.option("--email",    prompt="Admin e-mail",    help="Admin e-mail address")
    @click.option("--username", prompt="Admin username",  default="admin", show_default=True)
    @click.option("--password", prompt="Admin password",  hide_input=True,
                  confirmation_prompt="Confirm password")
    def create_admin(email: str, username: str, password: str) -> None:  # noqa: WPS430
        """Interactively create an admin user."""
        if datastore.find_user(email=email):
            click.secho(f"User {email!r} already exists.", fg="yellow")
            return

        admin_role = datastore.find_role("admin")
        user_role  = datastore.find_role("user")

        datastore.create_user(
            email=email,
            username=username,
            password=hash_password(password),
            roles=[admin_role, user_role],
            active=True,
            confirmed_at=datetime.now(timezone.utc),
        )
        db.session.commit()
        click.secho(f"Admin {username!r} <{email}> created successfully.", fg="green")


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(400)
    def bad_request(e: Any):
        return jsonify({"error": "Bad request", "message": str(e)}), 400

    @app.errorhandler(401)
    def unauthorized(e: Any):
        return jsonify({"error": "Unauthorized", "message": "Authentication required"}), 401

    @app.errorhandler(403)
    def forbidden(e: Any):
        return jsonify({"error": "Forbidden", "message": "You don't have permission"}), 403

    @app.errorhandler(404)
    def not_found(e: Any):
        return jsonify({"error": "Not found", "message": str(e)}), 404

    @app.errorhandler(422)
    def unprocessable(e: Any):
        return jsonify({"error": "Unprocessable entity", "message": str(e)}), 422

    @app.errorhandler(500)
    def internal_error(e: Any):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500
