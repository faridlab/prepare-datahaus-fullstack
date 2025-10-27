"""
Pytest configuration and fixtures.

This module contains pytest configuration and shared fixtures
for the test suite.
"""
import os
from typing import Generator

import pytest
from django.core.management import call_command
from django.test.client import Client

from apps.core.application.services.password_hasher import InsecurePasswordHasher
from apps.core.application.services.user_validation_service import UserValidationService
from apps.core.application.use_cases.create_user import CreateUserUseCase
from apps.core.domain.repositories.user_repository import UserRepository
from apps.core.infrastructure.persistence.repositories.user_repository import (
    DjangoUserRepository,
)


@pytest.fixture(scope="session")
def django_db_setup(
    django_db_setup,
    django_db_blocker,
) -> None:
    """
    Set up the test database.

    This fixture runs database migrations for the test database.
    """
    with django_db_blocker.unblock():
        call_command("migrate", verbosity=0, interactive=False)


@pytest.fixture
def client() -> Generator[Client, None, None]:
    """
    Django test client fixture.

    Returns:
        A Django test client instance
    """
    yield Client()


@pytest.fixture
def user_repository() -> UserRepository:
    """
    User repository fixture for testing.

    Returns:
        A DjangoUserRepository instance
    """
    return DjangoUserRepository()


@pytest.fixture
def password_hasher() -> InsecurePasswordHasher:
    """
    Password hasher fixture for testing.

    Returns:
        An InsecurePasswordHasher instance
    """
    return InsecurePasswordHasher()


@pytest.fixture
def user_validation_service() -> UserValidationService:
    """
    User validation service fixture for testing.

    Returns:
        A UserValidationService instance
    """
    return UserValidationService()


@pytest.fixture
def create_user_use_case(
    user_repository: UserRepository,
    password_hasher: InsecurePasswordHasher,
    user_validation_service: UserValidationService,
) -> CreateUserUseCase:
    """
    Create user use case fixture for testing.

    Returns:
        A CreateUserUseCase instance with mocked dependencies
    """
    from apps.core.application.services.user_service import UserService
    from apps.core.application.events.event_publisher import LoggingEventPublisher

    user_service = UserService(user_repository)
    event_publisher = LoggingEventPublisher()

    return CreateUserUseCase(
        user_repository=user_repository,
        user_service=user_service,
        validation_service=user_validation_service,
        password_hasher=password_hasher,
        event_publisher=event_publisher,
    )


@pytest.fixture
def sample_user_data() -> dict:
    """
    Sample user data fixture for testing.

    Returns:
        A dictionary containing sample user data
    """
    return {
        "email": "test@example.com",
        "name": "Test User",
        "password": "TestPass123!",
    }


@pytest.fixture
def auth_headers(client: Client, user_repository: UserRepository) -> dict:
    """
    Authentication headers fixture for testing.

    Returns:
        A dictionary containing authentication headers
    """
    # Create a test user
    from apps.core.application.commands.create_user_command import CreateUserCommand
    from apps.core.domain.value_objects.email import Email

    # Create user using repository directly
    import uuid
    from datetime import datetime

    from apps.core.domain.entities.user import User

    email = Email.create("auth@example.com")
    user = User.create(
        email=email,
        name="Auth User",
        password_hash="test_hash",
    )

    await user_repository.save(user)

    # Get JWT token
    from django.urls import reverse
    import json

    login_url = reverse("token_obtain_pair")
    response = client.post(
        login_url,
        data=json.dumps({
            "email": "auth@example.com",
            "password": "test_hash",
        }),
        content_type="application/json",
    )

    if response.status_code == 200:
        token = response.json()["access"]
        return {"HTTP_AUTHORIZATION": f"Bearer {token}"}

    return {}


# Markers for different test types
pytest.mark.unit = pytest.mark.unit
pytest.mark.integration = pytest.mark.integration
pytest.mark.e2e = pytest.mark.e2e
pytest.mark.slow = pytest.mark.slow