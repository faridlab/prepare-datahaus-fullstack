"""
User domain service.

This module contains domain services that encapsulate business logic
that doesn't naturally fit within entities or value objects.
"""
from __future__ import annotations

import uuid
from typing import Protocol

from ..repositories.user_repository import UserRepository
from ..value_objects.email import Email


class PasswordHasher(Protocol):
    """Protocol for password hashing services."""

    async def hash(self, password: str) -> str:
        """Hash a password."""
        ...


class UserDomainService:
    """
    Domain service for user-related business logic.

    This service contains business logic that involves multiple entities
    or external dependencies that don't belong in a single entity.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
    ) -> None:
        """
        Initialize the UserDomainService.

        Args:
            user_repository: Repository for user data access
            password_hasher: Service for hashing passwords
        """
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    async def is_email_available(self, email: Email) -> bool:
        """
        Check if an email address is available for registration.

        Args:
            email: The email address to check

        Returns:
            True if the email is available, False if it's already in use
        """
        return not await self._user_repository.exists_by_email(email.value)

    async def validate_user_creation(
        self,
        email: Email,
        name: str,
        password: str,
    ) -> list[str]:
        """
        Validate user creation data and return a list of validation errors.

        Args:
            email: The email address
            name: The user's name
            password: The plain text password

        Returns:
            A list of validation error messages (empty if valid)
        """
        errors = []

        # Check if email is already in use
        if await self._user_repository.exists_by_email(email.value):
            errors.append("Email address is already in use")

        # Validate name
        if not name or not name.strip():
            errors.append("Name is required")
        elif len(name.strip()) < 2:
            errors.append("Name must be at least 2 characters long")

        # Validate password
        if not password:
            errors.append("Password is required")
        elif len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        elif not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one digit")
        elif not any(c.isupper() for c in password):
            errors.append("Password must contain at least one uppercase letter")
        elif not any(c.islower() for c in password):
            errors.append("Password must contain at least one lowercase letter")

        return errors

    async def generate_unique_user_id(self) -> uuid.UUID:
        """
        Generate a unique user ID.

        This method generates a UUID and ensures it doesn't already exist.

        Returns:
            A unique UUID for a new user
        """
        while True:
            user_id = uuid.uuid4()
            if not await self._user_repository.exists_by_id(user_id):
                return user_id

    async def hash_password(self, password: str) -> str:
        """
        Hash a password using the configured password hasher.

        Args:
            password: The plain text password to hash

        Returns:
            The hashed password
        """
        return await self._password_hasher.hash(password)