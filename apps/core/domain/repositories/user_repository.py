"""
User repository interface.

This module defines the abstract base class for user repositories,
following the repository pattern from domain-driven design.
"""
from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import List, Optional

from ..entities.user import User


class UserRepository(ABC):
    """
    Abstract base class for user repositories.

    This interface defines the contract for user data access operations,
    following the repository pattern. Concrete implementations will
    handle the actual data persistence (e.g., database, file system).
    """

    @abstractmethod
    async def save(self, user: User) -> None:
        """
        Save a user entity to the repository.

        Args:
            user: The user entity to save

        Raises:
            RepositoryError: If the save operation fails
        """
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    async def update(self, user: User) -> None:
        """
        Update an existing user entity.

        Args:
            user: The user entity with updated information

        Raises:
            RepositoryError: If the update operation fails
        """
        pass