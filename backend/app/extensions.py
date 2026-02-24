"""
Shared Flask extension instances.

Imported here once and then registered in the app factory (app/__init__.py)
to avoid circular imports. Every other module should import from here.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_security import Security
from flask_mail import Mail
from flask_cors import CORS

db: SQLAlchemy = SQLAlchemy()
migrate: Migrate = Migrate()
security: Security = Security()
mail: Mail = Mail()
cors: CORS = CORS()
