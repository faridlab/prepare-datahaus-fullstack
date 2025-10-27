# Project Guidelines for AI Agents (Cursor, Claude, etc.) for Python Project

This document contains specific instructions for Claude Code on how to develop this Python project following established architectural patterns and best practices.

## Core Architectural Principles

### 1. Clean Architecture Implementation
- **Always maintain clear layer separation**:
  - Domain Layer: Core business logic, entities, value objects, domain services
  - Application Layer: Use cases, application services, DTOs, interfaces
  - Infrastructure Layer: External concerns, databases, APIs, frameworks
  - Presentation Layer: Controllers, UI components, API endpoints
- **Follow the dependency rule**: Dependencies must point inward toward the domain
- **Ensure layer independence**: Layers should be independent of frameworks, databases, and external agencies
- **Use dependency injection** with Python's typing and abc modules

### 2. Domain-Driven Design (DDD) Patterns
- **Define bounded contexts** clearly for each domain
- **Implement entities** as objects with identity that change over time
- **Create value objects** as immutable objects defined by their attributes
- **Build aggregates** as consistency boundaries that encapsulate entities and value objects
- **Use domain services** for business logic that doesn't belong to entities or value objects
- **Define repositories** as abstract data access patterns
- **Implement domain events** to capture important business occurrences
- **Use ubiquitous language** consistently throughout code

### 3. SOLID Principles Compliance
- **S - Single Responsibility**: Each class/function should have one reason to change
- **O - Open/Closed**: Open for extension, closed for modification
- **L - Liskov Substitution**: Derived types must be substitutable for base types
- **I - Interface Segregation**: Clients shouldn't depend on interfaces they don't use
- **D - Dependency Inversion**: Depend on abstractions (ABCs), not concretions

### 4. Hexagonal Architecture (Ports & Adapters)
- **Define ports** as abstract base classes (ABCs) for external interactions
- **Implement adapters** for specific technologies that implement ports
- **Create primary adapters** for incoming requests (views, CLI)
- **Build secondary adapters** for outgoing requests (databases, external APIs)
- **Maintain application core** with business logic and port definitions

### 5. CQRS (Command Query Responsibility Segregation)
- **Commands**: Modify state, return None or minimal response
- **Queries**: Read data, return DTOs, no side effects
- **Command Handlers**: Process commands and update aggregates
- **Query Handlers**: Retrieve and project data for read operations
- **Consider event sourcing**: Store events instead of current state when applicable

## Technology Stack & Implementation Guidelines

### 6. Core Technology Stack
This project uses the following technology stack:

#### 6.1 Web Framework & Server
- **Django 4.2+** - Primary web framework for HTTP REST APIs
- **Django REST Framework 3.14+** - For building REST APIs with clean architecture
- **Django Ninja** - Modern, fast web framework for Django APIs
- **Use middleware** for cross-cutting concerns (logging, CORS, authentication)
- **Implement proper error handling** with Django's exception handling
- **Use serializers** for request validation and data binding

#### 6.2 Database & Persistence
- **Django ORM 4.2+** - Built-in ORM with powerful query capabilities
- **PostgreSQL 14+** - Primary database with full feature support
- **psycopg2-binary** - PostgreSQL adapter for Python
- **django-environ** - Environment-based configuration management
- **Alembic/Flask-Migrate** - Database migrations (if using Flask) or Django migrations
- **Transactions** - Proper transaction management with Django's transaction.atomic()
- **Connection pooling** - Using pgbouncer or Django's built-in connection pooling

#### 6.3 Async & Background Tasks
- **Celery 5.3+** - Distributed task queue for background processing
- **Redis 7+** - Message broker and caching
- **asyncio** - For async operations where needed
- **Channels** - For WebSocket support (if needed)
- **Handle concurrency safely** with proper locking mechanisms

#### 6.4 Serialization & Data Transfer
- **Pydantic 2.0+** - Data validation and serialization
- **Django REST Framework Serializers** - For API serialization
- **Marshmallow** - Alternative serialization library
- **Handle validation** at the model and serializer level

#### 6.5 Error Handling Strategy
- **Custom exception classes** using Python's Exception hierarchy
- **Structured logging** with proper error context
- **Create custom error types** for domain errors
- **Use proper exception chaining** with `raise ... from`
- **Implement proper error conversion** between layers

#### 6.6 Logging & Observability
- **Python logging module** with structured JSON formatting
- **structlog** - Structured logging for Python
- **Sentry** - Error tracking and performance monitoring
- **JSON logging** - For production environments
- **Environment-based filtering** - Use `LOG_LEVEL` environment variable
- **Include correlation IDs** for request tracing

#### 6.7 Data Types & Utilities
- **uuid module** - Universally unique identifiers
- **datetime module** - Date/time handling
- **decimal module** - Precise decimal arithmetic for financial calculations
- **pydantic validators** - Input validation
- **re module** - Regular expression support
- **secrets module** - Cryptographically secure random number generation

#### 6.8 Authentication & Security
- **Django's built-in authentication** - User authentication and authorization
- **djangorestframework-simplejwt** - JWT implementation for APIs
- **bcrypt/argon2-cffi** - Modern password hashing algorithms
- **django-cors-headers** - CORS configuration
- **django-ratelimit** - Rate limiting for API endpoints
- **Store passwords securely** - Django's built-in password hashing
- **Use security middleware** for various security protections

#### 6.9 API Documentation
- **drf-spectacular** - OpenAPI 3.0 schema generation
- **Django REST Framework browsable API** - Interactive API documentation
- **Swagger UI** - API documentation interface
- **ReDoc** - Alternative API documentation

### 7. Project Structure & Architecture

#### 7.1 Directory Structure
```
project/
├── manage.py            # Django management script
├── requirements/        # Python dependencies
│   ├── base.txt         # Base dependencies
│   ├── development.txt  # Development dependencies
│   └── production.txt   # Production dependencies
├── pyproject.toml       # Poetry configuration (optional)
├── docker-compose.yml   # Docker development environment
├── Dockerfile          # Production container
├── .env.example        # Environment variables template
├── config/             # Django settings and configuration
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py     # Base settings
│   │   ├── development.py
│   │   ├── production.py
│   │   └── testing.py
│   ├── urls.py         # Root URL configuration
│   ├── wsgi.py         # WSGI application
│   └── asgi.py         # ASGI application
├── apps/               # Django applications (modules)
│   ├── __init__.py
│   ├── core/           # Core application with domain logic
│   │   ├── __init__.py
│   │   ├── domain/     # Domain layer - core business logic
│   │   │   ├── __init__.py
│   │   │   ├── entities/       # Domain entities
│   │   │   │   ├── __init__.py
│   │   │   │   ├── user.py
│   │   │   │   └── ...
│   │   │   ├── value_objects/  # Value objects
│   │   │   │   ├── __init__.py
│   │   │   │   ├── email.py
│   │   │   │   └── ...
│   │   │   ├── aggregates/     # Aggregate roots
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   ├── services/       # Domain services
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   ├── events/         # Domain events
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   └── repositories/   # Repository interfaces
│   │   │       ├── __init__.py
│   │   │       ├── user_repository.py
│   │   │       └── ...
│   │   ├── application/        # Application layer
│   │   │   ├── __init__.py
│   │   │   ├── use_cases/      # Use case implementations
│   │   │   │   ├── __init__.py
│   │   │   │   ├── create_user.py
│   │   │   │   └── ...
│   │   │   ├── services/        # Application services
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   ├── dto/            # Data transfer objects
│   │   │   │   ├── __init__.py
│   │   │   │   ├── user_dto.py
│   │   │   │   └── ...
│   │   │   ├── commands/        # Command objects
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   ├── queries/         # Query objects
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   └── handlers/        # Command/Query handlers
│   │   │       ├── __init__.py
│   │   │       └── ...
│   │   ├── infrastructure/      # Infrastructure layer
│   │   │   ├── __init__.py
│   │   │   ├── persistence/     # Database implementations
│   │   │   │   ├── __init__.py
│   │   │   │   ├── models.py    # Django models
│   │   │   │   ├── repositories/
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   ├── user_repository.py
│   │   │   │   │   └── ...
│   │   │   │   └── migrations/  # Django migrations
│   │   │   │       └── ...
│   │   │   ├── external/        # External API clients
│   │   │   │   ├── __init__.py
│   │   │   │   └── ...
│   │   │   ├── messaging/       # Celery tasks, events
│   │   │   │   ├── __init__.py
│   │   │   │   ├── tasks.py
│   │   │   │   └── ...
│   │   │   └── config/          # Infrastructure config
│   │   │       ├── __init__.py
│   │   │       └── app_config.py
│   │   └── presentation/       # Presentation layer
│   │       ├── __init__.py
│   │       ├── api/            # REST API views
│   │       │   ├── __init__.py
│   │       │   ├── v1/
│   │       │   │   ├── __init__.py
│   │       │   │   ├── urls.py
│   │       │   │   ├── views.py
│   │       │   │   ├── serializers.py
│   │       │   │   └── permissions.py
│   │       │   └── ...
│   │       ├── admin/          # Django admin
│   │       │   ├── __init__.py
│   │       │   └── admin.py
│   │       ├── middleware/     # Custom middleware
│   │       │   ├── __init__.py
│   │       │   ├── auth.py
│   │       │   ├── logging.py
│   │       │   └── ...
│   │       └── schemas/        # Pydantic schemas
│   │           ├── __init__.py
│   │           ├── user_schema.py
│   │           └── ...
│   ├── apps/           # Other Django apps
│   │   ├── __init__.py
│   │   └── ...
│   └── shared/          # Shared utilities
│       ├── __init__.py
│       ├── exceptions.py   # Custom exceptions
│       ├── validators.py   # Validation utilities
│       ├── mixins.py      # Django mixins
│       ├── utils.py       # General utilities
│       └── constants.py   # Application constants
├── tests/               # Test suite
│   ├── __init__.py
│   ├── conftest.py      # pytest configuration
│   ├── unit/            # Unit tests
│   │   ├── __init__.py
│   │   └── ...
│   ├── integration/     # Integration tests
│   │   ├── __init__.py
│   │   └── ...
│   ├── e2e/             # End-to-end tests
│   │   ├── __init__.py
│   │   └── ...
│   └── factories/       # Test factories
│       ├── __init__.py
│       └── ...
├── scripts/             # Management and utility scripts
│   ├── setup_dev.sh
│   ├── run_tests.sh
│   └── deploy.sh
├── docs/               # Project documentation
│   ├── api/
│   ├── deployment/
│   └── development/
└── static/             # Static files (if needed)
    ├── css/
    ├── js/
    └── images/
```

#### 7.2 Module Organization Rules
- **Each module has an __init__.py file** for Python package structure
- **Keep modules focused** - single responsibility per module
- **Use proper imports** and relative imports within packages
- **Prefer explicit exports** at module level for clean public APIs
- **Follow the dependency rule** - inner modules can depend on outer modules, not vice versa
- **Use type hints** consistently across all modules

### 8. Coding Patterns & Best Practices

#### 8.1 Error Handling Patterns
```python
# Domain-specific errors using custom exceptions
from __future__ import annotations
from typing import Any, Dict, Optional
from dataclasses import dataclass

class DomainError(Exception):
    """Base domain error class"""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.details = details or {}

class UserNotFoundError(DomainError):
    """Raised when user is not found"""
    def __init__(self, user_id: uuid.UUID):
        super().__init__(f"User not found: {user_id}", {"user_id": str(user_id)})

class InvalidEmailError(DomainError):
    """Raised when email is invalid"""
    def __init__(self, email: str):
        super().__init__(f"Invalid email: {email}", {"email": email})

class PermissionDeniedError(DomainError):
    """Raised when permission is denied"""
    def __init__(self, resource: str, action: str):
        super().__init__(f"Permission denied: {action} on {resource}",
                        {"resource": resource, "action": action})

# Application-level errors
from typing import TypeVar, Generic
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import DatabaseError as DjangoDatabaseError

T = TypeVar('T')

class AppError(Exception):
    """Base application error"""
    pass

class ValidationError(AppError):
    """Validation error with field details"""
    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message)
        self.field = field

class DatabaseError(AppError):
    """Database operation error"""
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        super().__init__(message)
        self.original_error = original_error

# Result type pattern for better error handling
from dataclasses import dataclass
from typing import Union

@dataclass
class Success(Generic[T]):
    """Success result containing value"""
    value: T

@dataclass
class Failure:
    """Failure result containing error"""
    error: Exception

Result = Union[Success[T], Failure]
```

#### 8.2 Repository Pattern Implementation
```python
# Domain layer - abstract base class definition
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

class UserRepository(ABC):
    """Abstract repository for User entities"""

    @abstractmethod
    async def save(self, user: User) -> None:
        """Save a user entity"""
        pass

    @abstractmethod
    async def find_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Find user by ID"""
        pass

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        pass

    @abstractmethod
    async def find_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Find all users with pagination"""
        pass

    @abstractmethod
    async def delete(self, user_id: uuid.UUID) -> None:
        """Delete a user"""
        pass

# Infrastructure layer - Django ORM implementation
from django.db import models
from typing import Optional, List
import uuid

class DjangoUserRepository(UserRepository):
    """Django ORM implementation of UserRepository"""

    def __init__(self):
        self.model = UserModel  # Django model

    async def save(self, user: User) -> None:
        """Save user entity using Django ORM"""
        try:
            user_model, created = await self.model.objects.aget_or_create(
                id=user.id,
                defaults={
                    'email': user.email.value,
                    'name': user.name,
                    'password_hash': user.password_hash,
                    'created_at': user.created_at,
                }
            )
            if not created:
                user_model.email = user.email.value
                user_model.name = user.name
                user_model.password_hash = user.password_hash
                await user_model.asave()
        except Exception as e:
            raise DatabaseError(f"Failed to save user: {e}", e)

    async def find_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Find user by ID using Django ORM"""
        try:
            user_model = await self.model.objects.aget(id=user_id)
            return self._model_to_entity(user_model)
        except self.model.DoesNotExist:
            return None
        except Exception as e:
            raise DatabaseError(f"Failed to find user: {e}", e)

    async def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email using Django ORM"""
        try:
            user_model = await self.model.objects.aget(email=email)
            return self._model_to_entity(user_model)
        except self.model.DoesNotExist:
            return None
        except Exception as e:
            raise DatabaseError(f"Failed to find user: {e}", e)

    async def find_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        """Find all users with pagination"""
        try:
            user_models = await self.model.objects.all()[
                offset:offset + limit
            ].aiterator()
            return [self._model_to_entity(model) for model in user_models]
        except Exception as e:
            raise DatabaseError(f"Failed to find users: {e}", e)

    async def delete(self, user_id: uuid.UUID) -> None:
        """Delete user using Django ORM"""
        try:
            await self.model.objects.filter(id=user_id).adelete()
        except Exception as e:
            raise DatabaseError(f"Failed to delete user: {e}", e)

    def _model_to_entity(self, user_model) -> User:
        """Convert Django model to domain entity"""
        email = Email(user_model.email)  # Value object
        return User(
            id=user_model.id,
            email=email,
            name=user_model.name,
            password_hash=user_model.password_hash,
            created_at=user_model.created_at
        )
```

