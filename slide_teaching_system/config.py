"""Application settings, read from environment variables (see .env.example)."""
import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()
# Google may return scopes in a different order/superset; don't treat that as an error.
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")

DEFAULT_SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/drive.file",
]


def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(
            f"Missing environment variable {name}. Copy .env.example to .env and fill it in."
        )
    return value


@dataclass(frozen=True)
class Settings:
    secret_key: str
    google_client_id: str
    google_client_secret: str
    redirect_uri: str
    tts_lang: str = "en"
    ssl_cert_file: str | None = None
    ssl_key_file: str | None = None
    scopes: list[str] = field(default_factory=lambda: list(DEFAULT_SCOPES))

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            secret_key=_require("FLASK_SECRET_KEY"),
            google_client_id=_require("GOOGLE_CLIENT_ID"),
            google_client_secret=_require("GOOGLE_CLIENT_SECRET"),
            redirect_uri=os.getenv("OAUTH_REDIRECT_URI", "https://127.0.0.1:5000/callback"),
            tts_lang=os.getenv("TTS_LANG", "en"),
            ssl_cert_file=os.getenv("SSL_CERT_FILE") or None,
            ssl_key_file=os.getenv("SSL_KEY_FILE") or None,
        )

    @property
    def client_config(self) -> dict:
        """OAuth client config in the shape google-auth-oauthlib expects."""
        return {
            "web": {
                "client_id": self.google_client_id,
                "client_secret": self.google_client_secret,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "redirect_uris": [self.redirect_uri],
            }
        }
