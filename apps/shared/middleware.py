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

            # HSTS (if HTTPS)
            if request.is_secure():
                response['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'

        return response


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