#### 8.3 Use Case Pattern
```python
# Application layer - use case
from __future__ import annotations
from typing import Protocol
import uuid

class PasswordHasher(Protocol):
    """Protocol for password hashing"""
    async def hash(self, password: str) -> str:
        """Hash a password"""
        ...

class CreateUserUseCase:
    """Use case for creating a new user"""

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        event_publisher: EventPublisher
    ):
        self.user_repository = user_repository
        self.password_hasher = password_hasher
        self.event_publisher = event_publisher

    async def execute(self, command: CreateUserCommand) -> UserDto:
        """Execute the create user use case"""
        # Validate input
        email = Email.create(command.email)
        if not email.is_valid():
            raise InvalidEmailError(command.email)

        # Check if user already exists
        existing_user = await self.user_repository.find_by_email(email.value)
        if existing_user:
            raise UserAlreadyExistsError(email.value)

        # Create domain entity
        password_hash = await self.password_hasher.hash(command.password)
        user = User.create(
            email=email,
            name=command.name,
            password_hash=password_hash
        )

        # Save to repository
        await self.user_repository.save(user)

        # Publish domain event
        event = UserCreatedEvent(user_id=user.id, email=email.value)
        await self.event_publisher.publish(event)

        # Return DTO
        return UserDto.from_entity(user)

# Command object
from dataclasses import dataclass
from pydantic import BaseModel, EmailStr

@dataclass
class CreateUserCommand(BaseModel):
    """Command for creating a user"""
    email: EmailStr
    name: str
    password: str

# DTO object
class UserDto(BaseModel):
    """Data transfer object for User"""
    id: uuid.UUID
    email: str
    name: str
    created_at: datetime

    @classmethod
    def from_entity(cls, user: User) -> UserDto:
        """Create DTO from domain entity"""
        return cls(
            id=user.id,
            email=user.email.value,
            name=user.name,
            created_at=user.created_at
        )
```

#### 8.4 HTTP Handler Pattern
```python
# Presentation layer - Django REST Framework view
from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

@extend_schema(
    summary="Create a new user",
    description="Create a new user account",
    request=CreateUserRequestSerializer,
    responses={
        201: UserResponseSerializer,
        400: {"description": "Bad request"},
        409: {"description": "User already exists"}
    },
    tags=["users"]
)
@api_view(['POST'])
@permission_classes([])
async def create_user(request):
    """Create a new user"""
    try:
        # Validate input data
        serializer = CreateUserRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Validation failed", "details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create command
        command = CreateUserCommand(**serializer.validated_data)

        # Execute use case (injected via dependency injection)
        create_user_use_case = get_create_user_use_case()
        user_dto = await create_user_use_case.execute(command)

        # Return response
        response_serializer = UserResponseSerializer(user_dto)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    except InvalidEmailError as e:
        return Response(
            {"error": str(e), "field": "email"},
            status=status.HTTP_400_BAD_REQUEST
        )
    except UserAlreadyExistsError as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_409_CONFLICT
        )
    except Exception as e:
        logger.exception("Unexpected error creating user")
        return Response(
            {"error": "Internal server error"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

# Alternative: Class-based view with Django REST Framework
class UserCreateView(generics.CreateAPIView):
    """Class-based view for user creation"""
    serializer_class = CreateUserRequestSerializer
    permission_classes = []  # No authentication required

    def __init__(self):
        super().__init__()
        self.create_user_use_case = get_create_user_use_case()

    async def post(self, request, *args, **kwargs):
        """Handle POST request to create user"""
        return await create_user(request)

# Serializers
from rest_framework import serializers

class CreateUserRequestSerializer(serializers.Serializer):
    """Request serializer for creating a user"""
    email = serializers.EmailField()
    name = serializers.CharField(max_length=100)
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_email(self, value):
        """Custom email validation"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email already exists")
        return value

class UserResponseSerializer(serializers.Serializer):
    """Response serializer for user data"""
    id = serializers.UUIDField()
    email = serializers.EmailField()
    name = serializers.CharField()
    created_at = serializers.DateTimeField()
```

