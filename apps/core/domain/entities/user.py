"""
User domain entity.

This module contains the User entity which represents a user in the domain model.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from ..value_objects.email import Email
from ..events.user_created_event import UserCreatedEvent


class User:
    """
    User entity representing a user in the system.

    This entity follows the domain-driven design principles and contains
    business logic related to users.
    """

    def __init__(
        self,
        id: uuid.UUID,
        email: Email,
        name: str,
        password_hash: str,
        is_active: bool = True,
        is_verified: bool = False,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> None:
        """
        Initialize a new User instance.

        Args:
            id: Unique identifier for the user
            email: User's email address (value object)
            name: User's full name
            password_hash: Hashed password
            is_active: Whether the user account is active
            is_verified: Whether the user's email is verified
            created_at: When the user was created
            updated_at: When the user was last updated
        """
        self._id = id
        self._email = email
        self._name = name
        self._password_hash = password_hash
        self._is_active = is_active
        self._is_verified = is_verified
        self._created_at = created_at or datetime.utcnow()
        self._updated_at = updated_at or datetime.utcnow()
        self._domain_events: list = []

    @property
    def id(self) -> uuid.UUID:
        """Get the user's unique identifier."""
        return self._id

    @property
    def email(self) -> Email:
        """Get the user's email address."""
        return self._email

    @property
    def name(self) -> str:
        """Get the user's name."""
        return self._name

    @property
    def password_hash(self) -> str:
        """Get the user's password hash."""
        return self._password_hash

    @property
    def is_active(self) -> bool:
        """Check if the user account is active."""
        return self._is_active

    @property
    def is_verified(self) -> bool:
        """Check if the user's email is verified."""
        return self._is_verified

    @property
    def created_at(self) -> datetime:
        """Get when the user was created."""
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        """Get when the user was last updated."""
        return self._updated_at

    @property
    def domain_events(self) -> list:
        """Get domain events raised by this entity."""
        return self._domain_events.copy()

    def change_name(self, new_name: str) -> None:
        """
        Change the user's name.

        Args:
            new_name: The new name for the user

        Raises:
            ValueError: If the new name is empty or invalid
        """
        if not new_name or not new_name.strip():
            raise ValueError("Name cannot be empty")

        if len(new_name.strip()) < 2:
            raise ValueError("Name must be at least 2 characters long")

        self._name = new_name.strip()
        self._updated_at = datetime.utcnow()

    def change_email(self, new_email: Email) -> None:
        """
        Change the user's email address.

        Args:
            new_email: The new email address (value object)
        """
        self._email = new_email
        self._is_verified = False  # Email verification required after change
        self._updated_at = datetime.utcnow()

    def change_password(self, new_password_hash: str) -> None:
        """
        Change the user's password.

        Args:
            new_password_hash: The new password hash
        """
        self._password_hash = new_password_hash
        self._updated_at = datetime.utcnow()

    def activate(self) -> None:
        """Activate the user account."""
        self._is_active = True
        self._updated_at = datetime.utcnow()

    def deactivate(self) -> None:
        """Deactivate the user account."""
        self._is_active = False
        self._updated_at = datetime.utcnow()

    def verify_email(self) -> None:
        """Mark the user's email as verified."""
        self._is_verified = True
        self._updated_at = datetime.utcnow()

    def clear_domain_events(self) -> None:
        """Clear all domain events from this entity."""
        self._domain_events.clear()

    @classmethod
    def create(
        cls,
        email: Email,
        name: str,
        password_hash: str,
    ) -> User:
        """
        Create a new user instance.

        This factory method creates a new user and raises the appropriate
        domain events.

        Args:
            email: User's email address (value object)
            name: User's full name
            password_hash: Hashed password

        Returns:
            A new User instance

        Raises:
            ValueError: If any of the required fields are invalid
        """
        user_id = uuid.uuid4()
        user = cls(
            id=user_id,
            email=email,
            name=name,
            password_hash=password_hash,
            is_active=True,
            is_verified=False,
        )

        # Raise domain event for user creation
        user._domain_events.append(
            UserCreatedEvent(
                user_id=user_id,
                email=email.value,
                name=name,
                occurred_at=datetime.utcnow(),
            )
        )

        return user

    def __eq__(self, other: object) -> bool:
        """Check equality based on user ID."""
        if not isinstance(other, User):
            return False
        return self._id == other._id

    def __hash__(self) -> int:
        """Generate hash based on user ID."""
        return hash(self._id)

    def __repr__(self) -> str:
        """String representation of the User entity."""
        return f"User(id={self._id}, email={self._email}, name={self._name})"