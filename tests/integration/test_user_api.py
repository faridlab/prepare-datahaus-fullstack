"""
Integration tests for the User API.

This module contains integration tests for the user API endpoints
to ensure they work correctly with the database and other dependencies.
"""
import json

import pytest
from django.urls import reverse
from rest_framework import status

from apps.core.application.commands.create_user_command import CreateUserCommand


@pytest.mark.integration
@pytest.mark.django_db
class TestUserAPI:
    """Integration tests for user API endpoints."""

    def test_create_user_success(self, client) -> None:
        """Test successful user creation via API."""
        url = reverse("api_v1:user-create")
        user_data = {
            "email": "newuser@example.com",
            "name": "New User",
            "password": "SecurePass123!",
        }

        response = client.post(
            url,
            data=json.dumps(user_data),
            content_type="application/json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["name"] == user_data["name"]
        assert data["is_active"] is True
        assert data["is_verified"] is False
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_user_invalid_data(self, client) -> None:
        """Test user creation with invalid data."""
        url = reverse("api_v1:user-create")
        invalid_data = {
            "email": "invalid-email",
            "name": "A",  # Too short
            "password": "123",  # Too short and doesn't meet complexity requirements
        }

        response = client.post(
            url,
            data=json.dumps(invalid_data),
            content_type="application/json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "error" in data
        assert "message" in data
        assert "errors" in data

    def test_create_user_duplicate_email(self, client, create_user_use_case) -> None:
        """Test user creation with duplicate email."""
        # Create first user
        command = CreateUserCommand.from_dict({
            "email": "duplicate@example.com",
            "name": "First User",
            "password": "SecurePass123!",
        })
        create_user_use_case.execute(command)

        # Try to create second user with same email
        url = reverse("api_v1:user-create")
        user_data = {
            "email": "duplicate@example.com",
            "name": "Second User",
            "password": "SecurePass123!",
        }

        response = client.post(
            url,
            data=json.dumps(user_data),
            content_type="application/json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        data = response.json()
        assert "error" in data
        assert "already exists" in data["message"]

    def test_user_profile_unauthenticated(self, client) -> None:
        """Test getting user profile without authentication."""
        url = reverse("api_v1:user-profile")

        response = client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_user_profile_authenticated(self, client, auth_headers) -> None:
        """Test getting user profile with authentication."""
        url = reverse("api_v1:user-profile")

        response = client.get(url, **auth_headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert "name" in data
        assert "is_active" in data
        assert "is_verified" in data

    def test_list_users_unauthenticated(self, client) -> None:
        """Test listing users without authentication."""
        url = reverse("api_v1:user-list")

        response = client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_users_authenticated(self, client, auth_headers, create_user_use_case) -> None:
        """Test listing users with authentication."""
        # Create some test users
        for i in range(5):
            command = CreateUserCommand.from_dict({
                "email": f"user{i}@example.com",
                "name": f"User {i}",
                "password": "SecurePass123!",
            })
            create_user_use_case.execute(command)

        url = reverse("api_v1:user-list")

        response = client.get(url, **auth_headers)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "count" in data
        assert "results" in data
        assert isinstance(data["results"], list)
        assert len(data["results"]) <= 20  # Default page size

    def test_list_users_with_pagination(self, client, auth_headers, create_user_use_case) -> None:
        """Test listing users with pagination parameters."""
        # Create test users
        for i in range(25):
            command = CreateUserCommand.from_dict({
                "email": f"user{i}@example.com",
                "name": f"User {i}",
                "password": "SecurePass123!",
            })
            create_user_use_case.execute(command)

        url = reverse("api_v1:user-list")

        # Test first page
        response = client.get(f"{url}?page=1&page_size=10", **auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 25
        assert len(data["results"]) == 10
        assert "next" in data
        assert "previous" not in data

        # Test second page
        response = client.get(f"{url}?page=2&page_size=10", **auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 25
        assert len(data["results"]) == 10
        assert "next" in data
        assert "previous" in data

        # Test last page
        response = client.get(f"{url}?page=3&page_size=10", **auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 25
        assert len(data["results"]) == 5
        assert "next" not in data
        assert "previous" in data

    def test_list_users_filter_active(self, client, auth_headers, create_user_use_case) -> None:
        """Test listing users filtered by active status."""
        # Create both active and inactive users
        for i in range(3):
            command = CreateUserCommand.from_dict({
                "email": f"active{i}@example.com",
                "name": f"Active User {i}",
                "password": "SecurePass123!",
            })
            user_dto = create_user_use_case.execute(command)
            # Deactivate every other user
            if i % 2 == 1:
                from apps.core.domain.repositories.user_repository import DjangoUserRepository
                user_repo = DjangoUserRepository()
                user_entity = await user_repo.find_by_id(user_dto.id)
                user_entity.deactivate()
                await user_repo.save(user_entity)

        url = reverse("api_v1:user-list")

        # Test active users only
        response = client.get(f"{url}?is_active=true", **auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 2

        # Test inactive users only
        response = client.get(f"{url}?is_active=false", **auth_headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["count"] == 1

    def test_api_docs_available(self, client) -> None:
        """Test that API documentation endpoints are available."""
        # Test schema endpoint
        schema_url = reverse("schema")
        response = client.get(schema_url)
        assert response.status_code == status.HTTP_200_OK
        assert "openapi" in response.json().lower()

        # Test Swagger UI
        docs_url = reverse("swagger-ui")
        response = client.get(docs_url)
        assert response.status_code == status.HTTP_200_OK

        # Test ReDoc
        redoc_url = reverse("redoc")
        response = client.get(redoc_url)
        assert response.status_code == status.HTTP_200_OK