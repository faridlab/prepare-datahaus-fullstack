"""
Repository error exception.

This module contains the repository error exception for infrastructure layer.
"""
from __future__ import annotations


class RepositoryError(Exception):
    """
    Exception raised when repository operations fail.

    This exception is used to encapsulate errors that occur during
    database operations in the repository layer.
    """

    def __init__(self, message: str, original_error: Optional[Exception] = None) -> None:
        """
        Initialize a RepositoryError.

        Args:
            message: The error message
            original_error: The original exception that caused this error
        """
        self.message = message
        self.original_error = original_error
        super().__init__(message)

    def to_dict(self) -> dict:
        """
        Convert the exception to a dictionary.

        Returns:
            A dictionary representation of the error
        """
        return {
            "error": "RepositoryError",
            "message": self.message,
        }

    def __str__(self) -> str:
        """String representation of the RepositoryError."""
        return self.message