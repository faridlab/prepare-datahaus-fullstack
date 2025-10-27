# Project Guidelines for AI Agents (Cursor, Claude, etc.) for Rust Project

This document contains specific instructions for Claude Code on how to develop this Rust project following established architectural patterns and best practices.

## Core Architectural Principles

### 1. Clean Architecture Implementation
- **Always maintain clear layer separation**:
  - Domain Layer: Core business logic, entities, value objects, domain services
  - Application Layer: Use cases, application services, DTOs, interfaces
  - Infrastructure Layer: External concerns, databases, APIs, frameworks
  - Presentation Layer: Controllers, UI components, API endpoints
- **Follow the dependency rule**: Dependencies must point inward toward the domain
- **Ensure layer independence**: Layers should be independent of frameworks, databases, and external agencies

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
- **S - Single Responsibility**: Each struct/function should have one reason to change
- **O - Open/Closed**: Open for extension, closed for modification
- **L - Liskov Substitution**: Derived types must be substitutable for base types
- **I - Interface Segregation**: Clients shouldn't depend on traits they don't use
- **D - Dependency Inversion**: Depend on abstractions (traits), not concretions

### 4. Hexagonal Architecture (Ports & Adapters)
- **Define ports** as traits for external interactions
- **Implement adapters** for specific technologies that implement ports
- **Create primary adapters** for incoming requests (controllers, CLI)
- **Build secondary adapters** for outgoing requests (databases, external APIs)
- **Maintain application core** with business logic and port definitions

### 5. CQRS (Command Query Responsibility Segregation)
- **Commands**: Modify state, return Result<(), E> or minimal response
- **Queries**: Read data, return DTOs, no side effects
- **Command Handlers**: Process commands and update aggregates
- **Query Handlers**: Retrieve and project data for read operations
- **Consider event sourcing**: Store events instead of current state when applicable

## Technology Stack & Implementation Guidelines

### 6. Core Technology Stack
This project uses the following technology stack:

#### 6.1 Web Framework & Server
- **Actix Web 4.9** - Primary web framework for HTTP REST APIs
- **Actix RT 2.10** - Async runtime for actix
- **Use middleware** for cross-cutting concerns (logging, CORS, authentication)
- **Implement proper error handling** with actix's error types
- **Use extractors** for request validation and data binding

#### 6.2 gRPC Support
- **Tonic 0.12** - gRPC framework for high-performance RPC communication
- **Tonic Reflection 0.12** - Enable gRPC server reflection for development
- **Prost 0.13** - Protocol buffer implementation for Rust
- **Prost Types 0.13** - Well-known protobuf types
- **Generate protobuf code** using `tonic-build` in build.rs

#### 6.3 Database & Persistence
- **SQLx 0.8** - Async SQL toolkit with compile-time checked queries
- **PostgreSQL** - Primary database with full feature support
- **Bigdecimal 0.4** - Precise decimal arithmetic for financial calculations
- **Connection pooling** - Use SQLx's built-in connection pooling
- **Migrations** - Use SQLx migrate or separate migration tool
- **Transactions** - Proper transaction management for data consistency

#### 6.4 Async Runtime & Concurrency
- **Tokio 1.41** - Primary async runtime with full features
- **Use async/await** consistently throughout the codebase
- **Handle concurrency safely** with tokio's synchronization primitives
- **Implement proper shutdown** handling for graceful service termination

#### 6.5 Serialization & Data Transfer
- **Serde 1.0** - Serialization/deserialization framework
- **Serde JSON 1.0** - JSON format support
- **Use derive macros** for automatic serialization on DTOs
- **Handle validation** at the serialization layer where appropriate

#### 6.6 Error Handling Strategy
- **Thiserror 1.0** - For domain-specific error types
- **Anyhow 1.0** - For application-level error handling
- **Create custom error types** using thiserror for domain errors
- **Use anyhow** for error propagation in application layer
- **Implement proper error conversion** between layers

#### 6.7 Logging & Observability
- **Tracing 0.1** - Structured logging framework
- **Tracing Subscriber 0.3** - Logging subscriber with multiple outputs
- **JSON logging** - For production environments
- **Environment-based filtering** - Use `RUST_LOG` environment variable
- **Include correlation IDs** for request tracing

#### 6.8 Data Types & Utilities
- **UUID 1.11** - Universally unique identifiers with v4 and serde support
- **Chrono 0.4** - Date/time handling with serde support
- **Validator 0.18** - Input validation with derive macros
- **Regex 1.10** - Regular expression support
- **Rand 0.8** - Random number generation

#### 6.9 Authentication & Security
- **JSON Web Token 9.3** - JWT implementation for authentication
- **Argon2 0.5** - Modern password hashing algorithm
- **Use secure defaults** for password hashing (appropriate memory cost, time cost, parallelism)
- **Implement JWT middleware** for route protection
- **Store passwords securely** - never store plain text passwords

### 7. Project Structure & Architecture

#### 7.1 Directory Structure
```
src/
├── lib.rs                 # Library entry point with module declarations
├── main.rs               # Binary entry point
├── domain/               # Domain layer - core business logic
│   ├── mod.rs
│   ├── entities/         # Domain entities
│   │   ├── mod.rs
│   │   ├── user.rs
│   │   └── ...
│   ├── value_objects/    # Value objects
│   │   ├── mod.rs
│   │   ├── email.rs
│   │   └── ...
│   ├── aggregates/       # Aggregate roots
│   │   ├── mod.rs
│   │   └── ...
│   ├── services/         # Domain services
│   │   ├── mod.rs
│   │   └── ...
│   ├── events/          # Domain events
│   │   ├── mod.rs
│   │   └── ...
│   └── repositories/     # Repository traits
│       ├── mod.rs
│       ├── user_repository.rs
│       └── ...
├── application/          # Application layer
│   ├── mod.rs
│   ├── use_cases/       # Use case implementations
│   │   ├── mod.rs
│   │   ├── create_user.rs
│   │   └── ...
│   ├── services/        # Application services
│   │   ├── mod.rs
│   │   └── ...
│   ├── dto/             # Data transfer objects
│   │   ├── mod.rs
│   │   ├── user_dto.rs
│   │   └── ...
│   ├── commands/        # Command objects
│   │   ├── mod.rs
│   │   └── ...
│   ├── queries/         # Query objects
│   │   ├── mod.rs
│   │   └── ...
│   └── handlers/        # Command/Query handlers
│       ├── mod.rs
│       └── ...
├── infrastructure/       # Infrastructure layer
│   ├── mod.rs
│   ├── persistence/     # Database implementations
│   │   ├── mod.rs
│   │   ├── postgres/
│   │   │   ├── mod.rs
│   │   │   ├── user_repository.rs
│   │   │   └── connection_pool.rs
│   │   └── migrations/  # Database migrations
│   │       └── ...
│   ├── external/        # External API clients
│   │   ├── mod.rs
│   │   └── ...
│   ├── messaging/       # Message queues, events
│   │   ├── mod.rs
│   │   └── ...
│   └── config/          # Configuration
│       ├── mod.rs
│       └── app_config.rs
├── presentation/        # Presentation layer
│   ├── mod.rs
│   ├── http/            # HTTP controllers
│   │   ├── mod.rs
│   │   ├── handlers/
│   │   │   ├── mod.rs
│   │   │   ├── user_handler.rs
│   │   │   └── ...
│   │   ├── middleware/
│   │   │   ├── mod.rs
│   │   │   ├── auth.rs
│   │   │   ├── logging.rs
│   │   │   └── ...
│   │   └── routes.rs
│   ├── grpc/            # gRPC services
│   │   ├── mod.rs
│   │   ├── user_service.rs
│   │   └── ...
│   └── models/          # Request/response models
│       ├── mod.rs
│       └── ...
├── shared/              # Shared utilities
│   ├── mod.rs
│   ├── error.rs         # Shared error types
│   ├── validation.rs    # Validation utilities
│   └── utils.rs         # General utilities
├── proto/               # Generated protobuf files
│   ├── mod.rs
│   └── ...
└── tests/               # Integration tests
    ├── mod.rs
    └── integration/
        ├── mod.rs
        └── ...
```

#### 7.2 Module Organization Rules
- **Each module has a mod.rs file** for public API exports
- **Keep modules focused** - single responsibility per module
- **Use pub(crate)** for items shared within the crate
- **Prefer re-exports** at module level for clean public APIs
- **Follow the dependency rule** - inner modules can depend on outer modules, not vice versa

### 8. Coding Patterns & Best Practices

#### 8.1 Error Handling Patterns
```rust
// Domain-specific errors using thiserror
#[derive(thiserror::Error, Debug)]
pub enum DomainError {
    #[error("User not found: {id}")]
    UserNotFound { id: uuid::Uuid },

    #[error("Invalid email: {email}")]
    InvalidEmail { email: String },

    #[error("Permission denied")]
    PermissionDenied,
}

// Application-level errors using anyhow
pub type AppResult<T> = anyhow::Result<T, AppError>;

#[derive(thiserror::Error, Debug)]
pub enum AppError {
    #[error("Domain error: {0}")]
    Domain(#[from] DomainError),

    #[error("Database error: {0}")]
    Database(#[from] sqlx::Error),

    #[error("Validation error: {0}")]
    Validation(String),
}
```

#### 8.2 Repository Pattern Implementation
```rust
// Domain layer - trait definition
#[async_trait]
pub trait UserRepository: Send + Sync {
    async fn save(&self, user: &User) -> AppResult<()>;
    async fn find_by_id(&self, id: uuid::Uuid) -> AppResult<Option<User>>;
    async fn find_by_email(&self, email: &str) -> AppResult<Option<User>>;
    async fn delete(&self, id: uuid::Uuid) -> AppResult<()>;
}

// Infrastructure layer - PostgreSQL implementation
pub struct PostgresUserRepository {
    pool: sqlx::PgPool,
}

#[async_trait]
impl UserRepository for PostgresUserRepository {
    async fn save(&self, user: &User) -> AppResult<()> {
        sqlx::query!(
            "INSERT INTO users (id, email, name, created_at) VALUES ($1, $2, $3, $4)",
            user.id(),
            user.email(),
            user.name(),
            user.created_at()
        )
        .execute(&self.pool)
        .await?;
        Ok(())
    }

    // ... other implementations
}
```

#### 8.3 Use Case Pattern
```rust
// Application layer - use case
pub struct CreateUserUseCase<R: UserRepository> {
    user_repository: R,
    password_hasher: Arc<dyn PasswordHasher>,
}

impl<R: UserRepository> CreateUserUseCase<R> {
    pub fn new(user_repository: R, password_hasher: Arc<dyn PasswordHasher>) -> Self {
        Self { user_repository, password_hasher }
    }

    pub async fn execute(&self, command: CreateUserCommand) -> AppResult<UserDto> {
        // Validate input
        let email = Email::new(command.email)?;

        // Check if user already exists
        if self.user_repository.find_by_email(&email.value()).await?.is_some() {
            return Err(DomainError::UserAlreadyExists(email.value()).into());
        }

        // Create domain entity
        let password_hash = self.password_hasher.hash(&command.password)?;
        let user = User::create(email, command.name, password_hash)?;

        // Save to repository
        self.user_repository.save(&user).await?;

        // Return DTO
        Ok(UserDto::from(user))
    }
}
```

#### 8.4 HTTP Handler Pattern
```rust
// Presentation layer - HTTP handler
#[utoipa::path(
    post,
    path = "/api/users",
    tag = "users",
    request_body = CreateUserRequest,
    responses(
        (status = 201, description = "User created successfully", body = UserResponse),
        (status = 400, description = "Bad request"),
        (status = 409, description = "User already exists")
    )
)]
pub async fn create_user(
    state: web::Data<AppState>,
    req: web::Json<CreateUserRequest>,
) -> Result<HttpResponse, AppError> {
    let command = CreateUserCommand::from(req.into_inner());
    let user_dto = state.create_user_use_case.execute(command).await?;

    Ok(HttpResponse::Created().json(user_dto))
}
```

#### 8.5 Configuration Management
```rust
// Infrastructure layer - configuration
use config::{Config, ConfigError, Environment, File};

#[derive(Debug, Clone, serde::Deserialize)]
pub struct AppConfig {
    pub server: ServerConfig,
    pub database: DatabaseConfig,
    pub auth: AuthConfig,
    pub logging: LoggingConfig,
}

#[derive(Debug, Clone, serde::Deserialize)]
pub struct ServerConfig {
    pub host: String,
    pub port: u16,
}

#[derive(Debug, Clone, serde::Deserialize)]
pub struct DatabaseConfig {
    pub url: String,
    pub max_connections: u32,
}

impl AppConfig {
    pub fn from_env() -> Result<Self, ConfigError> {
        Config::builder()
            .add_source(File::with_name("config/default"))
            .add_source(File::with_name("config/local").required(false))
            .add_source(Environment::with_prefix("APP"))
            .build()?
            .try_deserialize()
    }
}
```

### 9. Development Workflow & Tooling

#### 9.1 Build System & Dependencies
- **Use Cargo** for dependency management and building
- **Feature flags** for optional dependencies (e.g., `postgres`, `mysql`)
- **Development dependencies** in `[dev-dependencies]` section
- **Build dependencies** like `tonic-build` for code generation

#### 9.2 Code Generation
- **tonic-build** for generating gRPC code from .proto files
- **build.rs** script for custom build logic
- **prost-build** for protobuf compilation if needed

#### 9.3 Testing Strategy
- **Unit tests** in `#[cfg(test)]` modules within each file
- **Integration tests** in `tests/` directory
- **Mockall** for creating mocks in tests
- **Test database** separate from production database

#### 9.4 Development Commands
```bash
# Development
cargo run                    # Run the application
cargo test                   # Run all tests
cargo test -- --nocapture    # Run tests with output
cargo clippy                 # Lint checking
cargo fmt                    # Code formatting
cargo watch -x run          # Auto-reload during development

# Database
sqlx migrate info            # Check migration status
sqlx migrate run             # Run migrations
sqlx migrate revert          # Revert last migration

# gRPC development
cargo build                  # Generates protobuf code
grpcurl -plaintext localhost:50051 list  # List gRPC services
```

#### 9.5 Environment Configuration
- **.env files** for local development
- **Environment variables** for production
- **Config struct** for type-safe configuration
- **Default values** for optional configuration

### 10. Performance & Security Guidelines

#### 10.1 Database Performance
- **Use connection pooling** with appropriate pool size
- **Prepare statements** for repeated queries
- **Use indexes** appropriately for query optimization
- **Batch operations** for bulk data operations
- **Read replicas** for read-heavy workloads

#### 10.2 Caching Strategy
- **In-memory caching** for frequently accessed data
- **Database query result caching** where appropriate
- **Cache invalidation** strategy for data consistency
- **Consider Redis** for distributed caching

#### 10.3 Security Best Practices
- **JWT token expiration** and refresh mechanism
- **Rate limiting** on API endpoints
- **Input validation** at multiple layers
- **SQL injection prevention** through parameterized queries
- **CORS configuration** for web APIs
- **HTTPS enforcement** in production

#### 10.4 Monitoring & Observability
- **Structured logging** with correlation IDs
- **Metrics collection** for performance monitoring
- **Health check endpoints** for service monitoring
- **Distributed tracing** for complex operations

## Rust-Specific Implementation Rules

### 11. Ownership and Memory Safety
- **Follow Rust ownership rules** strictly - no unsafe code unless absolutely necessary
- **Use Result<T, E> and Option<T> appropriately** for error handling
- **Prefer borrowed references** over owned values when possible
- **Implement proper lifetime management** for references

### 12. Trait Design and Implementation
- **Define clear trait boundaries** for abstractions
- **Use traits for dependency injection** and inversion of control
- **Implement traits consistently** across the codebase
- **Consider default implementations** for common behavior

### 13. Module Organization
- **Follow the directory structure** defined in section 7.1
- **Each module has a mod.rs file** for public API exports
- **Keep modules focused** - single responsibility per module
- **Use pub(crate)** for items shared within the crate
- **Prefer re-exports** at module level for clean public APIs

### 14. Async Programming Patterns
- **Use async/await patterns** for I/O operations
- **Implement proper error handling** with async Result types
- **Use tokio runtime** consistently
- **Handle cancellation** appropriately in async code
- **Use tokio synchronization primitives** for concurrency

### 15. Testing Strategy
- **Use #[cfg(test)] modules** for unit tests
- **Mock external dependencies** using mockall traits
- **Implement property-based testing** with proptest
- **Create integration tests** in tests/ directory
- **Follow AAA pattern**: Arrange, Act, Assert
- **Name tests descriptively**: `should_<expected_behavior>_when_<condition>`

## Code Quality Standards

### 16. Clean Code Principles
- **Use meaningful, intention-revealing names** following Rust conventions
- **Write small functions** that do one thing and do it well
- **Prefer self-documenting code**; use comments to explain "why" not "what"
- **Follow rustfmt formatting** consistently
- **Implement explicit error handling** with meaningful messages
- **Eliminate code duplication** (DRY principle)

### 17. Error Handling
- **Use Result<T, E> for fallible operations**
- **Define custom error types** using thiserror or anyhow
- **Implement proper error propagation** with ? operator
- **Provide clear, actionable error messages**
- **Handle errors at appropriate boundaries**

### 18. Documentation Standards
- **Use /// for public API documentation**
- **Document all traits and their methods**
- **Include examples in documentation**
- **Explain complex business logic** in code comments
- **Maintain README** with project overview and setup instructions

## Development Workflow

### 19. Code Generation Guidelines
- **Always follow the architectural patterns** defined above
- **Generate tests** for all new functionality
- **Use meaningful names** that reflect domain concepts
- **Implement proper error handling** and validation
- **Follow the established directory structure**
- **Add appropriate documentation** and comments
- **Consider performance implications** of generated code

### 20. Refactoring Guidelines
- **Maintain architectural boundaries** during refactoring
- **Preserve existing trait interfaces** unless explicitly changing them
- **Update tests** when refactoring functionality
- **Document breaking changes** in commit messages
- **Ensure backward compatibility** when possible

### 21. Security and Performance
- **Validate all inputs** at boundaries
- **Implement proper authentication** and authorization
- **Use proper memory management** patterns
- **Consider lazy loading** for expensive operations
- **Implement appropriate caching** strategies
- **Use proper indexing** for database operations

## AI Agent Specific Instructions

### 22. Development Rules for Claude Code
- **Always prioritize** architectural integrity over quick fixes
- **Ask clarifying questions** when requirements are ambiguous
- **Suggest improvements** when you see opportunities
- **Maintain consistency** with existing code patterns
- **Consider long-term maintainability** in all decisions
- **Follow the principle of least surprise** in API design
- **Use Rust idioms** and follow community best practices

### 23. Code Review Checklist
Before completing any task, verify:
- [ ] Follows clean architecture principles
- [ ] Implements proper DDD patterns
- [ ] Adheres to SOLID principles
- [ ] Has appropriate tests with good coverage
- [ ] Uses meaningful names and clear structure
- [ ] Handles errors appropriately with Result types
- [ ] Includes necessary documentation with ///
- [ ] Follows Rust naming conventions and idioms
- [ ] Maintains architectural boundaries
- [ ] Implements proper logging where needed
- [ ] Uses traits for abstractions
- [ ] Follows async/await patterns for I/O

### 24. Project-Specific Requirements
- **Use Cargo** for dependency management
- **Follow semantic versioning** for releases
- **Implement proper logging** with tracing crate
- **Use serde** for serialization/deserialization
- **Consider SQLx** for database operations
- **Use clap** for CLI interfaces
- **Implement proper configuration** management

## Continuous Integration

### 25. CI/CD Requirements
- **Run cargo test** in CI pipeline
- **Use cargo clippy** for linting
- **Run cargo fmt** for formatting checks
- **Security scanning** for dependencies
- **Performance benchmarks** where applicable
- **Documentation generation** and deployment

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
- **Use cargo check** frequently during development
- **Apply clippy suggestions** for code quality
- **Format code** with cargo fmt
- **Review changes** for architectural compliance
- **Update documentation** when changing APIs

### 28. Long-term Maintainability
- **Prefer explicit over implicit** code
- **Keep dependencies** minimal and updated
- **Implement feature flags** for experimental features
- **Monitor performance** and optimize bottlenecks
- **Plan for scalability** in architectural decisions
- **Maintain backward compatibility** when possible

Remember: These guidelines are principles to help create maintainable, scalable, and robust Rust software systems. When in doubt, prioritize clarity, safety, and architectural integrity over cleverness or convenience.