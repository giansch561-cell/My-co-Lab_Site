import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("Define DJANGO_SECRET_KEY antes de iniciar o site.")
    SECRET_KEY = "django-insecure-local-my-co-lab-development"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,[::1]").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "editorial.apps.EditorialConfig",
    "loja",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "mycolab.urls"
WSGI_APPLICATION = "mycolab.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {
        "context_processors": [
            "django.template.context_processors.request",
            "django.contrib.auth.context_processors.auth",
            "django.contrib.messages.context_processors.messages",
            "loja.context_processors.loja_sandbox",
        ],
    },
}]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get("DJANGO_DATABASE", BASE_DIR / "db.sqlite3"),
    },
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-pt"
LANGUAGES = [
    ("pt-pt", "Português"),
    ("de", "Deutsch"),
    ("en", "English"),
]
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Europe/Zurich"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("DJANGO_MEDIA_ROOT", BASE_DIR / "media"))
MYCOLAB_LOJA_SANDBOX = os.environ.get("MYCOLAB_LOJA_SANDBOX", "0") == "1"
MYCOLAB_LOJA_PDFS = BASE_DIR / "pdfs-loja"
MYCOLAB_PAYPAL_CLIENT_ID = os.environ.get("MYCOLAB_PAYPAL_CLIENT_ID", "")
MYCOLAB_PAYPAL_SECRET = ""
MYCOLAB_LIVE_PHOTO = Path(os.environ.get(
    "MYCOLAB_LIVE_PHOTO", Path.home() / ".local/share/mycolab-growbox/latest.jpg"
))
MYCOLAB_LIVE_READINGS = Path(os.environ.get(
    "MYCOLAB_LIVE_READINGS", Path.home() / "montra-digital/db.sqlite3"
))
MYCOLAB_PHOTO_INTERVAL_SECONDS = int(os.environ.get("MYCOLAB_PHOTO_INTERVAL_SECONDS", "600"))

MYCOLAB_RESERVA_INICIO = os.environ.get("MYCOLAB_RESERVA_INICIO", "2027-01-22")
MYCOLAB_AVISOS_EMAIL = os.environ.get("MYCOLAB_AVISOS_EMAIL", "")
EMAIL_BACKEND = os.environ.get("MYCOLAB_EMAIL_BACKEND", "django.core.mail.backends.smtp.EmailBackend")
EMAIL_HOST = os.environ.get("MYCOLAB_SMTP_HOST", "localhost")
EMAIL_PORT = int(os.environ.get("MYCOLAB_SMTP_PORT", "25"))
EMAIL_USE_TLS = os.environ.get("MYCOLAB_SMTP_TLS", "0") == "1"
EMAIL_USE_SSL = os.environ.get("MYCOLAB_SMTP_SSL", "0") == "1"
EMAIL_HOST_USER = MYCOLAB_AVISOS_EMAIL
EMAIL_TIMEOUT = 20
DEFAULT_FROM_EMAIL = EMAIL_HOST_USER or "webmaster@localhost"
EMAIL_HOST_PASSWORD = ""
if pasta_credenciais := os.environ.get("CREDENTIALS_DIRECTORY"):
    credencial_smtp = Path(pasta_credenciais) / "smtp-password"
    if credencial_smtp.is_file():
        EMAIL_HOST_PASSWORD = credencial_smtp.read_text(encoding="utf-8").strip()
    credencial_paypal = Path(pasta_credenciais) / "paypal-sandbox-secret"
    if MYCOLAB_LOJA_SANDBOX and credencial_paypal.is_file():
        MYCOLAB_PAYPAL_SECRET = credencial_paypal.read_text(encoding="utf-8").strip()

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
