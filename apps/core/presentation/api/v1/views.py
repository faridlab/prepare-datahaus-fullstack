"""
Django REST Framework views for API v1.

This module contains API views that handle HTTP requests and coordinate
with use cases to perform business operations.
"""
from __future__ import annotations

from typing import Any

from django.core.paginator import Paginator
from django.urls import reverse
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiParameter,
    OpenApiResponse,
    extend_schema,
    inline_serializer,
)
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from ...application.commands.create_user_command import CreateUserCommand
from ...application.dto.user_dto import UserDto
from ...application.services.password_hasher import PasswordHasher
from ...application.use_cases.create_user import CreateUserUseCase
from ...infrastructure.persistence.repositories.user_repository import (
    DjangoUserRepository,
)
from ...infrastructure.persistence.repositories.user_repository import (
    BcryptPasswordHasher,
)
from ...infrastructure.persistence.repositories.user_repository import (
    UserAlreadyExistsError,
    ValidationError,
)
from .serializers import (
    CreateUserRequestSerializer,
    UserListResponseSerializer,
    UserResponseSerializer,
)


class UserCreateView(generics.CreateAPIView):
    """
    API view for creating a new user.

    This view handles POST requests to create new users in the system.
    """

    permission_classes = [AllowAny]
    serializer_class = CreateUserRequestSerializer

    def __init__(self, **kwargs: Any) -> None:
        """Initialize the view with required dependencies."""
        super().__init__(**kwargs)
        self._use_case = self._get_create_user_use_case()

    def _get_create_user_use_case(self) -> CreateUserUseCase:
        """
        Get the CreateUserUseCase instance with dependencies.

        Returns:
            A configured CreateUserUseCase instance
        """
        user_repository = DjangoUserRepository()
        password_hasher = BcryptPasswordHasher()

        # For now, use simple implementations for other dependencies
        # In a real application, these would be properly injected
        from ...application.services.user_service import UserService
        from ...application.services.user_validation_service import (
            UserValidationService,
        )
        from ...application.events.event_publisher import LoggingEventPublisher

        user_service = UserService(user_repository)
        validation_service = UserValidationService()
        event_publisher = LoggingEventPublisher()

        return CreateUserUseCase(
            user_repository=user_repository,
            user_service=user_service,
            validation_service=validation_service,
            password_hasher=password_hasher,
            event_publisher=event_publisher,
        )

    @extend_schema(
        summary="Create a new user",
        description="Create a new user account with email, name, and password",
        request=CreateUserRequestSerializer,
        responses={
            201: UserResponseSerializer,
            400: OpenApiResponse(
                description="Bad request - validation errors",
                response=inline_serializer(
                    name="ValidationError",
                    fields={
                        "error": serializers.CharField(),
                        "message": serializers.CharField(),
                        "errors": serializers.ListField(child=serializers.CharField()),
                    },
                ),
            ),
            409: OpenApiResponse(
                description="Conflict - user already exists",
                response=inline_serializer(
                    name="ConflictError",
                    fields={
                        "error": serializers.CharField(),
                        "message": serializers.CharField(),
                    },
                ),
            ),
        },
        tags=["users"],
        examples=[
            OpenApiExample(
                name="Create User Example",
                value={
                    "email": "user@example.com",
                    "name": "John Doe",
                    "password": "SecurePass123!",
                },
            ),
        ],
    )
    async def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        Handle POST request to create a new user.

        Args:
            request: The HTTP request object

        Returns:
            HTTP response with created user data or error details
        """
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            from apps.shared.exceptions import ValidationError as AppValidationError

            raise AppValidationError(
                detail="Validation failed",
                errors=list(serializer.errors.values()),
            )

        try:
            # Create command from validated data
            command = serializer.create_command()

            # Execute use case
            user_dto = await self._use_case.execute(command)

            # Return response
            response_serializer = UserResponseSerializer(data=user_dto.to_dict())
            response_serializer.is_valid(raise_exception=True)

            return Response(
                response_serializer.data,
                status=status.HTTP_201_CREATED,
            )

        except ValidationError as e:
            from apps.shared.exceptions import ValidationError as AppValidationError

            raise AppValidationError(
                detail=e.message,
                errors=e.errors,
            )

        except UserAlreadyExistsError as e:
            from apps.shared.exceptions import ConflictError

            raise ConflictError(detail=str(e))

        except Exception as e:
            from apps.shared.exceptions import AppException

            raise AppException(
                detail="An unexpected error occurred while creating user",
                error_code="USER_CREATION_FAILED",
                extra_data={"original_error": str(e)},
            )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
@extend_schema(
    summary="Get current user profile",
    description="Retrieve the profile information of the currently authenticated user",
    responses={
        200: UserResponseSerializer,
        401: OpenApiResponse(description="Unauthorized"),
    },
    tags=["users"],
)
async def user_profile(request: Request) -> Response:
    """
    Get the current user's profile.

    Args:
        request: The HTTP request object

    Returns:
        HTTP response with user profile data
    """
    user_repository = DjangoUserRepository()
    user_dto = await user_repository.find_by_id(request.user.id)

    if not user_dto:
        from apps.shared.exceptions import NotFoundError

        raise NotFoundError(detail="User not found")

    response_serializer = UserResponseSerializer(data=user_dto.to_dict())
    response_serializer.is_valid(raise_exception=True)

    return Response(response_serializer.data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
@extend_schema(
    summary="List users",
    description="Retrieve a paginated list of users",
    parameters=[
        OpenApiParameter(
            name="page",
            description="Page number for pagination",
            required=False,
            type=int,
            default=1,
        ),
        OpenApiParameter(
            name="page_size",
            description="Number of items per page",
            required=False,
            type=int,
            default=20,
        ),
        OpenApiParameter(
            name="is_active",
            description="Filter by active status",
            required=False,
            type=bool,
        ),
    ],
    responses={
        200: UserListResponseSerializer,
        401: OpenApiResponse(description="Unauthorized"),
    },
    tags=["users"],
)
async def list_users(request: Request) -> Response:
    """
    List users with pagination and filtering.

    Args:
        request: The HTTP request object

    Returns:
        HTTP response with paginated user list
    """
    user_repository = DjangoUserRepository()

    # Get pagination parameters
    page = int(request.GET.get("page", 1))
    page_size = min(int(request.GET.get("page_size", 20)), 100)  # Max 100 per page
    is_active = request.GET.get("is_active")

    # Convert is_active to boolean if provided
    if is_active is not None:
        is_active = is_active.lower() in ("true", "1", "yes")

    # Calculate offset
    offset = (page - 1) * page_size

    # Get users
    users = await user_repository.find_all(
        limit=page_size,
        offset=offset,
        is_active=is_active,
    )

    # Get total count
    total_count = await user_repository.count(is_active=is_active)

    # Generate pagination URLs
    request_url = request.build_absolute_uri()
    next_url = None
    previous_url = None

    if offset + page_size < total_count:
        next_url = f"{request_url}?page={page + 1}&page_size={page_size}"
        if is_active is not None:
            next_url += f"&is_active={is_active}"

    if page > 1:
        previous_url = f"{request_url}?page={page - 1}&page_size={page_size}"
        if is_active is not None:
            previous_url += f"&is_active={is_active}"

    # Create response
    response_serializer = UserListResponseSerializer.from_paginated_response(
        users=users,
        count=total_count,
        next_url=next_url,
        previous_url=previous_url,
    )

    return Response(response_serializer.data)