"""
User Created domain event.

This module contains the UserCreatedEvent which is raised when a new user
is created in the system.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any


class UserCreatedEvent:
    """
    Domain event raised when a user is created.

    This event contains information about the newly created user and can be
    used to trigger side effects like sending welcome emails or notifications.
    """

    def __init__(
        self,
        user_id: uuid.UUID,
        email: str,
        name: str,
        occurred_at: datetime,
    ) -> None:
        """
        Initialize a new UserCreatedEvent.

        Args:
            user_id: The unique identifier of the created user
            email: The email address of the created user
            name: The name of the created user
            occurred_at: When the event occurred
        """
        self._user_id = user_id
        self._email = email
        self._name = name
        self._occurred_at = occurred_at

    @property
    def user_id(self) -> uuid.UUID:
        """Get the user ID."""
        return self._user_id

    @property
    def email(self) -> str:
        """Get the email address."""
        return self._email

    @property
    def name(self) -> str:
        """Get the user name."""
        return self._name

    @property
    def occurred_at(self) -> datetime:
        """Get when the event occurred."""
        return self._occurred_at

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the event to a dictionary.

        Returns:
            A dictionary representation of the event
        """
        return {
            "event_type": "UserCreatedEvent",
            "user_id": str(self._user_id),
            "email": self._email,
            "name": self._name,
            "occurred_at": self._occurred_at.isoformat(),
        }

    def __repr__(self) -> str:
        """String representation of the UserCreatedEvent."""
        return (
            f"UserCreatedEvent(user_id={self._user_id}, "
            f"email={self._email}, name={self._name})"
        )