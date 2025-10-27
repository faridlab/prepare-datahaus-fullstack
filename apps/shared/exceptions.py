"""
Shared exceptions for the application.

This module contains custom exception classes that are used
across different layers of the application.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from rest_framework import status
from rest_framework.exceptions import APIException


class AppException(APIException):
    """
    Base exception for application-specific errors.

    This exception provides a structured way to handle application
    errors with consistent error responses.
    """

    def __init__(
        self,
        detail: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Initialize the AppException.

        Args:
            detail: Human-readable error message
            status_code: HTTP status code
            error_code: Machine-readable error code
            extra_data: Additional error data
        """
        self.error_code = error_code
        self.extra_data = extra_data or {}
        super().__init__(detail, status_code)

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert the exception to a dictionary.

        Returns:
            A dictionary representation of the error
        """
        response = {
            "error": self.error_code or self.__class__.__name__,
            "message": self.detail,
        }

        if self.extra_data:
            response.update(self.extra_data)

        return response


class NotFoundError(AppException):
    """Exception raised when a resource is not found."""

    def __init__(self, detail: str = "Resource not found", **kwargs) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
            **kwargs,
        )


class PermissionError(AppException):
    """Exception raised when access is forbidden."""

    def __init__(self, detail: str = "Permission denied", **kwargs) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="PERMISSION_DENIED",
            **kwargs,
        )


class AuthenticationError(AppException):
    """Exception raised when authentication fails."""

    def __init__(self, detail: str = "Authentication failed", **kwargs) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_FAILED",
            **kwargs,
        )


class ValidationError(AppException):
    """Exception raised when validation fails."""

    def __init__(
        self,
        detail: str = "Validation failed",
        errors: Optional[List[str]] = None,
        field: Optional[str] = None,
        **kwargs,
    ) -> None:
        extra_data = {}
        if errors:
            extra_data["errors"] = errors
        if field:
            extra_data["field"] = field

        super().__init__(
            detail=detail,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="VALIDATION_ERROR",
            extra_data=extra_data,
            **kwargs,
        )


class ConflictError(AppException):
    """Exception raised when a conflict occurs."""

    def __init__(self, detail: str = "Resource conflict", **kwargs) -> None:
        super().__init__(
            detail=detail,
            status_code=status.HTTP_409_CONFLICT,
            error_code="CONFLICT",
            **kwargs,
        )


class RateLimitError(AppException):
    """Exception raised when rate limit is exceeded."""

    def __init__(
        self,
        detail: str = "Rate limit exceeded",
        retry_after: Optional[int] = None,
        **kwargs,
    ) -> None:
        extra_data = kwargs.pop("extra_data", {})
        if retry_after:
            extra_data["retry_after"] = retry_after

        super().__init__(
            detail=detail,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="RATE_LIMIT_EXCEEDED",
            extra_data=extra_data,
            **kwargs,
        )


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF.

    This handler converts our custom exceptions to consistent
    API responses.
    """
    from rest_framework.views import exception_handler
    from rest_framework.response import Response

    # Let DRF handle standard exceptions first
    response = exception_handler(exc, context)

    # Handle our custom exceptions
    if isinstance(exc, AppException):
        return Response(exc.to_dict(), status=exc.status_code)

    # Handle Django's Http404
    if exc.__class__.__name__ == "Http404":
        return Response(
            NotFoundError().to_dict(),
            status=status.HTTP_404_NOT_FOUND,
        )

    # Handle Django's PermissionDenied
    if exc.__class__.__name__ == "PermissionDenied":
        return Response(
            PermissionError().to_dict(),
            status=status.HTTP_403_FORBIDDEN,
        )

    # If there's already a response, return it
    if response is not None:
        return response

    # Fallback to generic error
    return Response(
        {
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )