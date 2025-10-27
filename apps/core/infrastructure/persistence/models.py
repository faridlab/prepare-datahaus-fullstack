"""
Django models for the core application.

This module contains Django ORM models that persist domain entities
to the database.
"""
import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Django model representing a user.

    This model extends Django's AbstractUser to implement our
    custom user functionality while maintaining Django's
    authentication features.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier for the user",
    )
    email = models.EmailField(
        unique=True,
        help_text="User's email address",
    )
    name = models.CharField(
        max_length=100,
        help_text="User's full name",
    )
    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the user's email has been verified",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When the user was created",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="When the user was last updated",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        """Meta options for the User model."""
        db_table = "core_users"
        verbose_name = "User"
        verbose_name_plural = "Users"
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self) -> str:
        """String representation of the User model."""
        return self.email

    @property
    def full_name(self) -> str:
        """Get the user's full name."""
        return self.name.strip() or self.email

    def get_short_name(self) -> str:
        """Get the user's short name."""
        return self.name.split()[0] if self.name else self.email.split("@")[0]