"""
User data transfer object.

This module contains the DTO for transferring user data between layers.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, EmailStr, Field

from ...domain.entities.user import User


class UserDto(BaseModel):
    """
    Data transfer object for user information.

    This DTO is used to transfer user data between the application
    layer and the presentation layer, providing a clean interface
    that doesn't expose domain entities directly.
    """

    id: uuid.UUID = Field(..., description="Unique identifier for the user")
    email: EmailStr = Field(..., description="User's email address")
    name: str = Field(..., description="User's full name")
    is_active: bool = Field(..., description="Whether the user account is active")
    is_verified: bool = Field(..., description="Whether the user's email is verified")
    created_at: datetime = Field(..., description="When the user was created")
    updated_at: datetime = Field(..., description="When the user was last updated")

    class Config:
        """Pydantic configuration."""
        from_attributes = True
        json_encoders = {
            uuid.UUID: lambda v: str(v),
            datetime: lambda v: v.isoformat(),
        }

    @classmethod
    def from_entity(cls, user: User) -> UserDto:
        """
        Create a DTO from a User domain entity.

        Args:
            user: The User domain entity

        Returns:
            A UserDto instance
        """
        return cls(
            id=user.id,
            email=user.email.value,
            name=user.name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    def to_dict(self) -> dict[str, Any]:
        """
        Convert the DTO to a dictionary.

        Returns:
            A dictionary representation of the DTO
        """
        return {
            "id": str(self.id),
            "email": self.email,
            "name": self.name,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }