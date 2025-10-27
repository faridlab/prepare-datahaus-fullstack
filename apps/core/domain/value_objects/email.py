"""
Email value object.

This module contains the Email value object which represents an email address
in the domain model.
"""
from __future__ import annotations

import re
from typing import Any


class Email:
    """
    Email value object representing an email address.

    This value object encapsulates email validation logic and ensures
    that email addresses are always in a valid format.
    """

    # Regular expression for email validation
    _EMAIL_REGEX = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )

    def __init__(self, value: str) -> None:
        """
        Initialize a new Email instance.

        Args:
            value: The email address string

        Raises:
            ValueError: If the email address is invalid
        """
        if not isinstance(value, str):
            raise TypeError("Email must be a string")

        email = value.strip().lower()

        if not email:
            raise ValueError("Email cannot be empty")

        if not self._is_valid_email(email):
            raise ValueError(f"Invalid email address: {email}")

        self._value = email

    @property
    def value(self) -> str:
        """Get the email address value."""
        return self._value

    def _is_valid_email(self, email: str) -> bool:
        """
        Validate the email address format.

        Args:
            email: The email address to validate

        Returns:
            True if the email is valid, False otherwise
        """
        return bool(self._EMAIL_REGEX.match(email))

    def is_equal_to(self, other: Email) -> bool:
        """
        Check if this email is equal to another email.

        Args:
            other: The other Email value object

        Returns:
            True if the emails are equal, False otherwise
        """
        if not isinstance(other, Email):
            return False
        return self._value == other._value

    def get_domain(self) -> str:
        """
        Get the domain part of the email address.

        Returns:
            The domain part of the email
        """
        return self._value.split('@')[1]

    def get_local_part(self) -> str:
        """
        Get the local part (before @) of the email address.

        Returns:
            The local part of the email
        """
        return self._value.split('@')[0]

    @classmethod
    def create(cls, value: str) -> Email:
        """
        Factory method to create an Email instance.

        Args:
            value: The email address string

        Returns:
            A new Email instance

        Raises:
            ValueError: If the email address is invalid
        """
        return cls(value)

    def __str__(self) -> str:
        """String representation of the Email value object."""
        return self._value

    def __repr__(self) -> str:
        """Detailed string representation of the Email value object."""
        return f"Email(value='{self._value}')"

    def __eq__(self, other: object) -> bool:
        """Check equality based on email value."""
        if not isinstance(other, Email):
            return False
        return self._value == other._value

    def __hash__(self) -> int:
        """Generate hash based on email value."""
        return hash(self._value)

    def __lt__(self, other: Any) -> bool:
        """Less than comparison for sorting."""
        if not isinstance(other, Email):
            return NotImplemented
        return self._value < other._value

    def __le__(self, other: Any) -> bool:
        """Less than or equal comparison."""
        if not isinstance(other, Email):
            return NotImplemented
        return self._value <= other._value

    def __gt__(self, other: Any) -> bool:
        """Greater than comparison."""
        if not isinstance(other, Email):
            return NotImplemented
        return self._value > other._value

    def __ge__(self, other: Any) -> bool:
        """Greater than or equal comparison."""
        if not isinstance(other, Email):
            return NotImplemented
        return self._value >= other._value