#### 8.5 Configuration Management
```python
# Infrastructure layer - configuration
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class ServerConfig:
    """Server configuration"""
    host: str = "127.0.0.1"
    port: int = 8000
    debug: bool = False

@dataclass
class DatabaseConfig:
    """Database configuration"""
    url: str
    max_connections: int = 10
    connect_timeout: int = 30

@dataclass
class AuthConfig:
    """Authentication configuration"""
    jwt_secret: str
    jwt_expiration_hours: int = 24
    password_hash_rounds: int = 12

@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    format: str = "json"
    file_path: Optional[str] = None

@dataclass
class RedisConfig:
    """Redis configuration"""
    url: str = "redis://localhost:6379/0"
    max_connections: int = 10

@dataclass
class CeleryConfig:
    """Celery configuration"""
    broker_url: str
    result_backend: str
    task_serializer: str = "json"
    result_serializer: str = "json"

class AppConfig:
    """Main application configuration"""

    def __init__(self):
        self.server = ServerConfig(
            host=os.getenv("SERVER_HOST", "127.0.0.1"),
            port=int(os.getenv("SERVER_PORT", "8000")),
            debug=os.getenv("DEBUG", "false").lower() == "true"
        )
        self.database = DatabaseConfig(
            url=os.getenv("DATABASE_URL", "postgresql://localhost/projectguide"),
            max_connections=int(os.getenv("DATABASE_MAX_CONNECTIONS", "10")),
            connect_timeout=int(os.getenv("DATABASE_CONNECT_TIMEOUT", "30"))
        )
        self.auth = AuthConfig(
            jwt_secret=os.getenv("JWT_SECRET", "your-super-secret-jwt-key"),
            jwt_expiration_hours=int(os.getenv("JWT_EXPIRATION_HOURS", "24")),
            password_hash_rounds=int(os.getenv("PASSWORD_HASH_ROUNDS", "12"))
        )
        self.logging = LoggingConfig(
            level=os.getenv("LOG_LEVEL", "INFO"),
            format=os.getenv("LOG_FORMAT", "json"),
            file_path=os.getenv("LOG_FILE_PATH")
        )
        self.redis = RedisConfig(
            url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            max_connections=int(os.getenv("REDIS_MAX_CONNECTIONS", "10"))
        )
        self.celery = CeleryConfig(
            broker_url=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/1"),
            result_backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/2"),
            task_serializer=os.getenv("CELERY_TASK_SERIALIZER", "json"),
            result_serializer=os.getenv("CELERY_RESULT_SERIALIZER", "json")
        )

    @classmethod
    def from_env(cls) -> AppConfig:
        """Create configuration from environment variables"""
        return cls()

    def validate(self) -> None:
        """Validate configuration"""
        if not self.auth.jwt_secret or self.auth.jwt_secret == "your-super-secret-jwt-key":
            raise ValueError("JWT_SECRET must be set in production")

        if not self.database.url:
            raise ValueError("DATABASE_URL is required")

# Django settings integration
def get_django_settings(config: AppConfig) -> dict:
    """Convert AppConfig to Django settings format"""
    return {
        "DEBUG": config.server.debug,
        "ALLOWED_HOSTS": [config.server.host, "localhost"],
        "DATABASES": {
            "default": {
                "ENGINE": "django.db.backends.postgresql",
                "NAME": config.database.url.split("/")[-1],
                "USER": config.database.url.split("@")[0].split("//")[1].split(":")[0],
                "PASSWORD": config.database.url.split("@")[0].split(":")[2],
                "HOST": config.database.url.split("@")[1].split(":")[0],
                "PORT": config.database.url.split(":")[-1].split("/")[0],
                "OPTIONS": {
                    "MAX_CONNS": config.database.max_connections,
                    "CONNECT_TIMEOUT": config.database.connect_timeout,
                }
            }
        },
        "SECRET_KEY": config.auth.jwt_secret,
        "JWT_SETTINGS": {
            "JWT_SECRET_KEY": config.auth.jwt_secret,
            "JWT_EXPIRATION_DELTA": timedelta(hours=config.auth.jwt_expiration_hours),
        },
        "CACHES": {
            "default": {
                "BACKEND": "django_redis.cache.RedisCache",
                "LOCATION": config.redis.url,
                "OPTIONS": {
                    "CLIENT_CLASS": "django_redis.client.DefaultClient",
                    "MAX_CONNECTIONS": config.redis.max_connections,
                }
            }
        },
        "CELERY_BROKER_URL": config.celery.broker_url,
        "CELERY_RESULT_BACKEND": config.celery.result_backend,
        "LOGGING": {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "json": {
                    "()": "pythonjsonlogger.jsonlogger.JsonFormatter",
                },
                "verbose": {
                    "format": "{levelname} {asctime} {module} {message}",
                    "style": "{",
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "json" if config.logging.format == "json" else "verbose",
                },
                "file": {
                    "class": "logging.FileHandler",
                    "filename": config.logging.file_path,
                    "formatter": "json" if config.logging.format == "json" else "verbose",
                } if config.logging.file_path else None,
            },
            "root": {
                "handlers": ["console"] + (["file"] if config.logging.file_path else []),
                "level": config.logging.level,
            },
        }
    }

# Environment-specific configurations
class DevelopmentConfig(AppConfig):
    """Development environment configuration"""
    def __init__(self):
        super().__init__()
        self.server.debug = True
        self.logging.level = "DEBUG"
        self.logging.format = "verbose"

class ProductionConfig(AppConfig):
    """Production environment configuration"""
    def __init__(self):
        super().__init__()
        self.server.debug = False
        self.logging.level = "INFO"
        self.logging.format = "json"

def create_config() -> AppConfig:
    """Factory function to create appropriate configuration"""
    env = os.getenv("DJANGO_SETTINGS_MODULE", "").split(".")[-1] or "development"

    if env == "production":
        return ProductionConfig()
    else:
        return DevelopmentConfig()
```

