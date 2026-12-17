"""Slide Teaching System: present Google Slides with spoken speaker notes and recorded narration."""
from flask import Flask

from .config import Settings


def create_app(settings: Settings | None = None) -> Flask:
    settings = settings or Settings.from_env()

    app = Flask(__name__)
    app.secret_key = settings.secret_key
    app.config["SETTINGS"] = settings
    app.config["SESSION_COOKIE_SECURE"] = True
    app.config["SESSION_COOKIE_HTTPONLY"] = True

    from .routes import bp

    app.register_blueprint(bp)
    return app
