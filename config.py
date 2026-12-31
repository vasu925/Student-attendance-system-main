import os
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

load_dotenv()


def _database_url():
    raw = (os.getenv("DATABASE_URL") or "").strip()
    if not raw:
        raise RuntimeError("DATABASE_URL is required. Set the Supabase PostgreSQL connection string.")

    # Accept Supabase's standard postgres:// and postgresql:// formats,
    # but always use psycopg 3 explicitly.
    if raw.startswith("postgres://"):
        raw = "postgresql+psycopg://" + raw[len("postgres://"):]
    elif raw.startswith("postgresql://"):
        raw = "postgresql+psycopg://" + raw[len("postgresql://"):]
    elif raw.startswith("postgresql+psycopg://"):
        pass
    else:
        raise RuntimeError("DATABASE_URL must be a PostgreSQL connection string. MySQL is no longer supported.")

    url = make_url(raw)
    if url.drivername != "postgresql+psycopg":
        raise RuntimeError("DATABASE_URL must use the psycopg PostgreSQL driver.")
    if not url.host or not url.database or not url.username or not url.password:
        raise RuntimeError("DATABASE_URL is incomplete. Check the Supabase host, database, username and password.")

    # Supabase requires TLS. Transaction pooler connections are recommended
    # for Vercel/serverless and do not support prepared statements.
    query = dict(url.query)
    query["sslmode"] = "require"
    query.setdefault("connect_timeout", "10")
    return url.set(query=query).render_as_string(hide_password=False)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError("Set a strong random SECRET_KEY environment variable.")

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Vercel functions are short-lived. Do not retain stale connections
    # between invocations. Disable psycopg prepared statements for the
    # Supabase transaction pooler (port 6543).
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