### 9. Development Workflow & Tooling

#### 9.1 Package Management & Dependencies
- **Poetry** (recommended) or **pip-tools** for dependency management
- **pyproject.toml** for project configuration and dependencies
- **requirements.txt** files for different environments (base, dev, prod)
- **Virtual environments** with `python -m venv` or conda
- **Development dependencies** in `[tool.poetry.group.dev]` section

#### 9.2 Code Quality Tools
- **Black** for code formatting
- **isort** for import sorting
- **flake8** for linting
- **mypy** for static type checking
- **pre-commit** hooks for automated checks
- **pytest** for testing framework

#### 9.3 Testing Strategy
- **Unit tests** in `tests/unit/` directory or `tests/` subdirectories
- **Integration tests** in `tests/integration/` directory
- **End-to-end tests** in `tests/e2e/` directory
- **pytest-django** for Django testing utilities
- **factory-boy** for creating test data
- **pytest-mock** for mocking in tests
- **pytest-asyncio** for async testing
- **Coverage** with pytest-cov

#### 9.4 Development Commands
```bash
# Environment setup
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies (Poetry)
poetry install
poetry install --with dev  # Include dev dependencies

# Install dependencies (pip)
pip install -r requirements/development.txt

# Development server
python manage.py runserver
python manage.py runserver 0.0.0.0:8000  # Custom host/port

# Database operations
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# Testing
pytest                           # Run all tests
pytest tests/unit/               # Run unit tests
pytest tests/integration/        # Run integration tests
pytest -v                        # Verbose output
pytest --cov=apps                # Run with coverage
pytest --cov-report=html         # HTML coverage report

# Code quality
black .                          # Format code
isort .                          # Sort imports
flake8 .                         # Lint code
mypy .                           # Type checking
pre-commit run --all-files       # Run all pre-commit hooks

# Django management
python manage.py shell           # Django shell
python manage.py collectstatic   # Collect static files
python manage.py check           # Django system check
python manage.py dbshell         # Database shell

# Celery (if using)
celery -A config worker -l info  # Start Celery worker
celery -A config beat -l info    # Start Celery beat scheduler

# Documentation
mkdocs serve                     # Serve documentation (if using MkDocs)
sphinx-build -b html docs docs/_build  # Build Sphinx docs
```

#### 9.5 Environment Configuration
- **.env files** for local development environment variables
- **Environment variables** for production deployment
- **django-environ** for environment-based configuration
- **Multiple settings files** for different environments
- **Docker Compose** for development environment setup

### 10. Performance & Security Guidelines

#### 10.1 Database Performance
- **Use Django's connection pooling** with `CONN_MAX_AGE` setting
- **Use `select_related` and `prefetch_related`** for query optimization
- **Database indexes** appropriately with Django's `db_index` option
- **Bulk operations** using `bulk_create`, `bulk_update`, `bulk_delete`
- **Read replicas** with Django database routers for read-heavy workloads
- **Query optimization** with Django Debug Toolbar and `explain()` method
- **Database connection monitoring** and timeout settings

