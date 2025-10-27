# ProjectGuide Python

A comprehensive Python Django project following clean architecture principles, Domain-Driven Design (DDD), and modern best practices.

## ✨ Features

- **Clean Architecture**: Clear separation of concerns with domain, application, infrastructure, and presentation layers
- **Domain-Driven Design**: Rich domain model with entities, value objects, and domain services
- **Django REST Framework**: Full-featured REST API with comprehensive validation
- **Django ORM**: Type-safe database operations with PostgreSQL
- **Authentication & Authorization**: JWT-based authentication with secure password hashing
- **Background Tasks**: Celery for asynchronous processing
- **Event-Driven Architecture**: Domain events with message publishing
- **Comprehensive Testing**: Unit, integration, and end-to-end test support
- **API Documentation**: OpenAPI 3.0 schema with Swagger UI
- **Docker Support**: Containerized development and deployment
- **Code Quality**: Black, isort, flake8, mypy for consistent code style
- **Structured Logging**: Configurable logging with correlation IDs

## 📁 Project Structure

```
projectguide-python/
├── apps/                    # Django applications
│   ├── core/               # Core application with domain logic
│   │   ├── domain/         # Domain layer
│   │   │   ├── entities/     # Domain entities
│   │   │   ├── value_objects/ # Value objects
│   │   │   ├── services/     # Domain services
│   │   │   ├── events/      # Domain events
│   │   │   └── repositories/ # Repository interfaces
│   │   ├── application/      # Application layer
│   │   │   ├── use_cases/    # Use case implementations
│   │   │   ├── services/    # Application services
│   │   │   ├── dto/         # Data transfer objects
│   │   │   ├── commands/    # Command objects
│   │   │   └── handlers/    # Command/Query handlers
│   │   ├── infrastructure/   # Infrastructure layer
│   │   │   ├── persistence/  # Database implementations
│   │   │   ├── external/     # External API clients
│   │   │   ├── messaging/    # Event publishing
│   │   │   └── config/      # Configuration
│   │   └── presentation/   # Presentation layer
│   │       ├── api/         # REST API views
│   │       │   └── v1/       # API v1
│   │       ├── admin/       # Django admin
│   │       └── schemas/     # Pydantic schemas
│   └── shared/              # Shared utilities
├── config/                  # Django settings
│   ├── settings/             # Environment-specific settings
│   ├── urls.py              # Root URL configuration
│   ├── wsgi.py              # WSGI application
│   └── asgi.py              # ASGI application
├── tests/                   # Test suite
│   ├── unit/                # Unit tests
│   ├── integration/         # Integration tests
│   ├── e2e/                  # End-to-end tests
│   └── factories/            # Test data factories
├── scripts/                 # Management scripts
├── docs/                    # Documentation
├── requirements/             # Python dependencies
├── docker-compose.yml       # Docker development environment
├── Dockerfile              # Production container
├── .env.example             # Environment variables template
└── manage.py               # Django management script
```

## 🛠️ Technology Stack

- **Web Framework**: Django 4.2+
- **API Framework**: Django REST Framework 3.14+
- **Database**: PostgreSQL 14+
- **Cache**: Redis 7+
- **Background Tasks**: Celery 5.3+
- **Dependency Management**: Poetry (recommended) or pip-tools
- **Code Quality**: Black, isort, flake8, mypy
- **Testing**: pytest, pytest-django, factory-boy
- **Documentation**: drf-spectacular (OpenAPI 3.0)
- **Containerization**: Docker & Docker Compose

## 📋 Prerequisites

- Python 3.11+ (recommended)
- PostgreSQL 14+ (or Docker for local development)
- Redis 7+ (or Docker for local development)
- Poetry (recommended) or pip-tools
- Docker (optional, for containerized deployment)

## 🚀 Getting Started

### 1. Clone and Setup

```bash
git clone <repository-url>
cd projectguide-python
```

### 2. Environment Setup

Option A: Using Poetry (Recommended)

```bash
# Install dependencies
poetry install

# Create .env file from template
cp .env.example .env

# Edit .env with your configuration
```

Option B: Using Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/development.txt
```

### 3. Database Setup

Start PostgreSQL and Redis services:

```bash
# Using Docker Compose (Recommended)
docker-compose -f docker-compose.dev.yml up -d db redis

# Or install locally
# PostgreSQL
brew services start postgresql@14
# Redis
brew services start redis
```

### 4. Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 6. Run the Application

```bash
python manage.py runserver
```

The server will start on `http://127.0.0.1:8000` by default.

## 📚 API Documentation

When running in development mode, API documentation is available at:
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **OpenAPI Schema**: `http://localhost:8000/api/schema/`

### API Endpoints

