import os
from urllib.parse import urlsplit
from dotenv import load_dotenv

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

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    if not SQLALCHEMY_DATABASE_URI:
        raise RuntimeError("Set DATABASE_URL to the Supabase PostgreSQL connection string.")

    # Supabase's PostgreSQL connection string is commonly supplied with the
    # postgresql:// scheme. Use psycopg 3 explicitly.
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif SQLALCHEMY_DATABASE_URI.startswith("postgresql://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }
