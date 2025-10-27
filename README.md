# Rustyapp

A high-performance Rust web service built with clean architecture principles, Domain-Driven Design (DDD), and modern best practices.

## ✨ Features

- **Clean Architecture**: Clear separation of concerns with domain, application, infrastructure, and presentation layers
- **Domain-Driven Design**: Rich domain model with entities, value objects, aggregates, and domain services
- **Type-Safe Database Operations**: Compile-time checked queries using SQLx
- **Authentication & Authorization**: JWT-based authentication with secure password hashing (Argon2)
- **RESTful API**: HTTP endpoints with comprehensive validation and error handling
- **gRPC Support**: High-performance RPC communication (foundation ready)
- **Event-Driven Architecture**: Domain events and message bus for loose coupling
- **Comprehensive Logging**: Structured logging with tracing support
- **Configuration Management**: Type-safe configuration with environment variable support
- **Health Checks**: Kubernetes-ready health and readiness probes
- **CORS Support**: Configurable Cross-Origin Resource Sharing
- **Rate Limiting**: Request rate limiting capabilities
- **Testing**: Comprehensive unit and integration test support

## 📁 Project Structure

```
src/
├── domain/               # Core business logic (no external dependencies)
│   ├── entities/         # Domain entities (User, Session)
│   ├── value_objects/    # Value objects (Email, UserId, PasswordHash)
│   ├── aggregates/       # Aggregate roots (UserAggregate)
│   ├── services/         # Domain services
│   ├── events/           # Domain events
│   └── repositories/     # Repository interfaces (traits)
├── application/          # Application use cases and coordination
│   ├── use_cases/        # Use case implementations
│   ├── dto/              # Data transfer objects
│   ├── commands/         # Command objects
│   ├── queries/          # Query objects
│   └── handlers/         # Command/Query handlers
├── infrastructure/       # External concerns and implementations
│   ├── persistence/      # Database implementations (PostgreSQL)
│   ├── external/         # External API clients (Email, Notifications)
│   ├── messaging/        # Event bus and message broker
│   └── config/           # Configuration management
├── presentation/         # HTTP controllers and gRPC services
│   ├── http/             # HTTP API layer
│   │   ├── handlers/     # Request handlers
│   │   ├── middleware/   # HTTP middleware
│   │   └── routes/       # Route definitions
│   ├── grpc/             # gRPC service implementations
│   └── models/           # Request/response models
└── shared/               # Shared utilities and types
    ├── error.rs          # Application error types
    ├── validation.rs     # Validation utilities
    └── utils.rs          # General utilities
```

## 🛠️ Technology Stack

- **Web Framework**: Actix Web 4.9
- **Database**: PostgreSQL with SQLx 0.8
- **Authentication**: JWT with Argon2 password hashing
- **Serialization**: Serde 1.0
- **Async Runtime**: Tokio 1.41
- **Logging**: Tracing with structured output
- **Validation**: Validator crate with custom validation rules
- **Error Handling**: Thiserror and Anyhow
- **gRPC**: Tonic 0.12 (foundation ready)
- **Testing**: Mockall for mocking in tests

## 📋 Prerequisites

- Rust 1.70+ (edition 2021)
- PostgreSQL 12+
- Docker (optional, for containerized deployment)

## 🚀 Getting Started

### 1. Clone and Setup

```bash
git clone <repository-url>
cd rustyapp
```

### 2. Configuration

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your specific configuration, especially:
- Database connection URL
- JWT secret (make it secure!)
- Email configuration (if using email features)

### 3. Database Setup

Create a PostgreSQL database:

```sql
CREATE DATABASE rustyapp;
```

The application will automatically create the necessary tables on startup.

### 4. Install Dependencies

```bash
cargo build
```

### 5. Run the Application

```bash
cargo run
```

The server will start on `http://127.0.0.1:8080` by default.

## 📚 API Documentation

### Health Checks

- `GET /api/health` - Basic health check
- `GET /api/health/detailed` - Detailed health status
- `GET /api/ready` - Readiness probe
- `GET /api/live` - Liveness probe

### Authentication

- `POST /api/auth/login` - Authenticate user
- `POST /api/sessions` - Create session
- `GET /api/sessions/{id}/validate` - Validate session
- `DELETE /api/sessions/{id}` - Invalidate session

### User Management

- `POST /api/users` - Create user
- `GET /api/users/{id}` - Get user by ID
- `PUT /api/users/{id}/profile` - Update user profile
- `GET /api/users` - List users (with pagination)

### API Documentation (Swagger)

When running in development mode, Swagger UI is available at:
- `http://localhost:8080/swagger-ui/`
- OpenAPI spec at `http://localhost:8080/docs`

## 🧪 Testing

### Run All Tests

```bash
cargo test
```

### Run Tests with Output

```bash
cargo test -- --nocapture
```

### Run Specific Tests

```bash
cargo test domain::entities::user::tests
```

### Run Integration Tests

```bash
cargo test --test integration
```

## 💻 Development

### Code Formatting

```bash
cargo fmt
```

### Linting

```bash
cargo clippy
```

### Database Migrations

```bash
# Check migration status
sqlx migrate info

# Run migrations
sqlx migrate run

# Create new migration
sqlx migrate add <migration_name>
```

### Environment-Specific Configuration

- **Development**: Uses `config/development.toml` (if exists)
- **Production**: Uses `config/production.toml` (if exists)
- **Local**: Uses `config/local.toml` for local overrides

## 🚢 Deployment

### Docker

Build and run with Docker:

```bash
# Build image
docker build -t rustyapp .

# Run container
docker run -p 8080:8080 --env-file .env rustyapp
```

### Docker Compose

```bash
docker-compose up -d
```

### Production Deployment

1. Set `APP_ENV=production` in environment
2. Use a secure JWT secret
3. Configure proper database connection
4. Set up reverse proxy (nginx/caddy)
5. Configure monitoring and logging

## ⚙️ Configuration

### Environment Variables

See `.env.example` for all available configuration options.

### Configuration Files

Create configuration files in the `config/` directory:

- `development.toml` - Development-specific settings
- `production.toml` - Production-specific settings
- `local.toml` - Local overrides (not committed to version control)

### Database Configuration

The application uses PostgreSQL with connection pooling. Key settings:

```toml
[database]
url = "postgres://localhost/rustyapp"
max_connections = 10
min_connections = 1
connect_timeout_seconds = 30
```

## 🏗️ Architecture

This project follows clean architecture principles:

1. **Domain Layer**: Pure business logic, no external dependencies
2. **Application Layer**: Use cases and application coordination
3. **Infrastructure Layer**: External concerns (database, APIs, messaging)
4. **Presentation Layer**: HTTP/gRPC APIs and request/response handling

### Key Patterns

- **Repository Pattern**: Abstract data access through traits
- **CQRS**: Separate command and query operations
- **Domain Events**: Event-driven communication between components
- **Dependency Injection**: Use cases depend on abstractions, not concretions
- **Error Handling**: Comprehensive error types with proper propagation

## 📊 Monitoring & Observability

### Health Checks

The application provides comprehensive health checks:
- Database connectivity
- Memory usage
- System uptime

### Logging

Structured logging with correlation IDs:
- JSON format in production
- Pretty format in development
- Configurable log levels

### Metrics

Foundation for metrics collection is ready (placeholder implementation).

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Follow Rust idioms and conventions
- Use `cargo fmt` for formatting
- Use `cargo clippy` for linting
- Write tests for new functionality
- Update documentation

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 💬 Support

If you have any questions or issues, please:

1. Check the [documentation](docs/)
2. Search existing [issues](../../issues)
3. Create a new issue with detailed information

## 🗺️ Roadmap

- [ ] Complete gRPC service implementations
- [ ] Add rate limiting middleware
- [ ] Implement metrics collection
- [ ] Add distributed tracing
- [ ] Create database migration system
- [ ] Add email notification system
- [ ] Implement caching layer
- [ ] Add API versioning
- [ ] Create comprehensive integration tests
- [ ] Add performance benchmarks

Built with ❤️ using Rust and clean architecture principles.