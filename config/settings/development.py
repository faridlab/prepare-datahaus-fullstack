"""
Development Django settings.
"""
from .base import *

# Debug settings
DEBUG = True

# Allow all hosts in development
ALLOWED_HOSTS = ["*"]

# Email backend for development
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Enable Django Debug Toolbar
if "debug_toolbar" not in INSTALLED_APPS:
    INSTALLED_APPS.append("debug_toolbar")

if "debug_toolbar.middleware.DebugToolbarMiddleware" not in MIDDLEWARE:
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")

INTERNAL_IPS = [
    "127.0.0.1",
    "localhost",
]

# Enable CORS for all origins in development
CORS_ALLOW_ALL_ORIGINS = True

# Development logging
LOGGING["root"]["level"] = "DEBUG"
LOGGING["loggers"]["django"]["level"] = "DEBUG"
LOGGING["loggers"]["apps"]["level"] = "DEBUG"

# Disable rate limiting in development
RATELIMIT_ENABLE = False

# Celery configuration for development
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_ALWAYS_EAGER = True

# Django extensions settings
SHELL_PLUS = "ipython"
SHELL_PLUS_PRINT_SQL = True

# Password hasher for faster development in tests
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]