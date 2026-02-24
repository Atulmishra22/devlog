"""
DevLog – Database Models
=========================
Flask-Security-Too requires the User model to inherit from
``UserMixin`` and a ``Role`` model to inherit from ``RoleMixin``.
We also define Project, Log, Comment, and Star.
"""

from __future__ import annotations

from datetime import datetime, timezone

from flask_security import UserMixin, RoleMixin
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.extensions import db

# ---------------------------------------------------------------------------
# Many-to-Many join table: User ↔ Role  (required by Flask-Security-Too)
# ---------------------------------------------------------------------------
roles_users = Table(
    "roles_users",
    db.Model.metadata,
    Column("user_id", Integer, ForeignKey("user.id"), primary_key=True),
    Column("role_id", Integer, ForeignKey("role.id"), primary_key=True),
)


# ---------------------------------------------------------------------------
# Role  (Flask-Security-Too)
# ---------------------------------------------------------------------------
class Role(db.Model, RoleMixin):  # type: ignore[misc]
    __tablename__ = "role"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    description = Column(String(255))

    def __repr__(self) -> str:
        return f"<Role {self.name}>"


# ---------------------------------------------------------------------------
# User  (Flask-Security-Too)
# ---------------------------------------------------------------------------
class User(db.Model, UserMixin):  # type: ignore[misc]
    __tablename__ = "user"

    id = Column(Integer, primary_key=True)

    # ── Identity ─────────────────────────────────────────────────────────
    username = Column(String(64), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)          # bcrypt hash
    bio = Column(Text, nullable=True)
    avatar_url = Column(String(512), nullable=True)

    # ── Flask-Security-Too required fields ───────────────────────────────
    active = Column(Boolean, default=True, nullable=False)
    confirmed_at = Column(DateTime, nullable=True)
    fs_uniquifier = Column(String(64), unique=True, nullable=False)

    # ── Timestamps ───────────────────────────────────────────────────────
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_login_at = Column(DateTime, nullable=True)

    # ── Moderation ────────────────────────────────────────────────────────
    is_suspended = Column(Boolean, default=False, nullable=False)
    suspended_at = Column(DateTime, nullable=True)
    suspended_reason = Column(Text, nullable=True)

    # ── Relationships ─────────────────────────────────────────────────────
    roles = relationship("Role", secondary=roles_users, backref="users")
    projects = relationship(
        "Project", back_populates="owner", cascade="all, delete-orphan"
    )
    comments = relationship(
        "Comment", back_populates="author", cascade="all, delete-orphan"
    )
    stars = relationship(
        "Star", back_populates="user", cascade="all, delete-orphan"
    )

    # ── Helpers ───────────────────────────────────────────────────────────
    def to_public_dict(self) -> dict:
        project_count = db.session.query(func.count(Project.id)).filter(
            Project.owner_id == self.id
        ).scalar()
        return {
            "id": self.id,
            "username": self.username,
            "bio": self.bio,
            "avatar_url": self.avatar_url,
            "created_at": self.created_at.isoformat(),
            "project_count": project_count,
            "roles": [r.name for r in self.roles],
            "is_suspended": self.is_suspended,
        }

    def to_admin_dict(self) -> dict:
        """Full user data for admin views."""
        d = self.to_public_dict()
        d.update({
            "email": self.email,
            "active": self.active,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "suspended_at": self.suspended_at.isoformat() if self.suspended_at else None,
            "suspended_reason": self.suspended_reason,
        })
        return d

    def __repr__(self) -> str:
        return f"<User {self.username}>"


