from django.core.exceptions import ImproperlyConfigured

from .settings import *


if os.environ.get("URS_LOCAL_HTTP"):
    raise ImproperlyConfigured("The staging profile requires HTTPS.")
if len(SECRET_KEY) < 50 or len(set(SECRET_KEY)) < 20:
    raise ImproperlyConfigured("Provide a generated Django secret for staging.")
if len(DATABASES["default"]["PASSWORD"]) < 24 or DATABASES["default"]["PASSWORD"] == SECRET_KEY:
    raise ImproperlyConfigured("Provide a distinct generated PostgreSQL password for staging.")

ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 300
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
STATIC_ROOT = BASE_DIR / "collected-static"
WHITENOISE_USE_FINDERS = False
DATABASES["default"]["OPTIONS"]["connect_timeout"] = 2
URS_TRUST_LOCAL_PROXY = True
URS_OPERATIONAL_LOGGING = True
MIDDLEWARE = ["urs.http.security_headers", *(
    middleware for middleware in MIDDLEWARE if middleware != "urs.http.security_headers"
)]
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"message_only": {"format": "{message}", "style": "{"}},
    "handlers": {
        "stdout": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout",
                   "formatter": "message_only"},
        "discard": {"class": "logging.NullHandler"},
    },
    "loggers": {
        "urs.operations": {"handlers": ["stdout"], "level": "INFO", "propagate": False},
        "django.request": {"handlers": ["discard"], "propagate": False},
        "django.security": {"handlers": ["discard"], "propagate": False},
    },
}
