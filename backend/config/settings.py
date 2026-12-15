import os
from pathlib import Path

import dj_database_url
from decouple import Config as DecoupleConfig
from decouple import Csv, RepositoryEnv, config
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config("SECRET_KEY")

DEBUG = config("DEBUG", default=False, cast=bool)

ALLOWED_HOSTS = config(
    "ALLOWED_HOSTS",
    default="localhost,127.0.0.1,api.mogakamokaya.tech",
    cast=Csv(),
)
for render_hostname in (
    os.environ.get("RENDER_EXTERNAL_HOSTNAME"),
    "mokaya-rdqp.onrender.com",
):
    if render_hostname and render_hostname not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(render_hostname)

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third-party
    "rest_framework",
    "corsheaders",
    "drf_spectacular",
    "cloudinary_storage",
    "cloudinary",
    # Portfolio domain apps
    "apps.projects",
    "apps.skills",
    "apps.experience",
    "apps.education",
    "apps.contact",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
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
ASGI_APPLICATION = "config.asgi.application"

def _resolve_database_url():
    """Return DATABASE_URL from process env, backend/.env, or root .env.local (populated by Neon CLI)."""
    env_url = os.environ.get("DATABASE_URL") or config("DATABASE_URL", default="")
    if env_url:
        return env_url
    root_env_local = BASE_DIR.parent / ".env.local"
    if root_env_local.exists():
        return DecoupleConfig(RepositoryEnv(str(root_env_local)))("DATABASE_URL", default="")
    return ""


if os.environ.get("TEST_DB_ENGINE") == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }
else:
    database_url = _resolve_database_url()
    if database_url:
        database_config = dj_database_url.parse(
            database_url,
            conn_max_age=config("DB_CONN_MAX_AGE", default=60, cast=int),
            ssl_require=not DEBUG,
        )
        database_config["ATOMIC_REQUESTS"] = True
        database_config["DISABLE_SERVER_SIDE_CURSORS"] = "-pooler" in (database_config.get("HOST") or "")
        DATABASES = {
            "default": database_config,
        }
    elif not DEBUG:
        raise ImproperlyConfigured("DATABASE_URL must be set when DEBUG=False.")
    else:
        DATABASES = {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": config("DB_NAME"),
                "USER": config("DB_USER"),
                "PASSWORD": config("DB_PASSWORD"),
                "HOST": config("DB_HOST", default="localhost"),
                "PORT": config("DB_PORT", default="5432"),
                "ATOMIC_REQUESTS": True,
                "CONN_MAX_AGE": config("DB_CONN_MAX_AGE", default=60, cast=int),
                "OPTIONS": {
                    "connect_timeout": 5,
                },
            }
        }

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

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Nairobi"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

CLOUDINARY_STORAGE = {
    "CLOUD_NAME": config("CLOUDINARY_CLOUD_NAME", default=""),
    "API_KEY": config("CLOUDINARY_API_KEY", default=""),
    "API_SECRET": config("CLOUDINARY_API_SECRET", default=""),
}
if not DEBUG and os.environ.get("TEST_DB_ENGINE") != "sqlite":
    if not all(CLOUDINARY_STORAGE.values()):
        raise ImproperlyConfigured(
            "Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, and "
            "CLOUDINARY_API_SECRET when DEBUG=False."
        )
    STORAGES["default"] = {
        "BACKEND": "cloudinary_storage.storage.MediaCloudinaryStorage",
    }
else:
    STORAGES["default"] = {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    }

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5 MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # 5 MB

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.BasicAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "apps.permissions.IsAdminOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "apps.pagination.StandardResultsSetPagination",
    "PAGE_SIZE": 12,
    "DEFAULT_FILTER_BACKENDS": [
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": config("THROTTLE_ANON_RATE", default="120/min"),
        "user": config("THROTTLE_USER_RATE", default="300/min"),
        "contact_burst": config("THROTTLE_CONTACT_BURST", default="5/min"),
        "contact_sustained": config("THROTTLE_CONTACT_SUSTAINED", default="20/hour"),
    },
}

CORS_ALLOWED_ORIGINS = config(
    "CORS_ALLOWED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173,https://mogakamokaya.tech,https://www.mogakamokaya.tech",
    cast=Csv(),
)
CORS_ALLOW_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
CORS_ALLOW_HEADERS = [
    "accept",
    "authorization",
    "content-type",
    "origin",
    "x-csrftoken",
    "x-requested-with",
]

CSRF_TRUSTED_ORIGINS = config(
    "CSRF_TRUSTED_ORIGINS",
    default="http://localhost:5173,http://127.0.0.1:5173,https://api.mogakamokaya.tech,https://mogakamokaya.tech",
    cast=Csv(),
)

# Production security hardening
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

SECURE_SSL_REDIRECT = config("SECURE_SSL_REDIRECT", default=not DEBUG, cast=bool)
SESSION_COOKIE_SECURE = config("SESSION_COOKIE_SECURE", default=not DEBUG, cast=bool)
CSRF_COOKIE_SECURE = config("CSRF_COOKIE_SECURE", default=not DEBUG, cast=bool)
SESSION_COOKIE_HTTPONLY = True
SECURE_HSTS_SECONDS = config(
    "SECURE_HSTS_SECONDS",
    default=0 if DEBUG else 31536000,
    cast=int,
)
SECURE_HSTS_INCLUDE_SUBDOMAINS = config(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    default=not DEBUG,
    cast=bool,
)
SECURE_HSTS_PRELOAD = config("SECURE_HSTS_PRELOAD", default=not DEBUG, cast=bool)

SPECTACULAR_SETTINGS = {
    "TITLE": "John Mokaya Portfolio API",
    "DESCRIPTION": (
        "RESTful API powering John Mokaya's portfolio: production protocols, "
        "technical stack, milestones & hackathon distinctions, experience, education, and contact inquiries."
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "ENUM_NAME_OVERRIDES": {
        "ProjectStatusEnum": "apps.projects.models.Project.StatusChoices",
        "ContactMessageStatusEnum": "apps.contact.models.ContactMessage.MessageStatus",
    },
    "SERVERS": [
        {"url": "http://localhost:8000", "description": "Local Development"},
        {"url": "https://api.mogakamokaya.tech", "description": "Production API"},
    ],
    "TAGS": [
        {"name": "Projects", "description": "Published portfolio protocols and engineering case studies."},
        {"name": "Skills", "description": "Skill categories and technical stack items."},
        {"name": "Experience & Milestones", "description": "Engineering roles, hackathon wins, and distinctions."},
        {"name": "Education", "description": "Academic background and verified certifications."},
        {"name": "Contact", "description": "Public contact submission (rate-limited) and social channels."},
        {"name": "System", "description": "Service health and readiness probes."},
    ],
}
