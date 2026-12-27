"""
Django settings for the portfolio backend.

All secrets and environment-specific values come from environment variables.
During local development they are read from `backend/.env` (loaded below).
See `backend/.env.example` for the full list of variables.
"""

from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv
import os

from config.admin_menu import side_menu

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load backend/.env into the environment (values already set win).
load_dotenv(BASE_DIR / ".env")


def env_bool(name: str, default: bool = False) -> bool:
    """Read a boolean environment variable ("1", "true", "yes")."""
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    """Read a comma-separated environment variable into a list."""
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(",") if item.strip()]


# SECURITY WARNING: keep the secret key secret in production.
# The fallback is only for local development; production must set DJANGO_SECRET_KEY.
DEV_SECRET_KEY = "dev-insecure-secret-key-change-me"
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", DEV_SECRET_KEY)

# SECURITY WARNING: never enable debug mode in production.
DEBUG = env_bool("DJANGO_DEBUG", default=True)

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost")

# Values that mark a secret key as a placeholder, not a real production key.
INSECURE_SECRET_MARKERS = (
    "change-me",
    "changeme",
    "replace-me",
    "insecure",
    "dummy",
    "example",
    "not-for-production",
    "secret-key",
)

# Values that mark a database password as a placeholder, not a real password.
INSECURE_PASSWORD_MARKERS = (
    "replace-me",
    "replace_me",
    "change-me",
    "changeme",
    "your-password",
    "placeholder",
)


def production_config_errors() -> list[str]:
    """Return clear errors for missing or unsafe settings when DEBUG is off."""
    errors: list[str] = []

    secret_key = os.getenv("DJANGO_SECRET_KEY", "").strip()
    if not secret_key:
        errors.append(
            "DJANGO_SECRET_KEY is missing. Set a long random value when DJANGO_DEBUG=False."
        )
    elif (
        secret_key == DEV_SECRET_KEY
        or len(secret_key) < 50
        or any(marker in secret_key.lower() for marker in INSECURE_SECRET_MARKERS)
    ):
        errors.append(
            "DJANGO_SECRET_KEY is unsafe for production. Use a new random value of at least 50 characters."
        )

    hosts_raw = os.getenv("DJANGO_ALLOWED_HOSTS", "").strip()
    if not hosts_raw:
        errors.append(
            "DJANGO_ALLOWED_HOSTS is missing. Add your public host names."
        )
    elif "*" in ALLOWED_HOSTS:
        errors.append("DJANGO_ALLOWED_HOSTS must not contain '*' in production.")
    elif set(ALLOWED_HOSTS) <= {"127.0.0.1", "localhost", "::1"}:
        errors.append(
            "DJANGO_ALLOWED_HOSTS contains only local hosts. Add your public host names."
        )

    if not os.getenv("CORS_ALLOWED_ORIGINS", "").strip():
        errors.append(
            "CORS_ALLOWED_ORIGINS is missing. Add the public frontend origin, for example https://your-site.vercel.app."
        )
    for origin in env_list("CORS_ALLOWED_ORIGINS"):
        if not origin.startswith(("http://", "https://")):
            errors.append(
                f"CORS_ALLOWED_ORIGINS entry '{origin}' is invalid. Use a full origin with http:// or https://."
            )

    db_password = os.getenv("POSTGRES_PASSWORD", "").strip()
    if not db_password:
        errors.append("POSTGRES_PASSWORD is missing. Add the database password.")
    elif any(marker in db_password.lower() for marker in INSECURE_PASSWORD_MARKERS):
        errors.append(
            "POSTGRES_PASSWORD looks like a placeholder. Use the real database password."
        )

    for origin in env_list("CSRF_TRUSTED_ORIGINS"):
        if not origin.startswith(("http://", "https://")):
            errors.append(
                f"CSRF_TRUSTED_ORIGINS entry '{origin}' is invalid. Use a full origin with http:// or https://."
            )

    return errors


if not DEBUG:
    config_errors = production_config_errors()
    if config_errors:
        raise ImproperlyConfigured(
            "Invalid production configuration:\n- " + "\n- ".join(config_errors)
        )

