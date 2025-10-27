"""
Django implementation of the user repository.

This module contains the Django ORM implementation of the UserRepository
interface, persisting user entities to the database.
"""
from __future__ import annotations

import uuid
from typing import List, Optional

from django.db import models

from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.email import Email
from ..exceptions.repository_error import RepositoryError


class DjangoUserRepository(UserRepository):
    """
    Django ORM implementation of the UserRepository interface.

    This repository uses Django's ORM to persist and retrieve User
    domain entities from the database.
    """

    def __init__(self) -> None:
        """Initialize the Django user repository."""
        from ..models import User as UserModel

        self.model = UserModel

    async def save(self, user: User) -> None:
        """
        Save a user entity to the database.

        Args:
            user: The user entity to save

        Raises:
            RepositoryError: If the save operation fails
        """
        try:
            user_model, created = await self.model.objects.aget_or_create(
                id=user.id,
                defaults={
                    "email": user.email.value,
                    "name": user.name,
                    "password": user.password_hash,
                    "is_active": user.is_active,
                    "is_verified": user.is_verified,
                },
            )

            if not created:
                # Update existing user
                user_model.email = user.email.value
                user_model.name = user.name
                user_model.password = user.password_hash
                user_model.is_active = user.is_active
                user_model.is_verified = user.is_verified
                await user_model.asave()

        except Exception as e:
            raise RepositoryError(f"Failed to save user: {e}") from e

    async def find_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """
        Find a user by their unique identifier.

        Args:
            user_id: The unique identifier of the user

        Returns:
            The user entity if found, None otherwise

        Raises:
            RepositoryError: If the find operation fails
        """
        try:
            user_model = await self.model.objects.aget(id=user_id)
            return self._model_to_entity(user_model)
        except self.model.DoesNotExist:
            return None
        except Exception as e:
            raise RepositoryError(f"Failed to find user by ID: {e}") from e

    async def find_by_email(self, email: str) -> Optional[User]:
        """
        Find a user by their email address.

        Args:
            email: The email address to search for

        Returns:
            The user entity if found, None otherwise

        Raises:
            RepositoryError: If the find operation fails
        """
        try:
            user_model = await self.model.objects.aget(email__iexact=email)
            return self._model_to_entity(user_model)
        except self.model.DoesNotExist:
            return None
        except Exception as e:
            raise RepositoryError(f"Failed to find user by email: {e}") from e

    async def find_all(
        self,
        limit: int = 100,
        offset: int = 0,
        is_active: Optional[bool] = None,
    ) -> List[User]:
        """
        Find all users with optional filtering and pagination.

        Args:
            limit: Maximum number of users to return
            offset: Number of users to skip
            is_active: Filter by active status if provided

        Returns:
            A list of user entities

        Raises:
            RepositoryError: If the find operation fails
        """
        try:
            queryset = self.model.objects.all()

            if is_active is not None:
                queryset = queryset.filter(is_active=is_active)

            user_models = await queryset.order_by("-created_at")[
                offset : offset + limit
            ].aiterator()

            return [self._model_to_entity(model) for model in user_models]

        except Exception as e:
            raise RepositoryError(f"Failed to find users: {e}") from e

    async def count(self, is_active: Optional[bool] = None) -> int:
        """
        Count the total number of users.

        Args:
            is_active: Filter by active status if provided

        Returns:
            The total number of users

        Raises:
            RepositoryError: If the count operation fails
        """
        try:
            queryset = self.model.objects.all()

            if is_active is not None:
                queryset = queryset.filter(is_active=is_active)

            return await queryset.acount()

        except Exception as e:
            raise RepositoryError(f"Failed to count users: {e}") from e

    async def exists_by_email(self, email: str) -> bool:
        """
        Check if a user exists with the given email address.

        Args:
            email: The email address to check

        Returns:
            True if a user exists with the email, False otherwise

        Raises:
            RepositoryError: If the exists operation fails
        """
        try:
            return await self.model.objects.afilter(
                email__iexact=email
            ).aexists()
        except Exception as e:
            raise RepositoryError(f"Failed to check if user exists by email: {e}") from e

    async def exists_by_id(self, user_id: uuid.UUID) -> bool:
        """
        Check if a user exists with the given ID.

        Args:
            user_id: The user ID to check

        Returns:
            True if a user exists with the ID, False otherwise

        Raises:
            RepositoryError: If the exists operation fails
        """
        try:
            return await self.model.objects.afilter(id=user_id).aexists()
        except Exception as e:
            raise RepositoryError(f"Failed to check if user exists by ID: {e}") from e

    async def delete(self, user_id: uuid.UUID) -> bool:
        """
        Delete a user by their ID.

        Args:
            user_id: The ID of the user to delete

        Returns:
            True if the user was deleted, False if the user was not found

        Raises:
            RepositoryError: If the delete operation fails
        """
        try:
            deleted_count, _ = await self.model.objects.filter(id=user_id).adelete()
            return deleted_count > 0
        except Exception as e:
            raise RepositoryError(f"Failed to delete user: {e}") from e

    async def update(self, user: User) -> None:
        """
        Update an existing user entity.

        Args:
            user: The user entity with updated information

        Raises:
            RepositoryError: If the update operation fails
        """
        try:
            user_model = await self.model.objects.aget(id=user.id)
            user_model.email = user.email.value
            user_model.name = user.name
            user_model.password = user.password_hash
            user_model.is_active = user.is_active
            user_model.is_verified = user.is_verified
            await user_model.asave()
        except self.model.DoesNotExist:
            raise RepositoryError(f"User with ID {user.id} not found")
        except Exception as e:
            raise RepositoryError(f"Failed to update user: {e}") from e

    def _model_to_entity(self, user_model) -> User:
        """
        Convert a Django model instance to a domain entity.

        Args:
            user_model: The Django model instance

        Returns:
            A User domain entity
        """
        email = Email.create(user_model.email)
        return User(
            id=user_model.id,
            email=email,
            name=user_model.name,
            password_hash=user_model.password,
            is_active=user_model.is_active,
            is_verified=user_model.is_verified,
            created_at=user_model.created_at,
            updated_at=user_model.updated_at,
        )