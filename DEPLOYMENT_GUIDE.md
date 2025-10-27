# AWS Full Stack Django - Deployment Guide

This comprehensive guide will help you understand and deploy the AWS Full Stack Django application that demonstrates integration with multiple AWS services.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [AWS Services Explained](#aws-services-explained)
4. [Local Development Setup](#local-development-setup)
5. [AWS Deployment](#aws-deployment)
6. [API Endpoints](#api-endpoints)
7. [Monitoring and Troubleshooting](#monitoring-and-troubleshooting)
8. [Cost Optimization](#cost-optimization)
9. [Security Best Practices](#security-best-practices)

## Architecture Overview

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Client    │───▶│ API Gateway │───▶│   Lambda    │───▶│   Django    │
│ (Web/Mobile)│    │             │    │  Function   │    │ Application │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                                                                  │
                                                                  ▼
                       ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
                       │ MongoDB     │    │   Redis     │    │     SQS     │
                       │   Atlas     │    │ElastiCache  │    │  Queues     │
                       └─────────────┘    └─────────────┘    └─────────────┘
                                          ▲
                                          │
                       ┌─────────────┐    │
                       │ Secrets     │────┘
                       │ Manager     │
                       └─────────────┘
```

## Prerequisites

### Required Tools

1. **AWS CLI** - Configure with your AWS credentials:
   ```bash
   pip install awscli
   aws configure
   ```

2. **AWS SAM CLI** - For serverless deployment:
   ```bash
   pip install aws-sam-cli
   ```

3. **Python 3.9+** - Application runtime

4. **MongoDB Atlas Account** - Free tier available

5. **Redis Instance** - Can be ElastiCache or local Redis for development

### AWS Permissions

Your AWS user/role needs the following permissions:
- AWS Lambda
- API Gateway
- CloudFormation
- IAM
- Secrets Manager
- SQS
- ElastiCache
- CloudWatch Logs

## AWS Services Explained

### 1. MongoDB Atlas
**What it is**: Fully managed MongoDB cloud database service

**How it works in this project**:
- Primary database for user data and products
- Stores documents with rich, nested structures
- Provides automatic scaling and backups
- Handles complex queries and aggregations

**Key Features Demonstrated**:
- Document-based data modeling
- Embedded documents for user profiles
- Complex queries with filtering and sorting
- Connection management for serverless environments

### 2. AWS SAM (Serverless Application Model)
**What it is**: Framework for building serverless applications using YAML templates

**How it works in this project**:
- Defines all AWS resources in `template.yaml`
- Manages dependencies between services
- Enables automated deployment and updates
- Handles parameterization for different environments

**Key Features Demonstrated**:
- Infrastructure as Code (IaC)
- Multi-environment support
- Resource dependency management
- Automated deployments

### 3. API Gateway
**What it is**: AWS service for creating, publishing, and managing APIs

**How it works in this project**:
- Entry point for all HTTP requests
- Routes requests to Lambda functions
- Handles authentication and authorization
- Provides request/response transformations

**Key Features Demonstrated**:
- RESTful API routing
- JWT authentication integration
- CORS configuration
- Request validation

### 4. AWS Lambda
**What it is**: Serverless compute service that runs code in response to events

**How it works in this project**:
- Hosts the Django application
- Automatically scales based on traffic
- Handles HTTP requests from API Gateway
- Processes SQS messages for background tasks

**Key Features Demonstrated**:
- Cold start optimization
- Environment-specific configuration
- Integration with multiple AWS services
- Error handling and logging

### 5. ElastiCache (Redis)
**What it is**: Fully managed in-memory data store service

**How it works in this project**:
- Caches frequently accessed data
- Stores session information
- Implements rate limiting
- Provides temporary storage for tasks

**Key Features Demonstrated**:
- Query result caching
- Session management
- Rate limiting implementation
- Distributed caching

### 6. Secrets Manager
**What it is**: AWS service for securely storing and managing secrets

**How it works in this project**:
- Stores database credentials
- Manages API keys and tokens
- Provides secure access to sensitive data
- Enables automatic credential rotation

**Key Features Demonstrated**:
- Secure credential storage
- Integration with Lambda
- Environment-specific secrets
- Backup and recovery

### 7. SQS (Simple Queue Service)
**What it is**: Fully managed message queuing service

**How it works in this project**:
- Handles background task processing
- Decouples application components
- Provides reliable message delivery
- Enables asynchronous workflows

**Key Features Demonstrated**:
- Background task queues
- Email processing
- Data synchronization
- Error handling and retries

## Local Development Setup

### 1. Environment Setup

```bash
# Clone the repository
git clone <repository-url>
cd aws-fullstack-demo

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration

Create `.env` file with local settings:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Local Development Settings
ENVIRONMENT=testing
DEBUG=true
DJANGO_SETTINGS_MODULE=config.settings.testing

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/aws_fullstack_test
MONGODB_NAME=aws_fullstack_test

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# JWT Configuration
JWT_SECRET_KEY=your-local-jwt-secret-key

# Email Configuration (for development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

### 3. Local Services

Start required local services:

```bash
# Start MongoDB (using Docker)
docker run -d -p 27017:27017 --name mongodb mongo:latest

# Start Redis (using Docker)
docker run -d -p 6379:6379 --name redis redis:latest
```

### 4. Django Setup

```bash
# Create Django migrations (if using any Django models)
python manage.py makemigrations

# Run tests
python scripts/test_local.py

# Start development server
python manage.py runserver
```

### 5. Test the Application

```bash
# Run all tests
python scripts/test_local.py --full

# Test database connections only
python scripts/test_local.py --database-only

# Test API endpoints (requires running server)
python scripts/test_local.py --api-only
```

## AWS Deployment

### 1. Configure AWS Credentials

```bash
aws configure
# AWS Access Key ID: YOUR_ACCESS_KEY
# AWS Secret Access Key: YOUR_SECRET_KEY
# Default region name: us-east-1
# Default output format: json
```

### 2. Set Up Secrets Manager

```bash
# Create secrets in AWS Secrets Manager
python scripts/setup_secrets.py

# List existing secrets
python scripts/setup_secrets.py --list

# Verify secrets configuration
python scripts/setup_secrets.py --verify
```

### 3. Deploy the Application

```bash
# Full deployment (recommended)
./scripts/deploy.sh

# Step-by-step deployment
./scripts/deploy.sh setup    # Setup environment
./scripts/deploy.sh build    # Build application
./scripts/deploy.sh deploy   # Deploy to AWS
```

### 4. Monitor Deployment

```bash
# Check CloudFormation stack status
aws cloudformation describe-stacks \
    --stack-name aws-fullstack-django-dev \
    --query 'Stacks[0].StackStatus'

# View Lambda logs
sam logs -n DjangoFunction --stack-name aws-fullstack-django-dev --tail
```

### 5. Test Deployed Application

Get the API URL from deployment outputs and test:

```bash
# Test health check
curl https://your-api-url.execute-api.us-east-1.amazonaws.com/health/

# Test system info
curl https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/system/info/
```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register/` | Register new user |
| POST | `/api/v1/auth/login/` | User login |
| POST | `/api/v1/auth/logout/` | User logout |
| POST | `/api/v1/auth/refresh-token/` | Refresh JWT token |
| POST | `/api/v1/auth/password/change/` | Change password |
| POST | `/api/v1/auth/password/reset/` | Request password reset |
| POST | `/api/v1/auth/password/reset/confirm/` | Confirm password reset |

### User Profile

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/profile/` | Get user profile |
| PUT/PATCH | `/api/v1/profile/` | Update user profile |
| GET | `/api/v1/stats/` | Get user statistics |

### Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/products/` | List products (with caching) |
| POST | `/api/v1/products/` | Create product |
| GET | `/api/v1/products/{product_id}/` | Get product details |
| PUT/PATCH | `/api/v1/products/{product_id}/` | Update product |
| DELETE | `/api/v1/products/{product_id}/` | Delete product |

### Background Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tasks/` | Create background task |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health/` | Health check |
| GET | `/api/v1/system/info/` | System information |
| GET | `/api/v1/system/health/` | AWS services health |

### Example API Usage

#### Register a new user
```bash
curl -X POST https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "confirm_password": "SecurePass123!",
    "profile": {
      "first_name": "John",
      "last_name": "Doe"
    }
  }'
```

#### Login
```bash
curl -X POST https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

#### Create a product
```bash
curl -X POST https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/products/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "sku": "PROD-001",
    "name": "Sample Product",
    "price": 29.99,
    "description": "A sample product",
    "category": "Electronics"
  }'
```

#### Create a background task
```bash
curl -X POST https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/tasks/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "task_type": "generate_report",
    "report_type": "user_summary",
    "recipient_email": "admin@example.com"
  }'
```

## Monitoring and Troubleshooting

### CloudWatch Logs

Monitor application logs:
```bash
# View Lambda function logs
sam logs -n DjangoFunction --stack-name aws-fullstack-django-dev --tail

# View specific time range
sam logs -n DjangoFunction --stack-name aws-fullstack-django-dev \
    --start-time '2023-01-01T00:00:00' --end-time '2023-01-01T23:59:59'
```

### Health Checks

Monitor application health:
```bash
# Application health check
curl https://your-api-url.execute-api.us-east-1.amazonaws.com/health/

# AWS services health
curl https://your-api-url.execute-api.us-east-1.amazonaws.com/api/v1/system/health/
```

### Common Issues and Solutions

#### 1. Lambda Cold Starts
**Problem**: Slow initial response times
**Solution**:
- Use provisioned concurrency
- Optimize initialization code
- Keep functions warm with scheduled events

#### 2. Database Connection Issues
**Problem**: MongoDB connection timeouts
**Solution**:
- Check connection string in Secrets Manager
- Verify network connectivity
- Implement connection pooling

#### 3. Redis Connection Errors
**Problem**: ElastiCache connection failures
**Solution**:
- Verify security group settings
- Check VPC configuration
- Validate Redis endpoint

#### 4. SQS Message Processing
**Problem**: Messages not being processed
**Solution**:
- Check Lambda permissions
- Verify queue configuration
- Monitor DLQ (Dead Letter Queue)

## Cost Optimization

### 1. Lambda Functions
- Use appropriate memory allocation
- Implement provisioned concurrency for predictable workloads
- Monitor and optimize execution times

### 2. ElastiCache
- Choose appropriate instance size
- Implement cache eviction policies
- Monitor cache hit rates

### 3. API Gateway
- Enable caching where appropriate
- Use request/response compression
- Monitor usage patterns

### 4. Data Transfer
- Minimize data transfer between services
- Use CloudFront for static assets
- Optimize API response sizes

## Security Best Practices

### 1. Authentication and Authorization
- Use JWT tokens with appropriate expiration
- Implement role-based access control
- Validate all inputs

### 2. Data Protection
- Encrypt data in transit (TLS)
- Use Secrets Manager for credentials
- Implement audit logging

### 3. Network Security
- Use VPC endpoints for private connectivity
- Implement security groups
- Enable WAF for API Gateway

### 4. Application Security
- Validate and sanitize all inputs
- Implement rate limiting
- Use parameterized queries

## Next Steps

1. **Monitoring**: Set up CloudWatch dashboards and alerts
2. **CI/CD**: Implement automated testing and deployment pipelines
3. **Scaling**: Configure auto-scaling policies
4. **Backup**: Implement backup strategies for MongoDB
5. **Performance**: Optimize database queries and caching strategies

## Support

For issues and questions:
1. Check CloudWatch logs for error details
2. Verify AWS service configurations
3. Review this troubleshooting guide
4. Consult AWS documentation for specific services

Remember to delete resources when no longer needed to avoid charges:

```bash
./scripts/deploy.sh delete
```

---

This project demonstrates a complete AWS serverless architecture with Django, showcasing best practices for building scalable, secure, and maintainable applications.