"""
Testing Django settings for local development and unit tests.
"""

from .base import *

# Override debug setting for testing
DEBUG = True

# Testing-specific settings
ALLOWED_HOSTS = ['localhost', '127.0.0.1', 'testserver']

# Database configuration for testing
MONGODB_SETTINGS = {
    'name': 'aws_fullstack_test',
    'host': 'mongodb://localhost:27017',
    'connect': False,  # Don't auto-connect for tests
    'connectTimeoutMS': 30000,
    'socketTimeoutMS': None,
    'socketKeepAlive': False,
    'maxPoolSize': 10,
    'retryWrites': False,
    'w': 1,
    'readPreference': 'primary',
}

# Redis configuration for testing
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'test-cache',
        'KEY_PREFIX': 'aws_fullstack_test',
        'TIMEOUT': 60,  # Short timeout for tests
    }
}

# Session configuration for testing
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Logging configuration for testing
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'test': {
            'format': '%(levelname)s %(asctime)s %(module)s: %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'test',
            'level': 'WARNING',  # Reduce noise in tests
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# Security settings (relaxed for testing)
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False

# CORS settings for testing
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# File storage for testing
MEDIA_ROOT = '/tmp/test_media/'
STATIC_ROOT = '/tmp/test_static/'
DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

# Password validation (relaxed for testing)
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 6,  # Shorter for tests
        }
    },
]

# JWT settings for testing (shorter lifetimes)
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=5),
    'REFRESH_TOKEN_LIFETIME': timedelta(minutes=15),
    'ROTATE_REFRESH_TOKENS': False,
    'BLACKLIST_AFTER_ROTATION': False,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
}

# Celery configuration for testing (using in-memory broker)
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = 'memory://'
CELERY_RESULT_BACKEND = 'cache+memory://'

# Email backend for testing
EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# REST Framework settings for testing
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    'TEST_REQUEST_DEFAULT_FORMAT': 'json',
    'DEFAULT_THROTTLE_CLASSES': [],  # Disable throttling for tests
    'DEFAULT_THROTTLE_RATES': {},
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
}

# Testing settings
TEST_RUNNER = 'django.test.runner.DiscoverRunner'
TEST_NAME = 'tests'

# Disable migrations for faster testing
class DisableMigrations:
    def __contains__(self, item):
        return True

    def __getitem__(self, item):
        return None

# Uncomment the following line to disable migrations during testing
# MIGRATION_MODULES = DisableMigrations()

# Mock AWS services for testing
MOCK_AWS_SERVICES = True

# Environment variables for testing
ENVIRONMENT = 'testing'
APP_VERSION = 'test-1.0.0'

# Performance settings for testing
CONN_MAX_AGE = 0  # Close connections after each request

# Cache middleware for testing
CACHE_MIDDLEWARE_SECONDS = 60
CACHE_MIDDLEWARE_KEY_PREFIX = 'test'
CACHE_MIDDLEWARE_ANONYMOUS_ONLY = True

# Database connection settings for testing
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

# Disable debug toolbar in tests
if 'debug_toolbar' in INSTALLED_APPS:
    INSTALLED_APPS.remove('debug_toolbar')
if 'debug_toolbar.middleware.DebugToolbarMiddleware' in MIDDLEWARE:
    MIDDLEWARE.remove('debug_toolbar.middleware.DebugToolbarMiddleware')

# Settings for pytest-django
PYTEST_DISABLE_PLUGIN_AUTOLOAD = True
PYTEST_PLUGINS = [
    'pytest_django.plugin',
    'pytest_mock.plugin',
]

# Factories for testing
FACTORY_BOY_GENERATION_STRATEGY = 'factory.STATEGY_BUILD'

# Coverage settings
COVERAGE_ENABLED = True
COVERAGE_REPORT_HTML_DIR = 'htmlcov'
COVERAGE_FAIL_UNDER = 80

# Timezone for testing
TIME_ZONE = 'UTC'
USE_TZ = True

# Internationalization for testing
LANGUAGE_CODE = 'en-us'
USE_I18N = True
USE_L10N = True

# Static files for testing
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.StaticFilesStorage'

# Media files for testing
FILE_UPLOAD_TEMP_DIR = '/tmp/test_uploads/'
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB

# Custom user model settings for testing
AUTH_USER_MODEL = 'users.User'

# Health check settings for testing
HEALTH_CHECK_ENDPOINTS = [
    'mongodb',
    'redis',
]

# SQS mock for testing
SQS_QUEUE_URL = 'https://sqs.us-east-1.amazonaws.com/123456789012/test-queue'

# AWS mock settings for testing
AWS_ACCESS_KEY_ID = 'testing'
AWS_SECRET_ACCESS_KEY = 'testing'
AWS_SECURITY_TOKEN = 'testing'
AWS_SESSION_TOKEN = 'testing'
AWS_DEFAULT_REGION = 'us-east-1'

# Boto3 mocking for testing
BOTO3_SESSION_MOCK = True

# Settings for API testing
API_TEST_CLIENT = 'rest_framework.test.APIClient'
API_TEST_FORMAT = 'json'

# Settings for integration tests
INTEGRATION_TEST_TIMEOUT = 30
INTEGRATION_TEST_RETRIES = 3

# Settings for performance testing
PERFORMANCE_TEST_ENABLED = False
PERFORMANCE_TEST_THRESHOLD = 1.0  # seconds

# Settings for load testing
LOAD_TEST_ENABLED = False
LOAD_TEST_CONCURRENT_USERS = 10
LOAD_TEST_DURATION = 60  # seconds

# Settings for security testing
SECURITY_TEST_ENABLED = False
SECURITY_TEST_SCAN_ENDPOINTS = True

# Settings for documentation testing
DOCUMENTATION_TEST_ENABLED = True
DOCUMENTATION_TEST_VALIDATE_SCHEMAS = True