# Application definition
INSTALLED_APPS = [
    # Jazzmin must load before django.contrib.admin so its templates win.
    "jazzmin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    # Local
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise serves collected static files (Django Admin CSS, JS and logo) in production.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# Database
# PostgreSQL is the only supported database. All values come from the environment.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "portfolio"),
        "USER": os.getenv("POSTGRES_USER", "portfolio"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", ""),
        "HOST": os.getenv("POSTGRES_HOST", "127.0.0.1"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
        "CONN_MAX_AGE": 60,
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static and media files
# Media (uploaded files) is stored locally during development.
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

# collectstatic writes static files to STATIC_ROOT. WhiteNoise serves them in production.
# CompressedStaticFilesStorage needs no manifest file, so development, tests and
# collectstatic all work without an extra build step.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}

# WARNING: uploaded media is stored on the local disk. Render Free has an ephemeral
# disk, so admin image uploads are lost on restart or redeploy until permanent
# external media storage is configured. Do not upload images in production yet.
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Django REST Framework
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
        "rest_framework.renderers.BrowsableAPIRenderer",
    ],
    # Rate limits are named by scope. Only a view that names a scope uses one.
    # The contact form is the only public write endpoint, so it is the only
    # scope here. The public GET endpoints stay unthrottled.
    "DEFAULT_THROTTLE_RATES": {
        "contact": "5/hour",
    },
}

# Django Admin theme (Jazzmin).
# The menu is built in config/admin_menu.py and replaces Django's app list.
JAZZMIN_SETTINGS = {
    "site_title": "Dagim Portfolio CMS",
    "site_header": "Portfolio Administration",
    "site_brand": "Dagim Portfolio",
    "site_logo": "admin/brand/logo.svg",
    "site_logo_classes": "rounded",
    "welcome_sign": "Welcome to the Dagim Portfolio CMS",
    "copyright": "Dagim Portfolio",
    # No global "search_model" box: Jazzmin builds it from a fixed list with no
    # permission check, so it could name a model the user may not open. Each
    # model's list page keeps its own search field.
    "show_sidebar": True,
    "navigation_expanded": True,
    "side_menu": side_menu,
    # The dashboard statistics, recent records and quick links live in
    # core/templatetags/admin_dashboard.py and core/templates/admin/dashboard.html.
    # Icon names come from the free Font Awesome set.
    "icons": {
        "core": "fas fa-briefcase",
        "core.project": "fas fa-diagram-project",
        "core.technology": "fas fa-microchip",
        "core.skill": "fas fa-code",
        "core.experience": "fas fa-briefcase",
        "core.education": "fas fa-graduation-cap",
        "core.contactmessage": "fas fa-envelope",
        "auth": "fas fa-shield-halved",
        "auth.user": "fas fa-user-shield",
        "auth.group": "fas fa-users",
    },
    "default_icon_parents": "fas fa-folder",
    "default_icon_children": "fas fa-angle-right",
    # Off: the modal needs X_FRAME_OPTIONS = "SAMEORIGIN", which would weaken
    # the clickjacking protection for the whole project.
    "related_modal_active": False,
    "changeform_format": "collapsible",
    "changeform_format_overrides": {"core.contactmessage": "single"},
}

# Dark charcoal sidebar, light content area, blue accent.
JAZZMIN_UI_TWEAKS = {
    "theme": "default",
    "default_theme_mode": "light",
    "primary": "#2563eb",
    "navbar": "bg-body",
    "navbar_theme": "light",
    "navbar_fixed": True,
    "sidebar": "text-bg-graphite",
    "sidebar_theme": "dark",
    "footer": "bg-body",
    "footer_theme": "light",
    "sidebar_nav_child_indent": True,
    "border_radius": "small",
    "actions_sticky_top": True,
    "message_toasts": True,
}

# CORS — the React dev server runs on a different port, so it is a different origin.
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
)

# CSRF trusted origins for HTTPS deployments, for example https://your-api.onrender.com.
CSRF_TRUSTED_ORIGINS = env_list("CSRF_TRUSTED_ORIGINS")

# Render (and other proxies) set X-Forwarded-Proto so Django knows the request used HTTPS.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# HTTPS redirect is on by default in production (DEBUG=False).
# Set DJANGO_SECURE_SSL_REDIRECT=False only when the site does not use HTTPS.
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", default=not DEBUG)

# Session and CSRF cookies are HTTPS-only in production.
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