#### 10.2 Caching Strategy
- **Django's cache framework** with Redis backend for distributed caching
- **Template fragment caching** for expensive template rendering
- **View caching** with `@cache_page` decorator
- **Low-level caching** with `cache.set()` and `cache.get()`
- **Cache invalidation** strategies with `cache.delete()` and versioning
- **Session caching** using cached sessions
- **Query result caching** with Django-cacheops or custom decorators

#### 10.3 Security Best Practices
- **Django's built-in security features** (CSRF, XSS protection, SQL injection prevention)
- **JWT token expiration** and refresh token mechanism with `djangorestframework-simplejwt`
- **Rate limiting** with `django-ratelimit` or custom middleware
- **Input validation** at multiple layers (Django forms, DRF serializers, Pydantic models)
- **Password security** with Django's password hashing and validators
- **CORS configuration** with `django-cors-headers`
- **HTTPS enforcement** with Django's `SECURE_SSL_REDIRECT` and HSTS headers
- **Security middleware** for various security headers and protections
- **Environment variable protection** for sensitive configuration
- **Regular security updates** and dependency scanning

#### 10.4 Monitoring & Observability
- **Structured logging** with Python's `logging` module and `structlog`
- **Sentry integration** for error tracking and performance monitoring
- **Django health checks** with `django-health-check` or custom endpoints
- **Performance monitoring** with Django Debug Toolbar in development
- **Application metrics** with Prometheus client libraries
- **Database query monitoring** with Django connection wrapper
- **Request tracing** with correlation IDs and middleware
- **Celery task monitoring** with Flower or custom monitoring

## Python-Specific Implementation Rules

### 11. Code Style and Type Safety
- **Follow PEP 8** for code style and formatting consistently
- **Use type hints** consistently across all functions and methods
- **Use dataclasses** for data containers with type annotations
- **Prefer composition over inheritance** for better testability
- **Use abstract base classes (ABCs)** for defining interfaces
- **Implement proper exception handling** with try/except blocks and exception chaining

### 12. Object-Oriented Design Patterns
- **Define clear interface boundaries** using abstract base classes
- **Use dependency injection** for loose coupling between components
- **Implement design patterns** consistently across the codebase
- **Consider composition over inheritance** for better flexibility
- **Use mixins** for reusable behavior in Django models/views
- **Implement proper encapsulation** with private/protected attributes

### 13. Module and Package Organization
- **Follow the directory structure** defined in section 7.1
- **Each module has an __init__.py file** for package structure
- **Keep modules focused** - single responsibility per module
- **Use proper imports** and relative imports within packages
- **Prefer explicit exports** at module level for clean public APIs
- **Avoid circular imports** through careful dependency management

### 14. Async Programming Patterns
- **Use async/await patterns** for I/O operations
- **Implement proper error handling** with async try/except blocks
- **Use asyncio consistently** throughout the async codebase
- **Handle cancellation** appropriately in async functions
- **Use proper synchronization primitives** for concurrency
- **Consider Django's async views** for async operations
- **Use async database operations** with Django's async ORM when available

### 15. Testing Strategy
- **Use pytest framework** for all testing (unit, integration, e2e)
- **Mock external dependencies** using pytest-mock and unittest.mock
- **Use factory-boy** for creating test data and fixtures
- **Create integration tests** in tests/integration/ directory
- **Follow AAA pattern**: Arrange, Act, Assert
- **Name tests descriptively**: `test_<expected_behavior>_when_<condition>`
- **Use parametrized tests** for testing multiple scenarios
- **Test async functions** with pytest-asyncio
- **Achieve high test coverage** with pytest-cov

## Code Quality Standards

### 16. Clean Code Principles
- **Use meaningful, intention-revealing names** following Python conventions (snake_case)
- **Write small functions** that do one thing and do it well
- **Prefer self-documenting code**; use comments to explain "why" not "what"
- **Follow Black formatting** consistently with isort for imports
- **Implement explicit error handling** with meaningful messages
- **Eliminate code duplication** (DRY principle)
- **Use comprehensions** for simple transformations
- **Follow Pythonic idioms** and conventions

### 17. Error Handling
- **Use try/except blocks** for fallible operations
- **Define custom exception classes** inheriting from appropriate base exceptions
- **Implement proper exception chaining** with `raise ... from`
- **Provide clear, actionable error messages** with context
- **Handle errors at appropriate boundaries** (domain, application, presentation)
- **Use context managers** (`with` statements) for resource management
- **Log exceptions appropriately** for debugging and monitoring

### 18. Documentation Standards
- **Use docstrings** for all public modules, classes, and functions (Google/NumPy style)
- **Document all abstract base classes and their methods**
- **Include examples in documentation** with doctest format
- **Explain complex business logic** in code comments when necessary
- **Maintain README** with project overview and setup instructions
- **Use type hints** as documentation for function signatures
- **Document API endpoints** with OpenAPI/Swagger specifications

