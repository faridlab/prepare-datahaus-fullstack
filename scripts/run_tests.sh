#!/bin/bash

# Test runner script for the project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}Running test suite for projectguide-python${NC}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo -e "${GREEN}Virtual environment activated${NC}"
else
    echo -e "${YELLOW}Virtual environment not found. Please run ./scripts/setup_dev.sh first.${NC}"
fi

# Run different test suites based on arguments
if [ "$1" = "unit" ]; then
    echo -e "${GREEN}Running unit tests...${NC}"
    pytest tests/unit/ -v
elif [ "$1" = "integration" ]; then
    echo -e "${GREEN}Running integration tests...${NC}"
    pytest tests/integration/ -v
elif [ "$1" = "e2e" ]; then
    echo -e "${GREEN}Running end-to-end tests...${NC}"
    pytest tests/e2e/ -v
elif [ "$1" = "coverage" ]; then
    echo -e "${GREEN}Running tests with coverage...${NC}"
    pytest --cov=apps --cov-report=html --cov-report=term-missing
    echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
elif [ "$1" = "watch" ]; then
    echo -e "${GREEN}Running tests in watch mode...${NC}"
    ptw --tests tests/ -v
else
    echo -e "${GREEN}Running all tests...${NC}"
    pytest -v --cov=apps --cov-report=html --cov-report=term-missing
    echo -e "${GREEN}Coverage report generated in htmlcov/index.html${NC}"
fi

echo -e "${GREEN}Test run completed!${NC}"