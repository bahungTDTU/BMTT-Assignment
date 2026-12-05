import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
SECRET_KEY = os.environ["URS_SECRET_KEY"]
DEBUG = False
ALLOWED_HOSTS = os.getenv("URS_ALLOWED_HOSTS", "127.0.0.1,localhost").split(",")
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
INSTALLED_APPS = ["django.contrib.auth", "django.contrib.contenttypes",
                  "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles", "urs"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "urs.http.security_headers",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "urs.http.limit_enrollment_upload",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": os.getenv("URS_DB_NAME", "urs"),
    "HOST": os.getenv("URS_DB_HOST", "127.0.0.1"),
    "PORT": os.getenv("URS_DB_PORT", "5432"),
    "USER": os.getenv("URS_DB_USER", "urs_app"),
    "PASSWORD": os.environ["URS_DB_PASSWORD"],
    "OPTIONS": {"connect_timeout": 5},
}}
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
AUTH_USER_MODEL = "urs.User"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 12}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]
LOGIN_URL = "login"
SESSION_ENGINE = "django.contrib.sessions.backends.db"
MESSAGE_STORAGE = "django.contrib.messages.storage.session.SessionStorage"
SESSION_COOKIE_AGE = 1800
URS_SESSION_ABSOLUTE_SECONDS = 8 * 60 * 60
URS_SESSION_TOUCH_SECONDS = 60
URS_MFA_KEYS = os.getenv("URS_MFA_KEYS", "{}")
URS_MFA_ACTIVE_KEY = os.getenv("URS_MFA_ACTIVE_KEY", "")
URS_MFA_LOGIN_SECONDS = 300
URS_MFA_ENROLL_SECONDS = 600
URS_MFA_CHALLENGE_LIMIT = 5
URS_STEP_UP_SECONDS = 300
URS_IMPORT_CSV_BYTES = 48 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = URS_IMPORT_CSV_BYTES + 8192
URS_LOGIN_WINDOW_SECONDS = 300
URS_LOGIN_IDENTITY_LIMIT = 8
URS_LOGIN_SOURCE_LIMIT = 48
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = CSRF_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = os.getenv("URS_LOCAL_HTTP") != "1"
CSRF_COOKIE_HTTPONLY = True
CSRF_FAILURE_VIEW = "urs.http.csrf_failure"
SECURE_REFERRER_POLICY = "same-origin"
X_FRAME_OPTIONS = "DENY"
DATA_UPLOAD_MAX_MEMORY_SIZE = 64 * 1024
DATA_UPLOAD_MAX_NUMBER_FIELDS = 32
TIME_ZONE = "UTC"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
STATIC_URL = "/static/"
STATIC_ROOT = os.getenv("URS_STATIC_ROOT")
STATICFILES_DIRS = [BASE_DIR / "static"]
WHITENOISE_USE_FINDERS = True