#### Authentication
- `POST /api/v1/users/` - Create a new user
- `GET /api/v1/users/me/` - Get current user profile
- `GET /api/v1/users/list/` - List users with pagination

#### Example API Requests

Create a new user:
```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass123!"
  }'
```

Get user profile (requires authentication):
```bash
curl -X GET http://localhost:8000/api/v1/users/me/ \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## 🧪 Testing

### Run All Tests

```bash
# Using Poetry
poetry run pytest

# Using pip
pytest
```

### Run Specific Test Types

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# With coverage
pytest --cov=apps --cov-report=html
```

### Test Scripts

```bash
# Setup development environment
./scripts/setup_dev.sh

# Run tests with coverage
./scripts/run_tests.sh coverage
```

## 💻 Development

### Code Quality

```bash
# Format code
poetry run black .

# Sort imports
poetry run isort .

# Lint code
poetry run flake8 .

# Type checking
poetry run mypy .
```

### Django Management

```bash
# Create migrations
python manage.py makemigrations

# Run migrations
python manage.py migrate

# Django shell
python manage.py shell

# Collect static files
python manage.py collectstatic

# Check Django system
python manage.py check
```

### Celery Background Tasks

```bash
# Start Celery worker
celery -A config worker -l info

# Start Celery beat scheduler
celery -A config beat -l info

# Monitor with Flower
celery -A config flower
```

## 🚢 Deployment

### Development with Docker

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up

# View logs
docker-compose -f docker-compose.dev.yml logs -f web
```

### Production Deployment

```bash
# Build and start production services
docker-compose up -d

# Scale web service
docker-compose up -d --scale web=3
```

### Production Configuration

For production deployment:
1. Set `DEBUG=False` in environment
2. Use a secure `SECRET_KEY`
3. Configure proper database connection
4. Set up reverse proxy (nginx/caddy)
5. Configure SSL/TLS
6. Set up monitoring and logging

## ⚙️ Configuration

### Environment Variables

See `.env.example` for all available configuration options.

### Django Settings

The application uses environment-specific settings:
- `config/settings/development.py` - Development settings
- `config/settings/production.py` - Production settings
- `config/settings/testing.py` - Test settings

## 🏗️ Architecture

This project follows clean architecture principles:

### 1. Domain Layer
- **Pure business logic** with no external dependencies
- **Entities**: User and other domain objects
- **Value Objects**: Email, UserId, etc.
- **Domain Services**: Business logic that doesn't belong to entities
- **Domain Events**: Events for cross-component communication

### 2. Application Layer
- **Use Cases**: Business operations and workflows
- **DTOs**: Data transfer objects for API communication
- **Commands & Queries**: CQRS pattern implementation
- **Services**: Application coordination

### 3. Infrastructure Layer
- **Persistence**: Django models and repository implementations
- **External**: Third-party API clients
- **Messaging**: Event publishing and background tasks
- **Configuration**: Settings and environment management

### 4. Presentation Layer
- **API Views**: REST API endpoints
- **Serializers**: Request/response validation
- **Schemas**: Pydantic models for API documentation

### Key Patterns

- **Repository Pattern**: Abstract data access through interfaces
- **Dependency Injection**: Use cases depend on abstractions
- **Command Query Responsibility Segregation**: Separate read/write operations
- **Domain Events**: Event-driven communication
- **Error Handling**: Comprehensive error types with proper propagation

## 📊 Monitoring & Observability

### Health Checks

The application provides health checks at:
- `GET /api/health/` - Basic health status
- Database connectivity check
- Redis connectivity check

### Logging

Structured logging with:
- JSON format in production
- Correlation IDs for request tracing
- Configurable log levels
- Contextual information

### Background Tasks

Monitor Celery with:
- Flower UI at `http://localhost:5555/`
- Structured logging for task execution
- Error handling and retry mechanisms

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Follow the architectural patterns defined in the documentation
4. Add tests for new functionality
5. Ensure code quality checks pass
6. Update documentation
7. Submit a Pull Request

### Code Style

- Follow Python PEP 8 conventions
- Use type hints consistently
- Write comprehensive docstrings
- Run code quality checks before committing

### Development Workflow

1. Create feature branch
2. Implement following clean architecture
3. Write tests
4. Run quality checks
5. Submit PR for review

## 📄 License

This project is licensed under the MIT License.

## 🗺️ Roadmap

- [ ] Add more domain entities and use cases
- [ ] Implement WebSocket support
- [ ] Add file upload/download functionality
- [ ] Implement email notification system
- [ ] Add rate limiting middleware
- [ ] Implement comprehensive caching strategy
- [ ] Add API versioning
- [ ] Add performance monitoring
- [ ] Create comprehensive API documentation

Built with ❤️ using Python, Django, and clean architecture principles.