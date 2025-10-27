"""
Django REST Framework serializers for API v1.

This module contains serializers for converting between Python objects
and JSON representations for the API.
"""
from __future__ import annotations

from rest_framework import serializers

from ...application.dto.user_dto import UserDto
from ...application.commands.create_user_command import CreateUserCommand


class CreateUserRequestSerializer(serializers.Serializer):
    """
    Serializer for creating a new user request.

    This serializer validates incoming user creation data.
    """

    email = serializers.EmailField(
        help_text="User's email address",
        error_messages={
            "required": "Email is required",
            "invalid": "Please enter a valid email address",
        },
    )
    name = serializers.CharField(
        max_length=100,
        min_length=2,
        help_text="User's full name",
        error_messages={
            "required": "Name is required",
            "min_length": "Name must be at least 2 characters long",
            "max_length": "Name must be less than 100 characters",
        },
    )
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,
        help_text="User's password",
        error_messages={
            "required": "Password is required",
            "min_length": "Password must be at least 8 characters long",
            "max_length": "Password must be less than 128 characters",
        },
    )

    def validate_password(self, value: str) -> str:
        """
        Validate the password meets complexity requirements.

        Args:
            value: The password to validate

        Returns:
            The validated password

        Raises:
            serializers.ValidationError: If the password is invalid
        """
        errors = []

        # Check for at least one digit
        if not any(c.isdigit() for c in value):
            errors.append("Password must contain at least one digit")

        # Check for at least one uppercase letter
        if not any(c.isupper() for c in value):
            errors.append("Password must contain at least one uppercase letter")

        # Check for at least one lowercase letter
        if not any(c.islower() for c in value):
            errors.append("Password must contain at least one lowercase letter")

        # Check for at least one special character
        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        if not any(c in special_chars for c in value):
            errors.append("Password must contain at least one special character")

        if errors:
            raise serializers.ValidationError(errors)

        return value

    def create_command(self) -> CreateUserCommand:
        """
        Convert the validated data to a CreateUserCommand.

        Returns:
            A CreateUserCommand instance
        """
        return CreateUserCommand.from_dict(self.validated_data)


class UserResponseSerializer(serializers.ModelSerializer):
    """
    Serializer for user response data.

    This serializer converts UserDto objects to JSON responses.
    """

    id = serializers.UUIDField(help_text="User's unique identifier")
    email = serializers.EmailField(help_text="User's email address")
    name = serializers.CharField(help_text="User's full name")
    is_active = serializers.BooleanField(help_text="Whether the user account is active")
    is_verified = serializers.BooleanField(help_text="Whether the user's email is verified")
    created_at = serializers.DateTimeField(help_text="When the user was created")
    updated_at = serializers.DateTimeField(help_text="When the user was last updated")

    class Meta:
        """Meta options for the serializer."""
        model = None  # This serializer doesn't map to a Django model
        fields = [
            "id",
            "email",
            "name",
            "is_active",
            "is_verified",
            "created_at",
            "updated_at",
        ]

    @classmethod
    def from_dto(cls, user_dto: UserDto) -> serializers.Serializer:
        """
        Create a serializer instance from a UserDto.

        Args:
            user_dto: The UserDto to convert

        Returns:
            A UserResponseSerializer instance
        """
        return cls(data=user_dto.to_dict())


class UserListResponseSerializer(serializers.Serializer):
    """
    Serializer for paginated user list responses.

    This serializer wraps user data with pagination information.
    """

    count = serializers.IntegerField(help_text="Total number of users")
    next = serializers.URLField(
        allow_null=True,
        required=False,
        help_text="URL to next page of results",
    )
    previous = serializers.URLField(
        allow_null=True,
        required=False,
        help_text="URL to previous page of results",
    )
    results = UserResponseSerializer(many=True, help_text="List of users")

    @classmethod
    def from_paginated_response(
        cls,
        users: list[UserDto],
        count: int,
        next_url: str | None = None,
        previous_url: str | None = None,
    ) -> serializers.Serializer:
        """
        Create a serializer instance from paginated data.

        Args:
            users: List of UserDto objects
            count: Total number of users
            next_url: URL to next page
            previous_url: URL to previous page

        Returns:
            A UserListResponseSerializer instance
        """
        data = {
            "count": count,
            "results": [user.to_dict() for user in users],
        }
        if next_url:
            data["next"] = next_url
        if previous_url:
            data["previous"] = previous_url

        return cls(data=data)