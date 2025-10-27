"""
User already exists error exception.

This module contains the user already exists error exception.
"""
from __future__ import annotations


class UserAlreadyExistsError(Exception):
    """
    Exception raised when trying to create a user that already exists.

    This exception is used when attempting to create a user with an
    email address that is already registered in the system.
    """

    def __init__(self, email: str) -> None:
        """
        Initialize a UserAlreadyExistsError.

        Args:
            email: The email address that already exists
        """
        self.email = email
        super().__init__(f"User with email '{email}' already exists")

    def to_dict(self) -> dict:
        """
        Convert the exception to a dictionary.

        Returns:
            A dictionary representation of the error
        """
        return {
            "error": "UserAlreadyExistsError",
            "message": str(self),
            "email": self.email,
        }