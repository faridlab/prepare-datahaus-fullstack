"""
Password hasher application service.

This module contains the password hashing service.
"""
from __future__ import annotations

import secrets
from typing import Protocol

from passlib.context import CryptContext


class PasswordHasher(Protocol):
    """Protocol for password hashing services."""

    async def hash(self, password: str) -> str:
        """Hash a password."""
        ...

    async def verify(self, password: str, hashed: str) -> bool:
        """Verify a password against a hash."""
        ...


class BcryptPasswordHasher:
    """
    Bcrypt-based password hasher implementation.

    This service provides secure password hashing using bcrypt.
    """

    def __init__(self) -> None:
        """Initialize the password hasher."""
        self._pwd_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto",
            bcrypt__rounds=12,
        )

    async def hash(self, password: str) -> str:
        """
        Hash a password using bcrypt.

        Args:
            password: The plain text password to hash

        Returns:
            The hashed password
        """
        return self._pwd_context.hash(password)

    async def verify(self, password: str, hashed: str) -> bool:
        """
        Verify a password against a bcrypt hash.

        Args:
            password: The plain text password to verify
            hashed: The hashed password to verify against

        Returns:
            True if the password matches, False otherwise
        """
        return self._pwd_context.verify(password, hashed)


class InsecurePasswordHasher:
    """
    Insecure password hasher for testing only.

    This service should only be used in testing environments.
    """

    async def hash(self, password: str) -> str:
        """
        Hash a password using a simple, insecure method.

        Args:
            password: The plain text password to hash

        Returns:
            The "hashed" password
        """
        # This is insecure and should only be used for testing
        return f"hash_{password}_{secrets.token_hex(8)}"

    async def verify(self, password: str, hashed: str) -> bool:
        """
        Verify a password against the insecure hash.

        Args:
            password: The plain text password to verify
            hashed: The "hashed" password to verify against

        Returns:
            True if the password matches, False otherwise
        """
        # Simple verification for testing
        return hashed.startswith(f"hash_{password}_")