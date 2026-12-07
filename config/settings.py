"""
Django settings for the DV Niketan School website.

Environment-based configuration:
  * Secrets and infrastructure addresses are read from environment variables
    (see .env.example). Never hard-code secrets in this file.
  * PostgreSQL is used in production via DATABASE_URL. When DATABASE_URL is
    not set (local development only) the project falls back to SQLite so the
    site can be run without external services.
"""
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(
    DEBUG=(bool, False),
    SECRET_KEY=(str, ""),
    ALLOWED_HOSTS=(list, []),
    CSRF_TRUSTED_ORIGINS=(list, []),
    DATABASE_URL=(str, ""),
    VERCEL=(bool, False),
    VERCEL_URL=(str, ""),
    VERCEL_BRANCH_URL=(str, ""),
    VERCEL_PROJECT_PRODUCTION_URL=(str, ""),
    CLERK_PUBLISHABLE_KEY=(str, ""),
    CLERK_SECRET_KEY=(str, ""),
    CLERK_DOMAIN=(str, ""),
    MEDIA_STORAGE_URL=(str, ""),
    SECURE_SSL_REDIRECT=(bool, False),
    RECAPTCHA_DISABLED=(bool, False),
)
environ.Env.read_env(BASE_DIR / ".env")

# ------------------------------------------------------------------
# Core
# ------------------------------------------------------------------
SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
IS_VERCEL = env("VERCEL") or bool(env("VERCEL_URL"))
if IS_VERCEL and DEBUG:
    raise ImproperlyConfigured("DEBUG must be False on Vercel.")

if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured(
            "SECRET_KEY is required when DEBUG is False. Set the SECRET_KEY "
            "environment variable in the deployment platform; for Vercel, "
            "configure it in Project Settings > Environment Variables."
        )
    SECRET_KEY = "insecure-dev-only-key-change-me"

ALLOWED_HOSTS = env("ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env("CSRF_TRUSTED_ORIGINS")
if DEBUG:
    ALLOWED_HOSTS = ALLOWED_HOSTS or ["*"]
else:
    VERCEL_HOSTS = [
        host
        for host in (
            env("VERCEL_URL"),
            env("VERCEL_BRANCH_URL"),
            env("VERCEL_PROJECT_PRODUCTION_URL"),
        )
        if host
    ]
    ALLOWED_HOSTS = list(dict.fromkeys([*ALLOWED_HOSTS, *VERCEL_HOSTS]))
    CSRF_TRUSTED_ORIGINS = list(
        dict.fromkeys(
            [
                *CSRF_TRUSTED_ORIGINS,
                *(f"https://{host}" for host in VERCEL_HOSTS),
            ]
        )
    )
    if not ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            "Set ALLOWED_HOSTS or ensure the VERCEL_URL environment variable is available."
        )

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.humanize",
    "rest_framework",
    # Local applications
    "apps.core",
    "apps.school",
    "apps.academics",
    "apps.accounts",
    "apps.notices",
    "apps.events",
    "apps.news",
    "apps.gallery",
    "apps.admissions",
    "apps.downloads",
    "apps.contact",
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
    "apps.accounts.middleware.ProfileMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ------------------------------------------------------------------
# Database — PostgreSQL via DATABASE_URL; SQLite is local-development only.
# ------------------------------------------------------------------
import dj_database_url  # noqa: E402

_DATABASE_URL = env("DATABASE_URL")
_VALID_SCHEMES = ("postgres", "postgresql", "pgsql", "postgis")
if _DATABASE_URL:
    try:
        parsed_database_url = urlsplit(_DATABASE_URL)
    except ValueError:
        raise ImproperlyConfigured("DATABASE_URL is invalid.") from None
    if parsed_database_url.scheme.lower() not in _VALID_SCHEMES:
        raise ImproperlyConfigured(
            "DATABASE_URL must use a PostgreSQL URL; SQLite is supported only with DEBUG=True."
        )
    try:
        database_port = parsed_database_url.port
    except ValueError:
        raise ImproperlyConfigured("DATABASE_URL contains an invalid port.") from None

    database_query = parse_qs(parsed_database_url.query, keep_blank_values=True)
    pgbouncer_enabled = any(
        value.lower() in {"1", "true", "yes"}
        for value in database_query.pop("pgbouncer", [])
    )
    transaction_pooler = database_port == 6543 or pgbouncer_enabled
    normalized_database_url = urlunsplit(
        parsed_database_url._replace(query=urlencode(database_query, doseq=True))
    )
    database_config = dj_database_url.parse(
        normalized_database_url,
        conn_max_age=0 if IS_VERCEL else 600,
        ssl_require=not DEBUG,
    )
    if transaction_pooler:
        database_config.setdefault("OPTIONS", {})["prepare_threshold"] = None
    DATABASES = {"default": database_config}
elif DEBUG and not IS_VERCEL:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "Database" / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured(
        "DATABASE_URL must be configured when DEBUG is False; production deployments require PostgreSQL."
    )

# ------------------------------------------------------------------
# Authentication — Clerk (see apps/accounts/clerk.py)
# ------------------------------------------------------------------
CLERK_PUBLISHABLE_KEY = env("CLERK_PUBLISHABLE_KEY")
CLERK_SECRET_KEY = env("CLERK_SECRET_KEY")
CLERK_DOMAIN = env("CLERK_DOMAIN")  # e.g. "clerk.dvniketan.edu.np" or "lucky-moth-12.clerk.accounts.dev"
CLERK_ENABLED = bool(CLERK_SECRET_KEY and CLERK_DOMAIN)

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ------------------------------------------------------------------
# Internationalisation — school operates in Nepal
# ------------------------------------------------------------------
LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

# ------------------------------------------------------------------
# Static & media files
# ------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG
        else "django.contrib.staticfiles.storage.StaticFilesStorage"
    },
}
# MEDIA_STORAGE_URL is retained for compatibility but does not configure an
# external storage backend; uploads currently use local FileSystemStorage.
MEDIA_STORAGE_URL = env("MEDIA_STORAGE_URL")
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ------------------------------------------------------------------
# Django REST Framework
# ------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "apps.accounts.api.ClerkAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 12,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "120/hour", "user": "600/hour"},
}

# ------------------------------------------------------------------
# Security (production hardening)
# ------------------------------------------------------------------
if not DEBUG:
    SECURE_SSL_REDIRECT = env("SECURE_SSL_REDIRECT", default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = "DENY"

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = False
X_FRAME_OPTIONS = "SAMEORIGIN" if DEBUG else "DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

# ------------------------------------------------------------------
# Misc
# ------------------------------------------------------------------
CONTACT_MESSAGE_HOURLY_LIMIT = 5  # per-IP anti-spam throttle
ADMIN_URL = "django-admin/"       # non-default admin path

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {"format": "{levelname} {asctime} {module} {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}
