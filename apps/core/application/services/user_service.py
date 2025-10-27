"""
User application service.

This module contains application services that coordinate use cases
and provide a higher-level interface for user operations.
"""
from __future__ import annotations

import uuid
from typing import List, Optional

from ...domain.repositories.user_repository import UserRepository


class UserService:
    """
    Application service for user operations.

    This service provides a high-level interface for user operations,
    coordinating between use cases and providing business workflows.
    """

    def __init__(self, user_repository: UserRepository) -> None:
        """
        Initialize the UserService.

        Args:
            user_repository: Repository for user data access
        """
        self._user_repository = user_repository

    async def user_exists_by_email(self, email: str) -> bool:
        """
        Check if a user exists with the given email.

        Args:
            email: The email address to check

        Returns:
            True if the user exists, False otherwise
        """
        return await self._user_repository.exists_by_email(email)

    async def user_exists_by_id(self, user_id: uuid.UUID) -> bool:
        """
        Check if a user exists with the given ID.

        Args:
            user_id: The user ID to check

        Returns:
            True if the user exists, False otherwise
        """
        return await self._user_repository.exists_by_id(user_id)

    async def get_user_count(self, is_active: Optional[bool] = None) -> int:
        """
        Get the total count of users.

        Args:
            is_active: Filter by active status if provided

        Returns:
            The total number of users
        """
        return await self._user_repository.count(is_active)

    async def is_email_available(self, email: str) -> bool:
        """
        Check if an email address is available.

        Args:
            email: The email address to check

        Returns:
            True if the email is available, False otherwise
        """
        return not await self._user_repository.exists_by_email(email)