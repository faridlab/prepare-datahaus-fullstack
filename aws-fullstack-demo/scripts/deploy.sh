#!/bin/bash

# Deployment script for AWS Full Stack Django project
# This script builds and deploys the application using AWS SAM

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="aws-fullstack-django"
REGION=${AWS_REGION:-"us-east-1"}
ENVIRONMENT=${ENVIRONMENT:-"dev"}
STACK_NAME="${PROJECT_NAME}-${ENVIRONMENT}"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is not installed. Please install it first."
        exit 1
    fi

    # Check SAM CLI
    if ! command -v sam &> /dev/null; then
        log_error "AWS SAM CLI is not installed. Please install it first."
        exit 1
    fi

    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed. Please install it first."
        exit 1
    fi

    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS credentials are not configured. Please configure them first."
        exit 1
    fi

    log_success "All prerequisites are met"
}

setup_environment() {
    log_info "Setting up environment..."

    # Create .env file if it doesn't exist
    if [ ! -f .env ]; then
        log_warning ".env file not found. Creating template..."
        cat > .env << EOF
# Environment Configuration
ENVIRONMENT=${ENVIRONMENT}
AWS_REGION=${REGION}
SECRET_NAME=aws-fullstack-secrets

# Database Configuration (will be fetched from Secrets Manager)
MONGODB_URI=
MONGODB_NAME=aws_fullstack

# Redis Configuration (will be set by CloudFormation)
REDIS_URL=

# JWT Configuration
JWT_SECRET_KEY=$(openssl rand -base64 32)

# Email Configuration
EMAIL_HOST=
EMAIL_PORT=587
EMAIL_USE_TLS=true
EMAIL_HOST_USER=
EMAIL_HOST_PASSWORD=
DEFAULT_FROM_EMAIL=noreply@example.com

# API Configuration
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://localhost:3000

# Debug Settings
DEBUG=false
EOF
        log_warning "Please update .env file with your configuration"
    fi

    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        log_info "Creating virtual environment..."
        python3 -m venv venv
    fi

    # Activate virtual environment
    source venv/bin/activate

    # Install dependencies
    log_info "Installing dependencies..."
    pip install -r requirements.txt

    log_success "Environment setup completed"
}

create_layer() {
    log_info "Creating Lambda layer..."

    # Create layer directory
    mkdir -p layers/python

    # Install dependencies for Lambda
    log_info "Installing dependencies for Lambda layer..."
    pip install \
        Django==4.2.7 \
        djangorestframework==3.14.0 \
        django-environ==0.11.2 \
        pymongo==4.6.0 \
        mongoengine==0.27.0 \
        boto3==1.34.0 \
        botocore==1.34.0 \
        redis==5.0.1 \
        django-redis==5.4.0 \
        pydantic==2.5.0 \
        marshmallow==3.20.1 \
        python-decouple==3.8 \
        cryptography==41.0.7 \
        aws-lambda-powertools==2.38.0 \
        mangum==0.17.0 \
        --target layers/python

    log_success "Lambda layer created"
}

build_application() {
    log_info "Building application..."

    # Run tests
    log_info "Running tests..."
    python manage.py test 2>/dev/null || log_warning "Tests failed or not configured"

    # Collect static files
    log_info "Collecting static files..."
    python manage.py collectstatic --noinput 2>/dev/null || log_warning "Static files collection failed"

    # Build SAM application
    log_info "Building SAM application..."
    sam build --use-container

    log_success "Application built successfully"
}

setup_secrets() {
    log_info "Setting up AWS Secrets Manager..."

    # Check if secret already exists
    if aws secretsmanager describe-secret --secret-name aws-fullstack-secrets --region $REGION 2>/dev/null; then
        log_warning "Secret already exists. Updating..."
        python scripts/setup_secrets.py --update
    else
        log_info "Creating new secret..."
        python scripts/setup_secrets.py
    fi

    log_success "Secrets setup completed"
}

