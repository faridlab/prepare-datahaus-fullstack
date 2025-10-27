"""
URL configuration for AWS Full Stack Django project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods

# Health check endpoint
@require_http_methods(["GET"])
def health_check(request):
    """Health check endpoint for AWS services monitoring."""
    import json
    from django.core.cache import cache
    from apps.core.aws_utils import check_aws_services

    health_status = {
        'status': 'healthy',
        'version': getattr(settings, 'APP_VERSION', '1.0.0'),
        'environment': getattr(settings, 'ENVIRONMENT', 'unknown'),
        'services': {},
        'timestamp': str(__import__('datetime').datetime.utcnow().isoformat())
    }

    try:
        # Check cache (Redis)
        cache.set('health_check', 'ok', 10)
        if cache.get('health_check') == 'ok':
            health_status['services']['cache'] = 'healthy'
        else:
            health_status['services']['cache'] = 'unhealthy'
            health_status['status'] = 'degraded'
    except Exception as e:
        health_status['services']['cache'] = f'unhealthy: {str(e)}'
        health_status['status'] = 'unhealthy'

    # Check AWS services if in Lambda
    if hasattr(settings, 'AWS_SQS_QUEUE_URL'):
        try:
            aws_status = check_aws_services()
            health_status['services'].update(aws_status)

            # Update overall status based on AWS services
            if any('unhealthy' in status for status in aws_status.values()):
                health_status['status'] = 'degraded'
        except Exception as e:
            health_status['services']['aws'] = f'unhealthy: {str(e)}'
            health_status['status'] = 'unhealthy'

    # Determine HTTP status code
    status_code = 200 if health_status['status'] == 'healthy' else 503

    return JsonResponse(health_status, status=status_code)


# API info endpoint
@require_http_methods(["GET"])
def api_info(request):
    """API information endpoint."""
    info = {
        'name': getattr(settings, 'APP_NAME', 'AWS Full Stack Django API'),
        'version': getattr(settings, 'APP_VERSION', '1.0.0'),
        'environment': getattr(settings, 'ENVIRONMENT', 'unknown'),
        'documentation': {
            'swagger': '/api/docs/' if settings.DEBUG else None,
            'redoc': '/api/redoc/' if settings.DEBUG else None,
            'openapi': '/api/schema/' if settings.DEBUG else None,
        },
        'endpoints': {
            'auth': '/api/v1/auth/',
            'users': '/api/v1/users/',
            'products': '/api/v1/products/',
            'tasks': '/api/v1/tasks/',
            'health': '/health/',
        },
        'features': [
            'MongoDB Atlas',
            'AWS Lambda',
            'API Gateway',
            'ElastiCache (Redis)',
            'AWS Secrets Manager',
            'SQS Message Queuing',
            'JWT Authentication',
            'REST API',
        ]
    }

    return JsonResponse(info)


# API v1 URL patterns
v1_urlpatterns = [
    path('auth/', include('apps.core.urls')),
    path('users/', include('apps.users.urls')),
]

# API URL patterns
api_urlpatterns = [
    path('v1/', include(v1_urlpatterns)),
]

# Main URL patterns
urlpatterns = [
    path('admin/', admin.site.urls),
    path('health/', health_check, name='health_check'),
    path('', api_info, name='api_info'),
    path('api/', include(api_urlpatterns)),
]

# Debug toolbar URLs (only in development)
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Custom error handlers
handler404 = 'apps.shared.exceptions.handler404'
handler500 = 'apps.shared.exceptions.handler500'


# API Documentation URLs (only in development with drf-spectacular)
if settings.DEBUG and 'drf_spectacular' in settings.INSTALLED_APPS:
    from drf_spectacular.views import (
        SpectacularAPIView,
        SpectacularRedocView,
        SpectacularSwaggerView,
    )

    urlpatterns += [
        # API Documentation
        path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
        path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
        path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    ]


# Security headers middleware
class SecurityHeadersMiddleware:
    """Add security headers to API responses."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if not settings.DEBUG:
            # Security headers
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            response['X-XSS-Protection'] = '1; mode=block'
            response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
            response['Referrer-Policy'] = 'strict-origin-when-cross-origin'

            # Cache headers for API responses
            if request.path.startswith('/api/') and response.status_code == 200:
                response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
                response['Pragma'] = 'no-cache'
                response['Expires'] = '0'

        return response


# Add security middleware if not in development
if not settings.DEBUG:
    from django.conf import settings
    settings.MIDDLEWARE.insert(0, 'config.urls.SecurityHeadersMiddleware')