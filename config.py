import os
from dotenv import load_dotenv
from sqlalchemy.engine import make_url
from sqlalchemy.pool import NullPool

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY") or (
        "dev-only-change-me"
        if os.getenv("FLASK_DEBUG", "false").lower() == "true"
        else None
    )
    if not SECRET_KEY:
        raise RuntimeError("Set a strong SECRET_KEY environment variable before running outside debug mode.")

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true").lower() == "true"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    WTF_CSRF_TIME_LIMIT = 3600
    ALLOW_FACULTY_REGISTRATION = os.getenv("ALLOW_FACULTY_REGISTRATION", "false").lower() == "true"
    FACULTY_ADMIN_EMAIL = os.getenv("FACULTY_ADMIN_EMAIL", "").strip().lower()

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:password@localhost/student_attendance"
    )

    # Normalize Supabase's URI and require TLS for hosted PostgreSQL.
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif SQLALCHEMY_DATABASE_URI.startswith("postgresql://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    database_url = make_url(SQLALCHEMY_DATABASE_URI)
    if database_url.drivername.startswith("postgresql"):
        query = dict(database_url.query)
        query.setdefault("sslmode", "require")
        query.setdefault("connect_timeout", "10")
        SQLALCHEMY_DATABASE_URI = database_url.set(query=query).render_as_string(
            hide_password=False
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Vercel functions are short-lived. Avoid reusing connections across
    # invocations and prevent stale pooled connections.
    SQLALCHEMY_ENGINE_OPTIONS = {
        "poolclass": NullPool,
        "connect_args": {"connect_timeout": 10},
    }
