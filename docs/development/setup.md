# Development Environment Setup

This guide helps you set up your development environment for working on this Python project with Django.

## 📋 Prerequisites

### Required Software

1. **Python** (version 3.11+ recommended)
   - **macOS**: `brew install python@3.11`
   - **Ubuntu**: `sudo apt-get install python3.11 python3.11-venv python3.11-dev`
   - **Windows**: Download from [python.org](https://www.python.org/downloads/)

2. **PostgreSQL** (version 14+)
   - **macOS**: `brew install postgresql@14`
   - **Ubuntu**: `sudo apt-get install postgresql-14`
   - **Windows**: Download from [postgresql.org](https://www.postgresql.org/download/)

3. **Redis** (version 7+)
   - **macOS**: `brew install redis`
   - **Ubuntu**: `sudo apt-get install redis-server`
   - **Windows**: Download from [redis.io](https://redis.io/download)

4. **Git**
   ```bash
   # macOS
   brew install git

   # Ubuntu
   sudo apt-get install git

   # Windows: Download from git-scm.com
   ```

### Recommended Tools

1. **Visual Studio Code** with extensions:
   - Python
   - Django
   - Pylance
   - Black Formatter
   - isort
   - GitLens
   - Docker

2. **Package Management**:
   - **Poetry** (recommended): `pip install poetry`
   - Or **pip-tools**: `pip install pip-tools`

3. **Database Client**:
   - DBeaver (cross-platform)
   - pgAdmin (web-based)
   - TablePlus (macOS)

4. **API Testing**:
   - Postman
   - Insomnia
   - `curl` (command line)
   - HTTPie (`pip install httpie`)

## 🚀 Quick Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd projectguide-python
```

### 2. Set Up Python Environment

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# Install dependencies (Poetry - recommended)
poetry install
poetry install --with dev  # Include development dependencies

# OR install dependencies (pip)
pip install -r requirements/development.txt
```

### 3. Set Up Database

```bash
# Start PostgreSQL service
brew services start postgresql@14  # macOS
sudo systemctl start postgresql    # Linux

# Start Redis service
brew services start redis  # macOS
sudo systemctl start redis  # Linux

# Create database
createdb projectguide_python

# Set up environment variables
cp .env.example .env
# Edit .env with your database credentials
```

### 4. Run Database Migrations

```bash
python manage.py makemigrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

### 5. Run the Application

```bash
# Development server
python manage.py runserver

# With custom host/port
python manage.py runserver 0.0.0.0:8000

# Start Celery worker (if using background tasks)
celery -A config worker -l info

# Start Celery beat scheduler (if using periodic tasks)
celery -A config beat -l info
```

## 🔧 Detailed Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Django Configuration
DEBUG=True
SECRET_KEY=your-super-secret-django-key-here
DJANGO_SETTINGS_MODULE=config.settings.development

# Database Configuration
DATABASE_URL=postgresql://username:password@localhost/projectguide_python
DATABASE_MAX_CONNECTIONS=10

# Server Configuration
SERVER_HOST=127.0.0.1
SERVER_PORT=8000

# Authentication
JWT_SECRET=your-super-secret-jwt-key-here
JWT_EXPIRATION_HOURS=24

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# Logging
LOG_LEVEL=DEBUG
LOG_FORMAT=verbose

# CORS (if needed)
CORS_ORIGINS=http://localhost:3000,http://localhost:8000

# Email Configuration (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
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
# Run all tests
pytest

# Run tests with verbose output
pytest -v

# Run specific test file
pytest tests/unit/test_user.py

# Run specific test function
pytest tests/unit/test_user.py::test_user_creation

# Run tests with coverage
pytest --cov=apps
pytest --cov-report=html
```

### Integration Tests

```bash
# Run integration tests
pytest tests/integration/

# Run specific integration test
pytest tests/integration/test_user_api.py

# Run tests with coverage for integration tests
pytest tests/integration/ --cov=apps --cov-report=html
```

### End-to-End Tests

```bash
# Run e2e tests
pytest tests/e2e/

# Run e2e tests with specific browser
pytest tests/e2e/ --browser chrome
```

### Test with Database

```bash
# Setup test database
createdb projectguide_python_test

# Run tests with test database
export DATABASE_URL=postgresql://username:password@localhost/projectguide_python_test
pytest

# Or use pytest configuration
pytest --ds=tests.settings
```

## 📝 Development Workflow

### 1. Feature Development

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes...

# Run tests
pytest
black --check .
isort --check-only .
flake8 .
mypy .

# Format code (if checks fail)
black .
isort .

# Commit changes
git add .
git commit -m "feat: implement your feature"
```

### 2. Code Quality Checks

```bash
# Format code
black .
isort .

# Lint code
flake8 .
mypy .

# Run security audit
safety check
# or
bandit -r apps/

# Run pre-commit hooks
pre-commit run --all-files

# Check for missing migrations
python manage.py makemigrations --dry-run

# Check Django system
python manage.py check --deploy
```

### 3. Database Operations

```bash
# Create new migration
python manage.py makemigrations

# Run migrations
python manage.py migrate

# Show migration status
python manage.py showmigrations

# Create specific app migration
python manage.py makemigrations your_app_name

# Reset migrations (development only)
python manage.py migrate your_app_name zero
python manage.py makemigrations your_app_name
python manage.py migrate
```

## 🐛 Common Issues & Solutions

### Database Connection Issues

**Problem**: `Connection refused` error
```bash
# Solution: Check PostgreSQL is running
brew services list | grep postgresql
brew services start postgresql@14

# Check Redis is running
brew services list | grep redis
brew services start redis
```

**Problem**: Permission denied
```bash
# Solution: Check database permissions
psql -U postgres
\l  # List databases
\du  # List users

# Create database and user
CREATE DATABASE projectguide_python;
CREATE USER projectguide_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE projectguide_python TO projectguide_user;
```

### Environment Issues

**Problem**: Module import errors
```bash
# Solution: Check virtual environment activation
which python
python --version

# Reinstall dependencies
pip install -r requirements/development.txt

# Or with Poetry
poetry install
```

**Problem**: Django settings not found
```bash
# Solution: Check DJANGO_SETTINGS_MODULE environment variable
export DJANGO_SETTINGS_MODULE=config.settings.development

# Or specify in manage.py
python manage.py settings --settings=config.settings.development
```

### Dependencies Issues

**Problem**: psycopg2 installation error
```bash
# Solution: Install postgres development libraries
# macOS
brew install postgresql

# Ubuntu
sudo apt-get install libpq-dev

# Then install psycopg2-binary
pip install psycopg2-binary
```

**Problem**: Poetry compatibility issues
```bash
# Solution: Update Poetry or use pip
poetry self update

# Or use pip-tools
pip install pip-tools
pip-compile requirements/development.in
```

### Performance Issues

**Problem**: Slow development server
```bash
# Solution: Use Django's development server with reload
python manage.py runserver --noreload

# Use Django Debug Toolbar for debugging
pip install django-debug-toolbar
```

**Problem**: Slow tests
```bash
# Solution: Run tests in parallel
pip install pytest-xdist
pytest -n auto

# Use pytest-database for faster test database setup
pip install pytest-django
```

## 📚 Useful Commands

### Development Commands

```bash
# Start development server with auto-reload
python manage.py runserver

# Run with debug logs
LOG_LEVEL=DEBUG python manage.py runserver

# Run on different port
python manage.py runserver 0.0.0.0:3000

# Django shell
python manage.py shell

# Django shell with specific settings
python manage.py shell --settings=config.settings.development
```

### Database Commands

```bash
# Connect to database
psql -U username -h localhost -d projectguide_python

# Show tables
\dt

# Show table structure
\d users

# Run SQL file
psql -U username -h localhost -d projectguide_python -f schema.sql

# Django database shell
python manage.py dbshell

# Django database operations
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations
```

### Testing Commands

```bash
# Run tests with coverage
pytest --cov=apps --cov-report=html

# Run tests in parallel
pytest -n auto

# Run specific test markers
pytest -m unit
pytest -m integration
pytest -m slow

# Generate coverage badge
pip install coverage-badge
coverage badge -o docs/coverage.svg

# Run benchmarks
pip install pytest-benchmark
pytest --benchmark-only

# Run Django management command tests
python manage.py test
```

## 🔍 Debugging

### Using Python Debuggers

```bash
# Use Python built-in debugger
python -m pdb manage.py runserver

# Use ipdb (enhanced debugger)
pip install ipdb
python -m ipdb manage.py runserver

# Debug with VS Code
# Set breakpoints in code and use VS Code debugger
```

### Django Debug Tools

```bash
# Install Django Debug Toolbar
pip install django-debug-toolbar

# Install Django Extensions for shell_plus
pip install django-extensions

# Enhanced shell with auto-loaded models
python manage.py shell_plus

# Print SQL queries
python manage.py shell_plus --print-sql
```

### Logging

```bash
# Enable debug logging
LOG_LEVEL=DEBUG python manage.py runserver

# Enable Django SQL logging
python manage.py runserver --settings=config.settings.debug_sql

# Structured JSON logging
LOG_FORMAT=json python manage.py runserver

# Enable specific logger
python manage.py runserver --log-level=DEBUG
```

### Performance Profiling

```bash
# Install profiling tools
pip install django-silk
pip install py-spy

# Profile Django requests
python manage.py runserver --with-silk

# Profile running process
py-spy top --pid <pid>

# Profile with pytest
pytest --profile
```

---

*For more detailed information, refer to the [Architecture Documentation](../architecture/README.md) and [Testing Guide](testing.md).*