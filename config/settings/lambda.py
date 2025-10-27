"""
Lambda-specific Django settings for AWS deployment.
"""

import os
import boto3
import json
from .base import *

# Override debug setting for Lambda
DEBUG = False

# Lambda-specific settings
ALLOWED_HOSTS = ['*']  # API Gateway handles domain validation

# Get secrets from AWS Secrets Manager
def get_aws_secrets():
    """Retrieve secrets from AWS Secrets Manager."""
    secret_name = os.environ.get('SECRET_NAME')
    if not secret_name:
        return {}

    try:
        session = boto3.session.Session()
        client = session.client(service_name='secretsmanager')

        get_secret_value_response = client.get_secret_value(SecretId=secret_name)
        secret = get_secret_value_response['SecretString']

        if secret:
            return json.loads(secret)
    except Exception as e:
        print(f"Error retrieving secrets: {e}")
        return {}

    return {}

# Get secrets from environment or Secrets Manager
secrets = get_aws_secrets()

# Database configuration from secrets
MONGODB_URI = os.environ.get('MONGODB_URI') or secrets.get('mongodb_uri')

# MongoDB settings for MongoEngine
MONGODB_SETTINGS = {
    'name': os.environ.get('MONGODB_NAME', 'aws_fullstack'),
    'host': MONGODB_URI,
    'connect': True,
    'connectTimeoutMS': 30000,
    'socketTimeoutMS': None,
    'socketKeepAlive': True,
    'socketKeepAliveTimeout': 30000,
    'maxPoolSize': 50,
    'maxIdleTimeMS': 300000,
    'retryWrites': True,
    'w': 'majority',
    'readPreference': 'secondaryPreferred',
    'authSource': 'admin',
}

# Redis configuration from environment or secrets
REDIS_URL = os.environ.get('REDIS_URL') or f"redis://:{secrets.get('redis_auth_token', '')}@{os.environ.get('REDIS_ENDPOINT', 'localhost:6379')}/0"

# Update cache configuration for Lambda
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 20,
                'retry_on_timeout': True,
                'socket_connect_timeout': 5,
                'socket_timeout': 5,
                'health_check_interval': 30,
            }
        },
        'KEY_PREFIX': 'aws_fullstack_lambda',
        'TIMEOUT': 300,
        'VERSION': 1,
    }
}

# Session configuration for Lambda
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# JWT Configuration from secrets
JWT_SECRET_KEY = secrets.get('jwt_secret_key') or SECRET_KEY
SIMPLE_JWT['SIGNING_KEY'] = JWT_SECRET_KEY

# SQS Configuration
SQS_QUEUE_URL = os.environ.get('SQS_QUEUE_URL')
SQS_REGION = os.environ.get('AWS_REGION', 'us-east-1')

# Celery configuration using SQS
CELERY_BROKER_URL = f"sqs://{SQS_QUEUE_URL}" if SQS_QUEUE_URL else None
CELERY_RESULT_BACKEND = 'cache+redis://' + REDIS_URL.split('://')[-1] if REDIS_URL else None

# Logging configuration for Lambda
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'lambda': {
            'format': '{"level": "%(levelname)s", "time": "%(asctime)s", "module": "%(module)s", "function": "%(funcName)s", "line": %(lineno)d, "message": "%(message)s"}',
        },
        'simple': {
            'format': '%(levelname)s %(message)s',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'lambda',
            'level': 'INFO',
        },
        'cloudwatch': {
            'class': 'logging.handlers.StreamHandler',
            'formatter': 'lambda',
            'level': 'INFO',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'apps': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'aws': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
        'boto3': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'botocore': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'urllib3': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
    },
}

# Security settings for Lambda
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# CORS settings for API Gateway
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_HEADERS = [
    'accept',
    'accept-encoding',
    'authorization',
    'content-type',
    'dnt',
    'origin',
    'user-agent',
    'x-csrftoken',
    'x-requested-with',
]

# File storage (no local files in Lambda)
MEDIA_URL = '/media/'
STATIC_URL = '/static/'
STATIC_ROOT = '/tmp/static/'
MEDIA_ROOT = '/tmp/media/'

# Database connections for Lambda
DATABASES = {}  # Not using Django ORM with MongoDB

# Performance optimizations for Lambda
CONN_MAX_AGE = 60
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# X-Ray tracing
XRAY_RECORDER = {
    'AWS_XRAY_TRACING_NAME': f"{ENVIRONMENT}-django-api",
    'AWS_XRAY_DAEMON_ADDRESS': '127.0.0.1:2000',
    'AWS_XRAY_CONTEXT_MISSING': 'LOG_ERROR',
}

# Middleware for Lambda
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.shared.middleware.RequestIDMiddleware',
    'apps.shared.middleware.LambdaWarmupMiddleware',
    'apps.shared.middleware.CacheMiddleware',
]

# REST Framework optimizations for Lambda
REST_FRAMEWORK = {
    **REST_FRAMEWORK,
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'apps.core.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
    ],
    'EXCEPTION_HANDLER': 'apps.shared.exceptions.lambda_exception_handler',
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour',
        'upload': '50/hour',
        'sensitive': '10/hour',
    },
}

# Email configuration (AWS SES integration)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'email-smtp.us-east-1.amazonaws.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = secrets.get('aws_ses_user', '')
EMAIL_HOST_PASSWORD = secrets.get('aws_ses_password', '')
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@yourcompany.com')

# Environment-specific settings
ENVIRONMENT = os.environ.get('ENVIRONMENT', 'production')
APP_VERSION = os.environ.get('APP_VERSION', '1.0.0')

# Health check configuration
HEALTH_CHECK_TIMEOUT = 10
HEALTH_CHECK_RETRIES = 3

# API Gateway specific settings
API_GATEWAY_TIMEOUT = 29  # Lambda timeout - 1 second buffer

# Warmup settings for Lambda
WARMUP_CONCURRENCY = int(os.environ.get('WARMUP_CONCURRENCY', '2'))

# Monitoring and metrics
METRICS_ENABLED = True
PERFORMANCE_MONITORING = True