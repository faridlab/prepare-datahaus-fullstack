"""
Create user use case.

This module contains the use case for creating a new user in the system.
"""
from __future__ import annotations

import uuid
from typing import Protocol

from ..commands.create_user_command import CreateUserCommand
from ..dto.user_dto import UserDto
from ..events.event_publisher import EventPublisher
from ..services.password_hasher import PasswordHasher
from ..services.user_service import UserService
from ..services.user_validation_service import UserValidationService
from ...domain.entities.user import User
from ...domain.repositories.user_repository import UserRepository
from ...domain.value_objects.email import Email


class CreateUserUseCase:
    """
    Use case for creating a new user.

    This use case encapsulates the business logic for user creation,
    including validation, domain entity creation, and persistence.
    """

    def __init__(
        self,
        user_repository: UserRepository,
        user_service: UserService,
        validation_service: UserValidationService,
        password_hasher: PasswordHasher,
        event_publisher: EventPublisher,
    ) -> None:
        """
        Initialize the CreateUserUseCase.

        Args:
            user_repository: Repository for user data access
            user_service: Service for user-related operations
            validation_service: Service for validating user data
            password_hasher: Service for hashing passwords
            event_publisher: Service for publishing domain events
        """
        self._user_repository = user_repository
        self._user_service = user_service
        self._validation_service = validation_service
        self._password_hasher = password_hasher
        self._event_publisher = event_publisher

    async def execute(self, command: CreateUserCommand) -> UserDto:
        """
        Execute the create user use case.

        Args:
            command: The command containing user creation data

        Returns:
            A DTO representing the created user

        Raises:
            ValidationError: If the user data is invalid
            UserAlreadyExistsError: If a user with the email already exists
        """
        # Validate input data
        await self._validation_service.validate_create_user_command(command)

        # Check if user already exists
        if await self._user_service.user_exists_by_email(command.email):
            from ..exceptions.user_already_exists_error import UserAlreadyExistsError
            raise UserAlreadyExistsError(command.email)

        # Create email value object
        email = Email.create(command.email)

        # Hash the password
        password_hash = await self._password_hasher.hash(command.password)

        # Create domain entity
        user = User.create(
            email=email,
            name=command.name,
            password_hash=password_hash,
        )

        # Save to repository
        await self._user_repository.save(user)

        # Publish domain events
        for event in user.domain_events:
            await self._event_publisher.publish(event)

        # Clear domain events from the entity
        user.clear_domain_events()

        # Return DTO
        return UserDto.from_entity(user)