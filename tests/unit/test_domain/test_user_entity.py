"""
Unit tests for the User domain entity.

This module contains unit tests for the User entity to ensure
it correctly implements domain logic and business rules.
"""
import uuid
from datetime import datetime
from unittest.mock import patch

import pytest

from apps.core.domain.entities.user import User
from apps.core.domain.value_objects.email import Email


class TestUserEntity:
    """Test cases for the User domain entity."""

    def test_user_creation(self) -> None:
        """Test that a user can be created with valid data."""
        user_id = uuid.uuid4()
        email = Email.create("test@example.com")
        name = "Test User"
        password_hash = "hashed_password"

        user = User(
            id=user_id,
            email=email,
            name=name,
            password_hash=password_hash,
        )

        assert user.id == user_id
        assert user.email == email
        assert user.name == name
        assert user.password_hash == password_hash
        assert user.is_active is True
        assert user.is_verified is False
        assert isinstance(user.created_at, datetime)
        assert isinstance(user.updated_at, datetime)

    def test_user_factory_method(self) -> None:
        """Test that the User.create factory method works correctly."""
        email = Email.create("test@example.com")
        name = "Test User"
        password_hash = "hashed_password"

        user = User.create(
            email=email,
            name=name,
            password_hash=password_hash,
        )

        assert isinstance(user.id, uuid.UUID)
        assert user.email == email
        assert user.name == name
        assert user.password_hash == password_hash
        assert user.is_active is True
        assert user.is_verified is False
        assert len(user.domain_events) == 1
        assert user.domain_events[0].user_id == user.id
        assert user.domain_events[0].email == email.value
        assert user.domain_events[0].name == name

    def test_user_change_name(self) -> None:
        """Test changing a user's name."""
        user = self._create_test_user()
        original_updated_at = user.updated_at

        user.change_name("New Name")

        assert user.name == "New Name"
        assert user.updated_at > original_updated_at

    def test_user_change_name_invalid(self) -> None:
        """Test that changing a user's name with invalid data raises an error."""
        user = self._create_test_user()

        with pytest.raises(ValueError, match="Name cannot be empty"):
            user.change_name("")

        with pytest.raises(ValueError, match="Name must be at least 2 characters"):
            user.change_name("A")

    def test_user_change_email(self) -> None:
        """Test changing a user's email."""
        user = self._create_test_user()
        new_email = Email.create("new@example.com")
        original_updated_at = user.updated_at

        user.change_email(new_email)

        assert user.email == new_email
        assert user.is_verified is False  # Email verification should be reset
        assert user.updated_at > original_updated_at

    def test_user_change_password(self) -> None:
        """Test changing a user's password."""
        user = self._create_test_user()
        new_password_hash = "new_hashed_password"
        original_updated_at = user.updated_at

        user.change_password(new_password_hash)

        assert user.password_hash == new_password_hash
        assert user.updated_at > original_updated_at

    def test_user_activate_deactivate(self) -> None:
        """Test activating and deactivating a user."""
        user = self._create_test_user()

        # Deactivate user
        user.deactivate()
        assert user.is_active is False

        # Activate user
        user.activate()
        assert user.is_active is True

    def test_user_verify_email(self) -> None:
        """Test verifying a user's email."""
        user = self._create_test_user()

        user.verify_email()
        assert user.is_verified is True

    def test_user_domain_events(self) -> None:
        """Test domain event handling."""
        user = User.create(
            email=Email.create("test@example.com"),
            name="Test User",
            password_hash="hashed_password",
        )

        # Check that event was added
        assert len(user.domain_events) == 1
        event = user.domain_events[0]
        assert event.user_id == user.id
        assert event.email == "test@example.com"
        assert event.name == "Test User"

        # Clear events
        user.clear_domain_events()
        assert len(user.domain_events) == 0

    def test_user_equality(self) -> None:
        """Test user equality based on ID."""
        user_id = uuid.uuid4()
        user1 = self._create_test_user(user_id=user_id)
        user2 = self._create_test_user(user_id=user_id)
        user3 = self._create_test_user()

        assert user1 == user2
        assert user1 != user3
        assert hash(user1) == hash(user2)
        assert hash(user1) != hash(user3)

    def test_user_string_representation(self) -> None:
        """Test user string representation."""
        user = self._create_test_user()
        expected = f"User(id={user.id}, email={user.email}, name={user.name})"
        assert str(user) == expected
        assert repr(user) == expected

    def _create_test_user(self, user_id: uuid.UUID | None = None) -> User:
        """Helper method to create a test user."""
        if user_id is None:
            user_id = uuid.uuid4()

        return User(
            id=user_id,
            email=Email.create("test@example.com"),
            name="Test User",
            password_hash="hashed_password",
        )


class TestEmailValueObject:
    """Test cases for the Email value object."""

    def test_valid_email_creation(self) -> None:
        """Test creating an Email with valid data."""
        email = Email.create("test@example.com")

        assert email.value == "test@example.com"
        assert str(email) == "test@example.com"

    def test_email_normalization(self) -> None:
        """Test that email addresses are normalized."""
        email = Email.create("  TEST@EXAMPLE.COM  ")

        assert email.value == "test@example.com"

    def test_invalid_email_creation(self) -> None:
        """Test that creating an Email with invalid data raises an error."""
        with pytest.raises(ValueError, match="Email cannot be empty"):
            Email.create("")

        with pytest.raises(ValueError, match="Invalid email address"):
            Email.create("invalid-email")

        with pytest.raises(ValueError, match="Invalid email address"):
            Email.create("test@")

        with pytest.raises(ValueError, match="Invalid email address"):
            Email.create("@example.com")

    def test_email_equality(self) -> None:
        """Test email equality."""
        email1 = Email.create("test@example.com")
        email2 = Email.create("test@example.com")
        email3 = Email.create("other@example.com")

        assert email1 == email2
        assert email1 != email3
        assert hash(email1) == hash(email2)
        assert hash(email1) != hash(email3)

    def test_email_domain_and_local_part(self) -> None:
        """Test extracting domain and local part from email."""
        email = Email.create("test@example.com")

        assert email.get_domain() == "example.com"
        assert email.get_local_part() == "test"

    def test_email_comparisons(self) -> None:
        """Test email comparison operations."""
        email1 = Email.create("a@example.com")
        email2 = Email.create("b@example.com")
        email3 = Email.create("c@example.com")

        assert email1 < email2
        assert email2 > email1
        assert email1 <= email2
        assert email2 >= email1
        assert email1 < email3
        assert email3 > email1

    def test_email_string_representation(self) -> None:
        """Test email string representation."""
        email = Email.create("test@example.com")

        assert str(email) == "test@example.com"
        assert repr(email) == "Email(value='test@example.com')"