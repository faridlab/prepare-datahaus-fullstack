"""
User validation service.

This module contains the user validation service for validating user data.
"""
from __future__ import annotations

from typing import List

from ..commands.create_user_command import CreateUserCommand
from ..exceptions.validation_error import ValidationError


class UserValidationService:
    """
    Service for validating user data.

    This service provides validation logic for user-related data
    to ensure it meets business requirements.
    """

    def __init__(self) -> None:
        """Initialize the validation service."""
        pass

    async def validate_create_user_command(self, command: CreateUserCommand) -> None:
        """
        Validate a create user command.

        Args:
            command: The command to validate

        Raises:
            ValidationError: If the command data is invalid
        """
        errors = await self._validate_user_data(
            email=command.email,
            name=command.name,
            password=command.password,
        )

        if errors:
            raise ValidationError("User validation failed", errors)

    async def _validate_user_data(
        self,
        email: str,
        name: str,
        password: str,
    ) -> List[str]:
        """
        Validate user data and return a list of validation errors.

        Args:
            email: The email address to validate
            name: The name to validate
            password: The password to validate

        Returns:
            A list of validation error messages (empty if valid)
        """
        errors = []

        # Validate email
        email_errors = self._validate_email(email)
        errors.extend(email_errors)

        # Validate name
        name_errors = self._validate_name(name)
        errors.extend(name_errors)

        # Validate password
        password_errors = self._validate_password(password)
        errors.extend(password_errors)

        return errors

    def _validate_email(self, email: str) -> List[str]:
        """
        Validate an email address.

        Args:
            email: The email address to validate

        Returns:
            A list of validation error messages
        """
        errors = []

        if not email or not email.strip():
            errors.append("Email is required")
            return errors

        email = email.strip().lower()

        # Basic email format validation
        if "@" not in email:
            errors.append("Email must contain @ symbol")
        elif "." not in email.split("@")[1]:
            errors.append("Email must have a valid domain")
        elif len(email) > 254:  # RFC 5321 limit
            errors.append("Email is too long")

        return errors

    def _validate_name(self, name: str) -> List[str]:
        """
        Validate a user name.

        Args:
            name: The name to validate

        Returns:
            A list of validation error messages
        """
        errors = []

        if not name or not name.strip():
            errors.append("Name is required")
            return errors

        name = name.strip()

        if len(name) < 2:
            errors.append("Name must be at least 2 characters long")
        elif len(name) > 100:
            errors.append("Name must be less than 100 characters long")

        return errors

    def _validate_password(self, password: str) -> List[str]:
        """
        Validate a password.

        Args:
            password: The password to validate

        Returns:
            A list of validation error messages
        """
        errors = []

        if not password:
            errors.append("Password is required")
            return errors

        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        elif len(password) > 128:
            errors.append("Password must be less than 128 characters long")

        # Check for at least one digit
        if not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one digit")

        # Check for at least one uppercase letter
        if not any(c.isupper() for c in password):
            errors.append("Password must contain at least one uppercase letter")

        # Check for at least one lowercase letter
        if not any(c.islower() for c in password):
            errors.append("Password must contain at least one lowercase letter")

        # Check for at least one special character
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in password):
            errors.append("Password must contain at least one special character")

        return errors