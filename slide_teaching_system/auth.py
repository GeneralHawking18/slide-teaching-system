"""Google OAuth 2.0 login. Credentials are kept per user in the Flask session."""
from functools import wraps

import google.auth.transport.requests
from flask import abort, current_app, session
from google.oauth2 import id_token
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow


def _flow(state: str | None = None) -> Flow:
    settings = current_app.config["SETTINGS"]
    return Flow.from_client_config(
        settings.client_config,
        scopes=settings.scopes,
        redirect_uri=settings.redirect_uri,
        state=state,
    )


def authorization_url() -> str:
    url, state = _flow().authorization_url(access_type="offline", prompt="consent")
    session["oauth_state"] = state
    return url


def handle_callback(authorization_response: str) -> None:
    state = session.get("oauth_state")
    if not state:
        abort(400, "OAuth state missing; start again from /login")
    flow = _flow(state=state)
    flow.fetch_token(authorization_response=authorization_response)
    creds = flow.credentials

    info = id_token.verify_oauth2_token(
        creds.id_token,
        google.auth.transport.requests.Request(),
        audience=current_app.config["SETTINGS"].google_client_id,
    )
    session["google_id"] = info.get("sub")
    session["name"] = info.get("name")
    # The session cookie is signed, not encrypted: never put the client secret in it.
    session["credentials"] = {
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "scopes": list(creds.scopes or []),
    }


def current_credentials() -> Credentials:
    data = session.get("credentials")
    if not data:
        abort(401, "Login is required")
    settings = current_app.config["SETTINGS"]
    return Credentials(
        token=data["token"],
        refresh_token=data.get("refresh_token"),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        scopes=data.get("scopes"),
    )


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if "google_id" not in session:
            abort(401, "Login is required")
        return view(*args, **kwargs)

    return wrapper
