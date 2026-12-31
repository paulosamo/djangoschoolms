"""
Django settings for the Mwangaza Academy school management system.

Secrets and environment-specific values come from environment variables.
A development fallback for SECRET_KEY and SQLite is used only when DEBUG is on.
"""

from __future__ import annotations

import os
import secrets
import sys
from pathlib import Path

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str) -> list[str]:
    raw = os.environ.get(name, "")
    return [item.strip() for item in raw.split(",") if item.strip()]


RUNNING_TESTS = "test" in sys.argv
PUBLISHED_APP = bool(os.environ.get("CURSOR_APP_ID", "").strip())

def env_bool_first(names, default=False) -> bool:
    for name in names:
        if os.environ.get(name) is not None:
            return env_bool(name, default=default)
    return default


def env_first(*names) -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return ""


DEBUG = env_bool_first(
    ("DJANGO_DEBUG", "DEBUG"),
    default=not PUBLISHED_APP and not RUNNING_TESTS,
)
if PUBLISHED_APP:
    DEBUG = False


def _secret_key_from_database(database_url: str) -> str:
    """Persist a generated SECRET_KEY so published sessions survive restarts."""
    import psycopg

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS app_runtime_secrets (
                    name text PRIMARY KEY,
                    value text NOT NULL
                )
                """
            )
            cur.execute(
                "SELECT value FROM app_runtime_secrets WHERE name = %s",
                ("django_secret_key",),
            )
            row = cur.fetchone()
            if row and row[0]:
                return row[0]
            value = secrets.token_urlsafe(64)
            cur.execute(
                """
                INSERT INTO app_runtime_secrets (name, value)
                VALUES (%s, %s)
                ON CONFLICT (name) DO NOTHING
                """,
                ("django_secret_key", value),
            )
            conn.commit()
            cur.execute(
                "SELECT value FROM app_runtime_secrets WHERE name = %s",
                ("django_secret_key",),
            )
            stored = cur.fetchone()
            if not stored or not stored[0]:
                raise ImproperlyConfigured("Could not persist SECRET_KEY.")
            return stored[0]


def resolve_secret_key() -> str:
    key = env_first("DJANGO_SECRET_KEY", "SECRET_KEY")
    if key:
        return key
    if DEBUG or RUNNING_TESTS:
        return "django-insecure-dev-only-mwangaza-academy-local"
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if PUBLISHED_APP and database_url:
        return _secret_key_from_database(database_url)
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be set when DJANGO_DEBUG is False."
    )


SECRET_KEY = resolve_secret_key()

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS") or env_list("ALLOWED_HOSTS")
if DEBUG or RUNNING_TESTS:
    for host in ("localhost", "127.0.0.1", "[::1]", "testserver"):
        if host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)
elif PUBLISHED_APP:
    for host in (".grok.me", ".vercel.app"):
        if host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)
elif not ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "DJANGO_ALLOWED_HOSTS must be set when DJANGO_DEBUG is False."
    )

CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")
if PUBLISHED_APP:
    CSRF_TRUSTED_ORIGINS.extend(
        origin
        for origin in ("https://*.grok.me", "https://*.vercel.app")
        if origin not in CSRF_TRUSTED_ORIGINS
    )

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "student",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "School.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "student.context_processors.school",
            ],
        },
    },
]

WSGI_APPLICATION = "School.wsgi.application"

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            conn_max_age=600,
            ssl_require=DATABASE_URL.startswith("postgres"),
        )
    }
elif DEBUG or RUNNING_TESTS:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured(
        "DATABASE_URL must be set when DEBUG is False."
    )

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-gb"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "post_login"
LOGOUT_REDIRECT_URL = "landing"

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend",
)
DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    "Mwangaza Academy <noreply@mwangaza.sc.ke>",
)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", default=True)

SCHOOL_NAME = "Mwangaza Academy"
SCHOOL_MOTTO = "Elimu ni Mwanga"
SCHOOL_LOCATION = "Nairobi, Kenya"
CURRENT_ACADEMIC_YEAR = 2026
CURRENT_TERM = 3

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("SECURE_SSL_REDIRECT", default=not RUNNING_TESTS)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    SESSION_COOKIE_HTTPONLY = True
    CSRF_COOKIE_HTTPONLY = True
    X_FRAME_OPTIONS = "DENY"
    if RUNNING_TESTS:
        SECURE_SSL_REDIRECT = False
        SESSION_COOKIE_SECURE = False
        CSRF_COOKIE_SECURE = False
        SECURE_HSTS_SECONDS = 0
