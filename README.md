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
.
├── README.md                    # Project overview
├── DEPLOYMENT_GUIDE.md          # Complete deployment guide
├── template.yaml               # AWS SAM infrastructure template
├── lambda_handler.py           # Lambda entry point
├── requirements.txt            # Python dependencies
├── manage.py                   # Django management script
├── config/                     # Django configuration
│   ├── settings/               # Environment-specific settings
│   ├── urls.py                # URL configuration
│   ├── wsgi.py                # WSGI application
│   └── asgi.py                # ASGI application
├── apps/                       # Django applications
│   ├── core/                   # Core functionality with AWS integrations
│   ├── users/                  # User management
│   └── shared/                 # Shared utilities
└── scripts/                    # Deployment and testing scripts
    └── deploy.sh              # Full deployment automation
```

## 📚 Learning Resources

### 🎯 **Complete Tutorial Series**
Want to master AWS technologies? We have comprehensive tutorials that take you from beginner to advanced level:

| Tutorial | Technology | What You'll Learn |
|---------|-----------|-------------------|
| [📖 MongoDB Atlas Tutorial](./TUTORIALS/01_MONGODB_ATLAS_TUTORIAL.md) | Database | The magic filing cabinet for your data |
| [⚡ AWS Lambda Tutorial](./TUTORIALS/02_AWS_LAMBDA_TUTORIAL.md) | Serverless | The magic chef who appears out of thin air |
| [🚪 API Gateway Tutorial](./TUTORIALS/03_API_GATEWAY_TUTORIAL.md) | API | The smart receptionist for your application |
| [⚡ Redis/ElastiCache Tutorial](./TUTORIALS/04_REDIS_ELASTICACHE_TUTORIAL.md) | Caching | The super-fast mini-fridge for your data |

**Start Here:** [📚 Tutorial Guide](./TUTORIALS/README.md) → [🧒 Beginner Friendly Tech Guide](./TECHNOLOGY_GUIDE.md) → [🏠 Local Setup Guide](./LOCAL_SETUP_GUIDE.md)**

### 🎯 **Recommended Learning Path**

**For Complete Beginners (1-2 weeks):**
1. 📖 [Technology Guide](./TECHNOLOGY_GUIDE.md) - Understand how everything works
2. 🏠 [Local Setup Guide](./LOCAL_SETUP_GUIDE.md) - Get it running locally
3. 📖 [Mongo Atlas Tutorial](./TUTORIALS/01_MONGODB_ATLAS_TUTORIAL.md) - Learn databases

**For Intermediate (2-4 weeks):**
4. ⚡ [Lambda Tutorial](./TUTORIALS/02_AWS_LAMBDA_TUTORIAL.md) - Serverless computing
5. 🚪 [API Gateway Tutorial](./TUTORIALS/03_API_GATEWAY_TUTORIAL.md) - API management
6. ⚡ [Redis Tutorial](./TUTORIALS/04_REDIS_ELASTICACHE_TUTORIAL.md) - Performance optimization

**For Advanced (4-6 weeks):**
7. 🚀 [Deployment Guide](./DEPLOYMENT_GUIDE.md) - Deploy to AWS
8. 🔧 Experiment with the code examples
9. 🎯 Build your own features

### 📖 **Tutorial Features**
- 🧒 **Simple analogies** for complex concepts
- 🔬 **Technical deep dives** with code examples
- 🛠️ **Step-by-step setup** instructions
- 🌟 **Real-world examples** you can try
- 📋 **Best practices** and tips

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
cd aws-fullstack-django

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

# Or use the deployment script
./scripts/deploy.sh
```

## API Endpoints

### Users
- `POST /api/v1/auth/register/` - Create new user
- `POST /api/v1/auth/login/` - User login
- `POST /api/v1/auth/logout/` - User logout
- `GET /api/v1/profile/` - Get user profile
- `PUT /api/v1/profile/` - Update user profile

### Products
- `GET /api/v1/products/` - List products (with caching)
- `POST /api/v1/products/` - Create product
- `GET /api/v1/products/{product_id}/` - Get product details
- `PUT /api/v1/products/{product_id}/` - Update product
- `DELETE /api/v1/products/{product_id}/` - Delete product

### Background Tasks
- `POST /api/v1/tasks/` - Queue background task

### System
- `GET /health/` - Health check
- `GET /api/v1/system/info/` - System information
- `GET /api/v1/system/health/` - AWS services health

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