# ---------------------------------------------------------------------------
# Project
# ---------------------------------------------------------------------------
class Project(db.Model):  # type: ignore[misc]
    __tablename__ = "project"

    id = Column(Integer, primary_key=True)
    title = Column(String(140), nullable=False)
    description = Column(Text, nullable=True)
    tech_stack = Column(String(512), nullable=True)         # comma-separated
    repo_url = Column(String(512), nullable=True)
    live_url = Column(String(512), nullable=True)
    is_public = Column(Boolean, default=True, nullable=False)
    status = Column(
        String(20), default="active", nullable=False
    )  # active | completed | archived

    # ── Timestamps ───────────────────────────────────────────────────────
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── FK ───────────────────────────────────────────────────────────────
    owner_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)

    # ── Relationships ─────────────────────────────────────────────────────
    owner = relationship("User", back_populates="projects")
    logs = relationship(
        "Log", back_populates="project", cascade="all, delete-orphan",
        order_by="Log.created_at.desc()"
    )
    stars = relationship(
        "Star", back_populates="project", cascade="all, delete-orphan"
    )

    # ── Helpers ───────────────────────────────────────────────────────────
    @property
    def star_count(self) -> int:
        return db.session.query(func.count(Star.id)).filter(
            Star.project_id == self.id
        ).scalar()

    @property
    def tech_stack_list(self) -> list[str]:
        if not self.tech_stack:
            return []
        return [t.strip() for t in self.tech_stack.split(",") if t.strip()]

    def to_dict(self, include_logs: bool = False, starred_by: int | None = None) -> dict:
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "tech_stack": self.tech_stack_list,
            "repo_url": self.repo_url,
            "live_url": self.live_url,
            "is_public": self.is_public,
            "status": self.status,
            "star_count": self.star_count,
            "log_count": db.session.query(func.count(Log.id)).filter(
                Log.project_id == self.id
            ).scalar(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "owner": self.owner.to_public_dict() if self.owner else None,
            "is_starred": bool(
                Star.query.filter_by(user_id=starred_by, project_id=self.id).first()
            ) if starred_by else False,
        }
        if include_logs:
            data["logs"] = [log.to_dict() for log in self.logs]
        return data

    def __repr__(self) -> str:
        return f"<Project {self.title!r}>"


# ---------------------------------------------------------------------------
# Log  (progress update entry)
# ---------------------------------------------------------------------------
class Log(db.Model):  # type: ignore[misc]
    __tablename__ = "log"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=True)
    content = Column(Text, nullable=False)
    mood = Column(String(20), nullable=True)  # e.g. "excited", "stuck", "productive"

    # ── Moderation ────────────────────────────────────────────────────────
    is_hidden = Column(Boolean, default=False, nullable=False)
    hidden_reason = Column(Text, nullable=True)
    hidden_at = Column(DateTime, nullable=True)

    # ── Timestamps ───────────────────────────────────────────────────────
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── FK ───────────────────────────────────────────────────────────────
    project_id = Column(Integer, ForeignKey("project.id"), nullable=False, index=True)

    # ── Relationships ─────────────────────────────────────────────────────
    project = relationship("Project", back_populates="logs")
    comments = relationship(
        "Comment", back_populates="log", cascade="all, delete-orphan",
        order_by="Comment.created_at.asc()"
    )

    # ── Helpers ───────────────────────────────────────────────────────────
    def to_dict(self, include_comments: bool = False) -> dict:
        data = {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "mood": self.mood,
            "is_hidden": self.is_hidden,
            "hidden_reason": self.hidden_reason,
            "comment_count": db.session.query(func.count(Comment.id)).filter(
                Comment.log_id == self.id
            ).scalar(),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "project_id": self.project_id,
        }
        if include_comments:
            data["comments"] = [c.to_dict() for c in self.comments]
        return data

    def __repr__(self) -> str:
        return f"<Log {self.id} project={self.project_id}>"


# ---------------------------------------------------------------------------
# Comment
# ---------------------------------------------------------------------------
class Comment(db.Model):  # type: ignore[misc]
    __tablename__ = "comment"

    id = Column(Integer, primary_key=True)
    body = Column(Text, nullable=False)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # ── FKs ──────────────────────────────────────────────────────────────
    author_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    log_id = Column(Integer, ForeignKey("log.id"), nullable=False, index=True)

    # ── Relationships ─────────────────────────────────────────────────────
    author = relationship("User", back_populates="comments")
    log = relationship("Log", back_populates="comments")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "body": self.body,
            "author": self.author.to_public_dict() if self.author else None,
            "log_id": self.log_id,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def __repr__(self) -> str:
        return f"<Comment {self.id} by user={self.author_id}>"


# ---------------------------------------------------------------------------
# Star  (user ↔ project)
# ---------------------------------------------------------------------------
class Star(db.Model):  # type: ignore[misc]
    __tablename__ = "star"
    __table_args__ = (
        UniqueConstraint("user_id", "project_id", name="uq_star_user_project"),
    )

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("project.id"), nullable=False, index=True)

    user = relationship("User", back_populates="stars")
    project = relationship("Project", back_populates="stars")

    def __repr__(self) -> str:
        return f"<Star user={self.user_id} project={self.project_id}>"


# ---------------------------------------------------------------------------
# Announcement  (posted by admins, shown platform-wide)
# ---------------------------------------------------------------------------
class Announcement(db.Model):  # type: ignore[misc]
    __tablename__ = "announcement"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    body = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    author_id = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    author = relationship("User")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "body": self.body,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "author": self.author.to_public_dict() if self.author else None,
        }

    def __repr__(self) -> str:
        return f"<Announcement {self.id} {self.title!r}>"
