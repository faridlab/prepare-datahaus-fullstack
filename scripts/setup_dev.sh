#!/bin/bash

# Development setup script for the project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Setting up development environment for projectguide-python${NC}"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python 3 is not installed. Please install Python 3.11+ and try again.${NC}"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
if [[ $(echo "$PYTHON_VERSION < 3.11" | bc -l) -eq 1 ]]; then
    echo -e "${YELLOW}Warning: Python version $PYTHON_VERSION detected. Python 3.11+ is recommended.${NC}"
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}Docker is not installed. Some features may not work.${NC}"
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${YELLOW}Docker Compose is not installed. Some features may not work.${NC}"
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${GREEN}Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${GREEN}Activating virtual environment...${NC}"
source venv/bin/activate

# Upgrade pip
echo -e "${GREEN}Upgrading pip...${NC}"
pip install --upgrade pip

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo -e "${GREEN}Installing Poetry...${NC}"
    pip install poetry
else
    echo -e "${GREEN}Poetry is already installed.${NC}"
fi

# Install dependencies using Poetry
echo -e "${GREEN}Installing project dependencies...${NC}"
poetry install

# Copy environment file if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${GREEN}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${YELLOW}Please edit .env file with your configuration before running the application.${NC}"
fi

# Create media and static directories if they don't exist
mkdir -p media staticfiles

# Check if PostgreSQL is running
if command -v pg_isready &> /dev/null; then
    echo -e "${GREEN}Checking PostgreSQL connection...${NC}"
    if pg_isready -h localhost -p 5432 -U postgres &> /dev/null; then
        echo -e "${GREEN}PostgreSQL is running.${NC}"
    else
        echo -e "${YELLOW}PostgreSQL is not running. Please start PostgreSQL service.${NC}"
    fi
else
    echo -e "${YELLOW}PostgreSQL client not found. Please install PostgreSQL client tools.${NC}"
fi

# Check if Redis is running
if command -v redis-cli &> /dev/null; then
    echo -e "${GREEN}Checking Redis connection...${NC}"
    if redis-cli ping &> /dev/null; then
        echo -e "${GREEN}Redis is running.${NC}"
    else
        echo -e "${YELLOW}Redis is not running. Please start Redis service.${NC}"
    fi
else
    echo -e "${YELLOW}Redis client not found. Please install Redis client tools.${NC}"
fi

# Run database migrations
echo -e "${GREEN}Running database migrations...${NC}"
python manage.py makemigrations
python manage.py migrate

# Create superuser if it doesn't exist
echo -e "${GREEN}Checking for superuser...${NC}"
if python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('Superuser exists' if User.objects.filter(is_superuser=True).exists() else 'No superuser found')" | grep -q "No superuser found"; then
    echo -e "${YELLOW}No superuser found. You can create one with: python manage.py createsuperuser${NC}"
fi

# Run tests to verify setup
echo -e "${GREEN}Running tests to verify setup...${NC}"
pytest --tb=short tests/unit/test_domain/test_user_entity.py -v || true

# Check code quality
echo -e "${GREEN}Running code quality checks...${NC}"
poetry run black --check .
poetry run isort --check-only .
poetry run flake8 .
poetry run mypy . || echo -e "${YELLOW}MyPy type checking completed with issues. Fix them before committing.${NC}"

echo -e "${GREEN}Development environment setup complete!${NC}"
echo ""
echo -e "${GREEN}Next steps:${NC}"
echo -e "1. Activate the virtual environment: ${YELLOW}source venv/bin/activate${NC}"
echo -e "2. Start the development server: ${YELLOW}python manage.py runserver${NC}"
echo -e "3. Open your browser to: ${YELLOW}http://localhost:8000${NC}"
echo -e "4. View API docs at: ${YELLOW}http://localhost:8000/api/docs/${NC}"
echo -e "5. Run tests with: ${YELLOW}pytest${NC}"
echo -e ""
echo -e "${GREEN}Docker commands (optional):${NC}"
echo -e "  Development: ${YELLOW}docker-compose -f docker-compose.dev.yml up${NC}"
echo -e "  Production: ${YELLOW}docker-compose up${NC}"