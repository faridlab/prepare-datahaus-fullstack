"""
Custom middleware for the application.
"""

import uuid
import time
import logging
from typing import Callable
from django.http import HttpRequest, HttpResponse
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.conf import settings

logger = logging.getLogger(__name__)


class RequestIDMiddleware(MiddlewareMixin):
    """Add unique request ID to each request for tracing."""

    def process_request(self, request: HttpRequest) -> None:
        """Add request ID to request object."""
        request.correlation_id = str(uuid.uuid4())
        request.start_time = time.time()

        # Add correlation ID to headers for downstream services
        request.META['HTTP_X_CORRELATION_ID'] = request.correlation_id

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Add request ID to response headers."""
        if hasattr(request, 'correlation_id'):
            response['X-Correlation-ID'] = request.correlation_id

        # Add request duration
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            response['X-Response-Time'] = f"{duration:.3f}s"

        return response


class RequestLoggingMiddleware(MiddlewareMixin):
    """Log all requests and responses."""

    def process_request(self, request: HttpRequest) -> None:
        """Log incoming request."""
        logger.info(
            "Incoming request",
            extra={
                'method': request.method,
                'path': request.path,
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'remote_addr': self._get_client_ip(request),
                'correlation_id': getattr(request, 'correlation_id', None)
            }
        )

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Log response."""
        logger.info(
            "Response sent",
            extra={
                'status_code': response.status_code,
                'method': request.method,
                'path': request.path,
                'correlation_id': getattr(request, 'correlation_id', None)
            }
        )
        return response

    def _get_client_ip(self, request: HttpRequest) -> str:
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR', 'unknown')


class CacheMiddleware(MiddlewareMixin):
    """Cache middleware for API responses."""

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Cache GET requests."""
        if (request.method == 'GET' and
            response.status_code == 200 and
            'application/json' in response.get('Content-Type', '')):

            # Generate cache key
            cache_key = f"api_cache:{request.path}:{hash(str(request.GET))}"

            # Get cache duration from headers or default
            cache_duration = getattr(settings, 'API_CACHE_DURATION', 300)

            # Cache the response
            cache_data = {
                'content': response.content,
                'content_type': response.get('Content-Type', 'application/json'),
                'status_code': response.status_code
            }
            cache.set(cache_key, cache_data, cache_duration)

        return response


class SecurityMiddleware(MiddlewareMixin):
    """Security headers middleware."""

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Add security headers."""
        if not settings.DEBUG:
            # Security headers
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            response['X-XSS-Protection'] = '1; mode=block'
            response['Referrer-Policy'] = 'strict-origin-when-cross-origin'

            # CSP header (if configured)
            csp_policy = getattr(settings, 'CSP_POLICY', None)
            if csp_policy:
                response['Content-Security-Policy'] = csp_policy

            # HSTS (if HTTPS)
            if request.is_secure():
                response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        return response


class RateLimitMiddleware(MiddlewareMixin):
    """Rate limiting middleware."""

    def process_request(self, request: HttpRequest) -> HttpResponse:
        """Check rate limits."""
        if hasattr(request, 'user') and request.user.is_authenticated:
            client_id = str(request.user.user_id)
            limit = getattr(settings, 'RATE_LIMIT_AUTHENTICATED', 1000)
        else:
            client_id = self._get_client_ip(request)
            limit = getattr(settings, 'RATE_LIMIT_ANONYMOUS', 100)

        window = getattr(settings, 'RATE_LIMIT_WINDOW', 3600)  # 1 hour

        # Check rate limit
        if not self._check_rate_limit(client_id, limit, window):
            logger.warning(
                "Rate limit exceeded",
                extra={
                    'client_id': client_id,
                    'limit': limit,
                    'window': window,
                    'correlation_id': getattr(request, 'correlation_id', None)
                }
            )
            from django.http import HttpResponse
            return HttpResponse(
                '{"error": {"code": "RATE_LIMIT_EXCEEDED", "message": "Too many requests"}}',
                status=429,
                content_type='application/json'
            )

        return None

    def _get_client_ip(self, request: HttpRequest) -> str:
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR', 'unknown')

    def _check_rate_limit(self, client_id: str, limit: int, window: int) -> bool:
        """Check if client exceeds rate limit."""
        cache_key = f"rate_limit:{client_id}"
        current_count = cache.get(cache_key, 0)

        if current_count >= limit:
            return False

        # Increment counter
        new_count = cache.incr(cache_key)

        # Set expiry if first request
        if new_count == 1:
            cache.set(cache_key, 1, window)

        return new_count <= limit


class LambdaWarmupMiddleware(MiddlewareMixin):
    """Lambda warmup middleware for cold start optimization."""

    def process_request(self, request: HttpRequest) -> HttpResponse:
        """Handle warmup requests."""
        # Check if this is a warmup request
        if (request.path == '/warmup' or
            request.META.get('HTTP_USER_AGENT', '').startswith('AWS-Lambda')):
            logger.info("Lambda warmup request received")
            from django.http import JsonResponse
            return JsonResponse({
                'status': 'warm',
                'timestamp': time.time(),
                'memory_usage': self._get_memory_usage()
            })

        return None

    def _get_memory_usage(self) -> int:
        """Get current memory usage in MB."""
        try:
            import psutil
            process = psutil.Process()
            return int(process.memory_info().rss / 1024 / 1024)
        except ImportError:
            return 0


class DatabaseConnectionMiddleware(MiddlewareMixin):
    """Database connection middleware for MongoDB."""

    def process_request(self, request: HttpRequest) -> None:
        """Initialize database connection."""
        try:
            # Test MongoDB connection
            from mongoengine import connection
            if connection.get_db():
                logger.debug("MongoDB connection established")
            else:
                logger.warning("MongoDB connection not established")
        except Exception as e:
            logger.error(f"MongoDB connection error: {e}")

    def process_response(self, request: HttpRequest, response: HttpResponse) -> HttpResponse:
        """Close database connection."""
        try:
            from mongoengine import connection
            connection.disconnect()
            logger.debug("MongoDB connection closed")
        except Exception as e:
            logger.error(f"Error closing MongoDB connection: {e}")

        return response