import os
from dotenv import load_dotenv
from sqlalchemy.engine import URL, make_url
from sqlalchemy.pool import NullPool

load_dotenv()


def _database_url():
    # Prefer separate connection fields. URL.create safely handles passwords
    # containing @, :, /, %, # and other reserved URL characters.
    raw_password = os.getenv("SUPABASE_DB_PASSWORD")
    if raw_password:
        return URL.create(
            "postgresql+psycopg",
            username=os.getenv("SUPABASE_DB_USER", "postgres.rbfrslxmsdtilhxesetj"),
            password=raw_password,
            host=os.getenv("SUPABASE_DB_HOST", "aws-1-ap-south-1.pooler.supabase.com"),
            port=int(os.getenv("SUPABASE_DB_PORT", "6543")),
            database=os.getenv("SUPABASE_DB_NAME", "postgres"),
            query={"sslmode": "require", "connect_timeout": "10"},
        )

    # Backwards compatibility for an already URL-encoded DATABASE_URL.
    raw = (os.getenv("DATABASE_URL") or "").strip()
    if not raw:
        raise RuntimeError(
            "Set SUPABASE_DB_PASSWORD or DATABASE_URL for the Supabase PostgreSQL connection."
        )

    if raw.startswith("postgres://"):
        raw = "postgresql+psycopg://" + raw[len("postgres://"):]
    elif raw.startswith("postgresql://"):
        raw = "postgresql+psycopg://" + raw[len("postgresql://"):]
    elif not raw.startswith("postgresql+psycopg://"):
        raise RuntimeError("DATABASE_URL must be a PostgreSQL connection string.")

    url = make_url(raw)
    if not url.host or not url.database or not url.username or not url.password:
        raise RuntimeError("DATABASE_URL is incomplete. Check the Supabase connection details.")

    query = dict(url.query)
    query["sslmode"] = "require"
    query.setdefault("connect_timeout", "10")
    return url.set(query=query)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("Set a strong random SECRET_KEY environment variable.")

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Vercel functions are short-lived. Avoid stale pooled connections.
    # Supabase transaction mode does not support prepared statements.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": NullPool,
        "connect_args": {
            "connect_timeout": 10,
            "prepare_threshold": None,
        },
    }

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true").lower() == "true"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    WTF_CSRF_TIME_LIMIT = 3600

    ALLOW_FACULTY_REGISTRATION = os.getenv("ALLOW_FACULTY_REGISTRATION", "false").lower() == "true"
    FACULTY_ADMIN_EMAIL = os.getenv("FACULTY_ADMIN_EMAIL", "").strip().lower()