## Development Workflow

### 19. Code Generation Guidelines
- **Always follow the architectural patterns** defined above
- **Generate tests** for all new functionality
- **Use meaningful names** that reflect domain concepts
- **Implement proper error handling** and validation
- **Follow the established directory structure**
- **Add appropriate documentation** and docstrings
- **Consider performance implications** of generated code
- **Use type hints** for all generated functions and classes

### 20. Refactoring Guidelines
- **Maintain architectural boundaries** during refactoring
- **Preserve existing interfaces** unless explicitly changing them
- **Update tests** when refactoring functionality
- **Document breaking changes** in commit messages
- **Ensure backward compatibility** when possible
- **Run full test suite** after refactoring
- **Use type checkers** (mypy) to catch breaking changes

### 21. Security and Performance
- **Validate all inputs** at boundaries with Django forms and DRF serializers
- **Implement proper authentication** and authorization with Django's auth system
- **Use Django's built-in security features** (CSRF, XSS protection)
- **Consider lazy loading** for expensive operations with Django's prefetch_related
- **Implement appropriate caching** strategies with Django's cache framework
- **Use proper database indexing** with Django's db_index option
- **Sanitize user inputs** and prevent injection attacks
- **Use environment variables** for sensitive configuration

## AI Agent Specific Instructions

### 22. Development Rules for Claude Code
- **Always prioritize** architectural integrity over quick fixes
- **Ask clarifying questions** when requirements are ambiguous
- **Suggest improvements** when you see opportunities
- **Maintain consistency** with existing code patterns
- **Consider long-term maintainability** in all decisions
- **Follow the principle of least surprise** in API design
- **Use Python idioms** and follow community best practices (PEP 8, type hints)
- **Consider Django's conventions** and built-in features first

### 23. Code Review Checklist
Before completing any task, verify:
- [ ] Follows clean architecture principles
- [ ] Implements proper DDD patterns
- [ ] Adheres to SOLID principles
- [ ] Has appropriate tests with good coverage
- [ ] Uses meaningful names and clear structure
- [ ] Handles errors appropriately with try/except blocks
- [ ] Includes necessary documentation with docstrings
- [ ] Follows Python naming conventions and idioms (PEP 8)
- [ ] Maintains architectural boundaries
- [ ] Implements proper logging where needed
- [ ] Uses abstract base classes for abstractions
- [ ] Follows async/await patterns for I/O operations
- [ ] Includes type hints for all functions and methods
- [ ] Passes Black, isort, flake8, and mypy checks

### 24. Project-Specific Requirements
- **Use Poetry** (recommended) or pip-tools for dependency management
- **Follow semantic versioning** for releases
- **Implement proper logging** with Python's logging module and structlog
- **Use Pydantic** for data validation and serialization
- **Use Django ORM** for database operations
- **Use Django REST Framework** for API development
- **Implement proper configuration** management with django-environ
- **Use pytest** for all testing needs
- **Format code with Black** and sort imports with isort
- **Run type checking with mypy** for type safety

## Continuous Integration

### 25. CI/CD Requirements
- **Run pytest** in CI pipeline with coverage reporting
- **Use Black, isort, flake8** for code quality checks
- **Run mypy** for type checking
- **Security scanning** for dependencies with safety or bandit
- **Performance benchmarks** where applicable
- **Documentation generation** and deployment
- **Docker image building** and testing
- **Environment-specific testing** (development, staging, production)

### 26. Commit Message Standards
- **Use conventional commit format**: type(scope): description
- **Types**: feat, fix, docs, style, refactor, test, chore
- **Scope**: domain, application, infrastructure, presentation
- **Description**: concise and imperative
- **Body**: explain what and why, not how
- **Footer**: breaking changes, issues, etc.

## Final Instructions

### 27. Daily Development Practices
- **Always run tests** before committing
- **Use Python type checkers** frequently during development
- **Apply Black and isort** for code formatting
- **Run flake8 and mypy** for code quality
- **Review changes** for architectural compliance
- **Update documentation** when changing APIs
- **Use pre-commit hooks** to automate quality checks

### 28. Long-term Maintainability
- **Prefer explicit over implicit** code
- **Keep dependencies** minimal and updated (use `pip-audit` or `safety`)
- **Implement feature flags** for experimental features
- **Monitor performance** and optimize bottlenecks
- **Plan for scalability** in architectural decisions
- **Maintain backward compatibility** when possible
- **Regular security updates** and dependency management
- **Comprehensive test coverage** with automated testing

Remember: These guidelines are principles to help create maintainable, scalable, and robust Python software systems. When in doubt, prioritize clarity, type safety, and architectural integrity over cleverness or convenience.