"""
Create user command.

This module contains the command object for creating a new user.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CreateUserCommand:
    """
    Command for creating a new user.

    This command object encapsulates all the data needed to create a user
    and is passed to the CreateUserUseCase for execution.
    """

    email: str
    name: str
    password: str

    def __post_init__(self) -> None:
        """Validate the command data after initialization."""
        if not isinstance(self.email, str):
            raise TypeError("Email must be a string")
        if not isinstance(self.name, str):
            raise TypeError("Name must be a string")
        if not isinstance(self.password, str):
            raise TypeError("Password must be a string")

        # Basic validation
        if not self.email.strip():
            raise ValueError("Email cannot be empty")
        if not self.name.strip():
            raise ValueError("Name cannot be empty")
        if not self.password:
            raise ValueError("Password cannot be empty")

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the command to a dictionary.

        Returns:
            A dictionary representation of the command
        """
        return {
            "email": self.email,
            "name": self.name,
            "password": self.password,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CreateUserCommand:
        """
        Create a command from a dictionary.

        Args:
            data: Dictionary containing command data

        Returns:
            A new CreateUserCommand instance
        """
        return cls(
            email=data["email"],
            name=data["name"],
            password=data["password"],
        )