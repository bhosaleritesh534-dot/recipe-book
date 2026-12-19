from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

import os

# MySQL (Workbench) on your computer: set USE_MYSQL = True. Online host: keep False.
USE_MYSQL = False

# Your computer: DJANGO_LOCAL is not set, so LOCAL is True.
# Render / PythonAnywhere: set the environment variable DJANGO_LOCAL=0.
LOCAL = os.environ.get("DJANGO_LOCAL", "1") == "1"

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-key-not-secret")

if LOCAL:
    DEBUG = True
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
else:
    DEBUG = False
    HOST = os.environ.get("DJANGO_HOST", "")          # e.g. recipebook.onrender.com
    ALLOWED_HOSTS = [HOST] if HOST else []
    CSRF_TRUSTED_ORIGINS = ["https://" + HOST] if HOST else []
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")  # host sits behind a proxy

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "django.contrib.sessions",
    "django.contrib.messages",
    "recipes_app",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",   # serves CSS/JS when DEBUG is False
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "recipebook.urls"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

WSGI_APPLICATION = "recipebook.wsgi.application"

if USE_MYSQL:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": "recipebook",
            "USER": "recipe_user",
            "PASSWORD": "Recipe@123",
            "HOST": "localhost",
            "PORT": "3306",
            "OPTIONS": {"charset": "utf8mb4"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = False
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"
DATA_UPLOAD_MAX_MEMORY_SIZE = 15 * 1024 * 1024