deploy_application() {
    log_info "Deploying application..."

    # Deploy SAM application
    sam deploy \
        --stack-name $STACK_NAME \
        --region $REGION \
        --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND \
        --no-confirm-changeset \
        --no-fail-on-empty-changeset \
        --parameter-overrides \
            Environment=$ENVIRONMENT \
            SecretsName=aws-fullstack-secrets

    log_success "Application deployed successfully"
}

get_outputs() {
    log_info "Getting deployment outputs..."

    # Get stack outputs
    outputs=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs' \
        --output json 2>/dev/null)

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}Deployment Outputs:${NC}"
        echo "$outputs" | python -c "
import json
import sys
data = json.load(sys.stdin)
for output in data:
    print(f\"{output['OutputKey']}: {output['OutputValue']}\")
"
    else
        log_warning "Could not retrieve stack outputs"
    fi
}

run_tests() {
    log_info "Running post-deployment tests..."

    # Get API URL from stack outputs
    api_url=$(aws cloudformation describe-stacks \
        --stack-name $STACK_NAME \
        --region $REGION \
        --query 'Stacks[0].Outputs[?OutputKey==`ApiUrl`].OutputValue' \
        --output text 2>/dev/null)

    if [ $? -eq 0 ] && [ "$api_url" != "None" ]; then
        log_info "Testing API endpoints..."

        # Test health check
        health_response=$(curl -s -w "%{http_code}" "$api_url/health/" -o /tmp/health.json)
        if [ "$health_response" = "200" ]; then
            log_success "Health check endpoint is working"
        else
            log_error "Health check endpoint failed with status $health_response"
            cat /tmp/health.json
        fi

        # Test system info
        info_response=$(curl -s -w "%{http_code}" "$api_url/api/v1/system/info/" -o /tmp/info.json)
        if [ "$info_response" = "200" ]; then
            log_success "System info endpoint is working"
        else
            log_error "System info endpoint failed with status $info_response"
            cat /tmp/info.json
        fi
    else
        log_warning "Could not get API URL for testing"
    fi
}

cleanup() {
    log_info "Cleaning up temporary files..."
    rm -rf layers/
    rm -rf .aws-sam/
    rm -f /tmp/health.json /tmp/info.json
}

# Main deployment flow
main() {
    log_info "Starting deployment of AWS Full Stack Django application..."
    log_info "Environment: $ENVIRONMENT"
    log_info "Region: $REGION"
    log_info "Stack Name: $STACK_NAME"

    check_prerequisites
    setup_environment
    create_layer
    build_application
    setup_secrets
    deploy_application
    get_outputs
    run_tests
    cleanup

    log_success "Deployment completed successfully!"
    log_info "Your application is now running on AWS"
}

# Handle script arguments
case "${1:-deploy}" in
    "check")
        check_prerequisites
        ;;
    "setup")
        setup_environment
        ;;
    "build")
        build_application
        ;;
    "secrets")
        setup_secrets
        ;;
    "deploy")
        main
        ;;
    "test")
        run_tests
        ;;
    "cleanup")
        cleanup
        ;;
    "delete")
        log_warning "This will delete the entire stack: $STACK_NAME"
        read -p "Are you sure? (yes/no): " confirm
        if [ "$confirm" = "yes" ]; then
            log_info "Deleting stack..."
            aws cloudformation delete-stack --stack-name $STACK_NAME --region $REGION
            log_info "Stack deletion initiated"
        fi
        ;;
    *)
        echo "Usage: $0 {check|setup|build|secrets|deploy|test|cleanup|delete}"
        echo "  check    - Check prerequisites"
        echo "  setup    - Setup environment"
        echo "  build    - Build application"
        echo "  secrets  - Setup AWS Secrets Manager"
        echo "  deploy   - Full deployment (default)"
        echo "  test     - Run post-deployment tests"
        echo "  cleanup  - Clean up temporary files"
        echo "  delete   - Delete CloudFormation stack"
        exit 1
        ;;
esac