"""
Validation error exception.

This module contains the validation error exception for application layer.
"""
from __future__ import annotations

from typing import List, Optional


class ValidationError(Exception):
    """
    Exception raised when data validation fails.

    This exception is used to indicate that input data has failed
    validation checks and contains details about the validation errors.
    """

    def __init__(
        self,
        message: str,
        errors: Optional[List[str]] = None,
        field: Optional[str] = None,
    ) -> None:
        """
        Initialize a ValidationError.

        Args:
            message: The error message
            errors: A list of specific validation errors
            field: The field that failed validation (optional)
        """
        super().__init__(message)
        self.message = message
        self.errors = errors or []
        self.field = field

    def to_dict(self) -> dict:
        """
        Convert the exception to a dictionary.

        Returns:
            A dictionary representation of the error
        """
        result = {
            "error": "ValidationError",
            "message": self.message,
        }

        if self.errors:
            result["errors"] = self.errors

        if self.field:
            result["field"] = self.field

        return result

    def __str__(self) -> str:
        """String representation of the ValidationError."""
        if self.errors:
            return f"{self.message}: {', '.join(self.errors)}"
        return self.message