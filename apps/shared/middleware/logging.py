"""
Logging middleware for request/response logging.

This module contains middleware for logging HTTP requests and responses
with correlation IDs for distributed tracing.
"""
import time
import uuid

from django.utils.deprecation import MiddlewareMixin
import structlog

logger = structlog.get_logger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log HTTP requests and responses.

    This middleware adds correlation IDs to requests and logs
    detailed information about incoming requests and outgoing responses.
    """

    def __init__(self, get_response):
        """Initialize the middleware."""
        super().__init__(get_response)
        self.get_response = get_response

    def __call__(self, request):
        """Process the request and log it."""
        # Generate correlation ID if not present
        correlation_id = request.META.get("HTTP_X_CORRELATION_ID")
        if not correlation_id:
            correlation_id = str(uuid.uuid4())
            request.META["HTTP_X_CORRELATION_ID"] = correlation_id

        # Add correlation ID to logger context
        logger = structlog.get_logger(__name__).bind(
            correlation_id=correlation_id,
            method=request.method,
            path=request.get_full_path(),
        )

        # Start timing
        start_time = time.time()

        # Log request
        logger.info(
            "Incoming request",
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
            remote_addr=self._get_client_ip(request),
        )

        # Process request
        response = self.get_response(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log response
        logger.info(
            "Outgoing response",
            status_code=response.status_code,
            duration_ms=round(duration * 1000, 2),
            content_length=len(response.content),
        )

        # Add correlation ID to response headers
        response["X-Correlation-ID"] = correlation_id

        return response

    def _get_client_ip(self, request):
        """
        Get the client IP address from the request.

        Args:
            request: The Django request object

        Returns:
            The client IP address
        """
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0].strip()
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip