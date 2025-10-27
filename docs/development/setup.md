# Development Environment Setup

This guide helps you set up your development environment for working on this Rust project.

## 📋 Prerequisites

### Required Software

1. **Rust** (latest stable version)
   ```bash
   curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
   ```

2. **PostgreSQL** (version 14+)
   - **macOS**: `brew install postgresql@14`
   - **Ubuntu**: `sudo apt-get install postgresql-14`
   - **Windows**: Download from [postgresql.org](https://www.postgresql.org/download/)

3. **Git**
   ```bash
   # macOS
   brew install git

   # Ubuntu
   sudo apt-get install git

   # Windows: Download from git-scm.com
   ```

### Recommended Tools

1. **Visual Studio Code** with extensions:
   - rust-analyzer
   - CodeLLDB (debugger)
   - Better TOML
   - GitLens

2. **Database Client**:
   - DBeaver (cross-platform)
   - pgAdmin (web-based)
   - TablePlus (macOS)

3. **API Testing**:
   - Postman
   - Insomnia
   - `curl` (command line)

## 🚀 Quick Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd projectguide-rust
```

### 2. Install Rust Dependencies

```bash
cargo build
```

### 3. Set Up Database

```bash
# Start PostgreSQL service
brew services start postgresql@14  # macOS
sudo systemctl start postgresql    # Linux

# Create database
createdb projectguide_rust

# Set up environment variables
cp .env.example .env
# Edit .env with your database credentials
```

### 4. Run Database Migrations

```bash
# Install sqlx-cli if not already installed
cargo install sqlx-cli

# Run migrations
sqlx migrate run

# Or if using the build script
cargo run --bin migrate
```

### 5. Run the Application

```bash
# Development mode with auto-reload
cargo run

# Or with specific features
cargo run --features postgres
```

## 🔧 Detailed Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost/projectguide_rust
DATABASE_MAX_CONNECTIONS=10

# Server Configuration
SERVER_HOST=127.0.0.1
SERVER_PORT=8080

# Authentication
JWT_SECRET=your-super-secret-jwt-key-here
JWT_EXPIRATION_HOURS=24

# Logging
RUST_LOG=info,projectguide_rust=debug
RUST_LOG_STYLE=always

# CORS (if needed)
CORS_ORIGINS=http://localhost:3000,http://localhost:8080
```

### Database Setup

#### PostgreSQL Configuration

1. **Create Database User** (optional, dedicated user):
   ```sql
   CREATE USER projectguide_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE projectguide_rust TO projectguide_user;
   ```

2. **Enable Required Extensions**:
   ```sql
   \c projectguide_rust
   CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
   CREATE EXTENSION IF NOT EXISTS "pgcrypto";
   ```

3. **Verify Connection**:
   ```bash
   psql -U username -h localhost -d projectguide_rust
   ```

### Development Tools Setup

#### VS Code Configuration

Create `.vscode/settings.json`:

```json
{
  "rust-analyzer.checkOnSave.command": "clippy",
  "rust-analyzer.cargo.features": "postgres",
  "rust-analyzer.cargo.loadOutDirsFromCheck": true,
  "rust-analyzer.procMacro.enable": true,
  "files.watcherExclude": {
    "**/target/**": true
  },
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll": true
  }
}
```

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Debug Rust",
      "type": "lldb",
      "request": "launch",
      "program": "${workspaceFolder}/target/debug/projectguide-rust",
      "args": [],
      "cwd": "${workspaceFolder}",
      "environment": {
        "RUST_LOG": "debug"
      },
      "preLaunchTask": "cargo build"
    }
  ]
}
```

Create `.vscode/tasks.json`:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "cargo build",
      "type": "shell",
      "command": "cargo",
      "args": ["build"],
      "group": {
        "kind": "build",
        "isDefault": true
      }
    },
    {
      "label": "cargo test",
      "type": "shell",
      "command": "cargo",
      "args": ["test"],
      "group": "test"
    }
  ]
}
```

## 🧪 Running Tests

### Unit Tests

```bash
# Run all unit tests
cargo test

# Run tests with output
cargo test -- --nocapture

# Run specific test
cargo test test_user_creation

# Run tests in package
cargo test -p projectguide_rust
```

### Integration Tests

```bash
# Run integration tests
cargo test --test integration

# Run specific integration test
cargo test --test integration user_api_tests
```

### Test with Database

```bash
# Setup test database
createdb projectguide_rust_test

# Run tests with test database
export DATABASE_URL=postgresql://username:password@localhost/projectguide_rust_test
cargo test
```

## 📝 Development Workflow

### 1. Feature Development

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes...

# Run tests
cargo test
cargo clippy
cargo fmt

# Commit changes
git add .
git commit -m "feat: implement your feature"
```

### 2. Code Quality Checks

```bash
# Format code
cargo fmt

# Lint code
cargo clippy -- -D warnings

# Run security audit
cargo audit

# Check documentation
cargo doc --no-deps
```

### 3. Database Operations

```bash
# Create new migration
sqlx migrate add create_users_table

# Run migrations
sqlx migrate run

# Revert migration
sqlx migrate revert

# Check migration status
sqlx migrate info
```

## 🐛 Common Issues & Solutions

### Database Connection Issues

**Problem**: `Connection refused` error
```bash
# Solution: Check PostgreSQL is running
brew services list | grep postgresql
brew services start postgresql@14
```

**Problem**: Permission denied
```bash
# Solution: Check database permissions
psql -U postgres
\l  # List databases
\du  # List users
```

### Compilation Issues

**Problem**: `sqlx` compilation errors
```bash
# Solution: Install postgres development libraries
# macOS
brew install postgresql

# Ubuntu
sudo apt-get install libpq-dev
```

**Problem**: Feature flag issues
```bash
# Solution: Run with specific features
cargo run --features postgres
```

### Performance Issues

**Problem**: Slow compilation
```bash
# Solution: Use cargo-watch for development
cargo install cargo-watch
cargo watch -x run

# Or use cargo-chef for faster Docker builds
cargo install cargo-chef
```

## 📚 Useful Commands

### Development Commands

```bash
# Watch for changes and auto-restart
cargo watch -x run

# Run with debug logs
RUST_LOG=debug cargo run

# Run on different port
SERVER_PORT=3000 cargo run

# Run with specific features
cargo run --features postgres,grpc
```

### Database Commands

```bash
# Connect to database
psql -U username -h localhost -d projectguide_rust

# Show tables
\dt

# Show table structure
\d users

# Run SQL file
psql -U username -h localhost -d projectguide_rust -f schema.sql
```

### Testing Commands

```bash
# Run tests with coverage
cargo install cargo-tarpaulin
cargo tarpaulin --out html

# Run benchmarks
cargo bench

# Run documentation tests
cargo test --doc
```

## 🔍 Debugging

### Using GDB/LLDB

```bash
# Build with debug symbols
cargo build

# Debug with lldb (macOS)
lldb target/debug/projectguide-rust

# Debug with gdb (Linux)
gdb target/debug/projectguide-rust
```

### Logging

```bash
# Enable debug logging
RUST_LOG=debug cargo run

# Enable SQL query logging
RUST_LOG=sqlx=debug cargo run

# Structured JSON logging
RUST_LOG_FORMAT=json cargo run
```

---

*For more detailed information, refer to the [Architecture Documentation](../architecture/README.md) and [Testing Guide](testing.md).*