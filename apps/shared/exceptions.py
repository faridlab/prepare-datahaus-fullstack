"""
Custom exception handling for the application.
"""

import logging
import traceback
from typing import Dict, Any
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler
from django.http import Http404
from django.core.exceptions import ValidationError as DjangoValidationError

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Base API error class."""

    def __init__(self, message: str, error_code: str = None, details: Dict[str, Any] = None):
        self.message = message
        self.error_code = error_code or self.__class__.__name__
        self.details = details or {}
        super().__init__(message)


class ValidationError(APIError):
    """Validation error."""

    def __init__(self, message: str, field: str = None, details: Dict[str, Any] = None):
        super().__init__(message, 'VALIDATION_ERROR', details)
        self.field = field


class AuthenticationError(APIError):
    """Authentication error."""

    def __init__(self, message: str = "Authentication failed", details: Dict[str, Any] = None):
        super().__init__(message, 'AUTHENTICATION_ERROR', details)


class AuthorizationError(APIError):
    """Authorization error."""

    def __init__(self, message: str = "Permission denied", details: Dict[str, Any] = None):
        super().__init__(message, 'AUTHORIZATION_ERROR', details)


class NotFoundError(APIError):
    """Resource not found error."""

    def __init__(self, message: str = "Resource not found", details: Dict[str, Any] = None):
        super().__init__(message, 'NOT_FOUND_ERROR', details)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF views.

    Args:
        exc: Exception instance
        context: Request context

    Returns:
        Response with error details
    """
    # Call DRF's default exception handler first
    response = exception_handler(exc, context)

    # If DRF couldn't handle the exception, create custom response
    if response is None:
        if isinstance(exc, Http404):
            response = Response(
                {
                    'error': {
                        'code': 'NOT_FOUND',
                        'message': 'Resource not found',
                        'details': {}
                    }
                },
                status=status.HTTP_404_NOT_FOUND
            )
        elif isinstance(exc, DjangoValidationError):
            response = Response(
                {
                    'error': {
                        'code': 'VALIDATION_ERROR',
                        'message': str(exc),
                        'details': {}
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        elif isinstance(exc, APIError):
            status_code = get_status_code_for_error(exc)
            response = Response(
                {
                    'error': {
                        'code': exc.error_code,
                        'message': exc.message,
                        'details': exc.details
                    }
                },
                status=status_code
            )
        else:
            # Unknown exception - log and return generic error
            logger.error(f"Unhandled exception: {exc}", exc_info=True)
            response = Response(
                {
                    'error': {
                        'code': 'INTERNAL_SERVER_ERROR',
                        'message': 'An unexpected error occurred',
                        'details': {}
                    }
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Add correlation ID if available
    request = context.get('request')
    if request and hasattr(request, 'correlation_id'):
        if not hasattr(response, 'data'):
            response.data = {}
        response.data['correlation_id'] = request.correlation_id

    # Add debug information in development
    from django.conf import settings
    if settings.DEBUG and isinstance(exc, Exception):
        if not hasattr(response, 'data'):
            response.data = {}
        response.data['debug'] = {
            'exception_type': exc.__class__.__name__,
            'message': str(exc),
            'traceback': traceback.format_exc()
        }

    return response


def lambda_exception_handler(exc, context):
    """
    Exception handler specifically for Lambda environment.

    Args:
        exc: Exception instance
        context: Request context

    Returns:
        Response with error details for API Gateway
    """
    response = custom_exception_handler(exc, context)

    # Add Lambda-specific headers
    if hasattr(response, 'headers'):
        response.headers.update({
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
            'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
        })

    return response


def get_status_code_for_error(error: APIError) -> int:
    """Get appropriate HTTP status code for error type."""
    status_mapping = {
        ValidationError: status.HTTP_400_BAD_REQUEST,
        AuthenticationError: status.HTTP_401_UNAUTHORIZED,
        AuthorizationError: status.HTTP_403_FORBIDDEN,
        NotFoundError: status.HTTP_404_NOT_FOUND,
    }

    return status_mapping.get(type(error), status.HTTP_500_INTERNAL_SERVER_ERROR)


def handler404(request, exception):
    """Custom 404 handler."""
    return Response(
        {
            'error': {
                'code': 'NOT_FOUND',
                'message': 'The requested resource was not found',
                'details': {
                    'path': request.path,
                    'method': request.method
                }
            }
        },
        status=status.HTTP_404_NOT_FOUND
    )


def handler500(request):
    """Custom 500 handler."""
    return Response(
        {
            'error': {
                'code': 'INTERNAL_SERVER_ERROR',
                'message': 'An internal server error occurred',
                'details': {}
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR
    )