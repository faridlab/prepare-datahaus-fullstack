# AWS Full Stack Django REST API

A comprehensive Django REST API project demonstrating integration with AWS services including MongoDB Atlas, Lambda, API Gateway, ElastiCache (Redis), Secrets Manager, and SQS.

## Technology Stack

- **Backend**: Django 4.2+ with Django REST Framework
- **Database**: MongoDB Atlas (Cloud-hosted MongoDB)
- **Serverless**: AWS Lambda with AWS SAM
- **API Gateway**: AWS API Gateway for HTTP routing
- **Caching**: AWS ElastiCache (Redis)
- **Secrets**: AWS Secrets Manager
- **Messaging**: AWS SQS (Simple Queue Service)
- **Deployment**: AWS SAM (Serverless Application Model)

## Architecture Overview

```
Client Request → API Gateway → Lambda Function → Django Application
                                           ↓
                                    MongoDB Atlas (Database)
                                           ↓
                                    ElastiCache Redis (Cache)
                                           ↓
                                    SQS (Background Tasks)
```

## Project Structure

```
aws-fullstack-demo/
├── README.md
├── requirements.txt
├── lambda_handler.py          # Lambda entry point
├── template.yaml             # AWS SAM template
├── config/
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── lambda.py
│   │   └── testing.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── models.py         # MongoDB models
│   │   ├── views.py          # API views
│   │   ├── serializers.py    # DRF serializers
│   │   ├── services.py       # Business logic
│   │   ├── aws_utils.py      # AWS service integrations
│   │   └── tasks.py          # Background tasks (SQS)
│   ├── users/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   └── services.py
│   └── shared/
│       ├── __init__.py
│       ├── exceptions.py
│       ├── middleware.py
│       └── utils.py
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_aws_integration.py
│   └── test_models.py
└── scripts/
    ├── deploy.sh
    ├── setup_secrets.py
    └── test_local.py
```

## Features Demonstrated

### 1. MongoDB Atlas Integration
- User management with MongoDB documents
- Product catalog with MongoDB collections
- Real-time data synchronization

### 2. AWS Lambda Serverless
- Django application running in Lambda functions
- Cold start optimization
- Environment-specific configuration

### 3. API Gateway Routing
- RESTful API endpoints
- Request/response transformations
- Authentication and authorization

### 4. ElastiCache (Redis) Caching
- Query result caching
- Session storage
- Rate limiting

### 5. Secrets Manager
- Secure database credentials
- API key management
- Environment-specific secrets

### 6. SQS Message Queuing
- Background job processing
- Email notifications
- Data synchronization tasks

## Quick Start

### Prerequisites

1. AWS CLI installed and configured
2. AWS SAM CLI installed
3. Python 3.9+
4. MongoDB Atlas account and cluster
5. Redis instance in ElastiCache

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd aws-fullstack-demo

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Local Development

```bash
# Set environment variables
export DJANGO_SETTINGS_MODULE=config.settings.testing
export MONGODB_URI="mongodb://localhost:27017/aws_fullstack"
export REDIS_URL="redis://localhost:6379/0"

# Run local tests
python scripts/test_local.py

# Start local development server
python manage.py runserver
```

### AWS Deployment

```bash
# Package and deploy to AWS
sam build
sam deploy --guided

# Set up secrets
python scripts/setup_secrets.py
```

## API Endpoints

### Users
- `GET /api/users/` - List all users
- `POST /api/users/` - Create new user
- `GET /api/users/{id}/` - Get user details
- `PUT /api/users/{id}/` - Update user
- `DELETE /api/users/{id}/` - Delete user

### Products
- `GET /api/products/` - List products (with caching)
- `POST /api/products/` - Create product
- `GET /api/products/{id}/` - Get product details
- `PUT /api/products/{id}/` - Update product

### Background Tasks
- `POST /api/tasks/send-email/` - Queue email notification
- `POST /api/tasks/sync-data/` - Queue data synchronization

## Environment Variables

- `DJANGO_SETTINGS_MODULE` - Django settings module
- `MONGODB_URI` - MongoDB Atlas connection string
- `REDIS_URL` - ElastiCache Redis endpoint
- `AWS_REGION` - AWS region
- `SQS_QUEUE_URL` - SQS queue URL
- `SECRET_NAME` - Secrets Manager secret name

## Monitoring and Logs

- CloudWatch Logs for Lambda functions
- X-Ray tracing for performance monitoring
- MongoDB Atlas monitoring for database performance
- ElastiCache metrics for cache performance

## Cost Optimization

- Lambda functions auto-scale based on demand
- Redis caching reduces database queries
- SQS decouples components for better resource utilization
- Serverless architecture eliminates idle server costs

## Security Best Practices

- Secrets Manager for credential management
- IAM roles for least privilege access
- API Gateway throttling and authentication
- VPC endpoints for private connectivity
- Encrypted data in transit and at rest

## Troubleshooting

### Common Issues

1. **Lambda Cold Starts**: Use provisioned concurrency
2. **Database Connection Limits**: Implement connection pooling
3. **Cache Misses**: Monitor Redis performance and optimize TTL
4. **SQS Message Processing**: Implement dead-letter queues

### Monitoring Commands

```bash
# Check Lambda logs
sam logs -n DjangoFunction --stack-name aws-fullstack-django --tail

# Monitor CloudWatch metrics
aws cloudwatch get-metric-statistics --namespace AWS/Lambda --metric-name Invocations

# Check MongoDB Atlas metrics
# Log into MongoDB Atlas dashboard
```

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes with tests
4. Submit pull request

## License

MIT License