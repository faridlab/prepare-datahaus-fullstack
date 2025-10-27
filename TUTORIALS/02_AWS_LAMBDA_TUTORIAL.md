# ⚡ AWS Lambda Complete Tutorial

*From "What's Serverless?" to "Building Production Applications"*

---

## 📚 Table of Contents

1. [What is AWS Lambda?](#what-is-aws-lambda)
2. [Simple Explanation](#simple-explanation)
3. [Technical Deep Dive](#technical-deep-dive)
4. [Setting Up AWS Lambda](#setting-up-aws-lambda)
5. [Creating Your First Function](#creating-your-first-function)
6. [Django on Lambda](#django-on-lambda)
7. [Advanced Lambda Features](#advanced-lambda-features)
8. [Best Practices](#best-practices)
9. [Real-World Examples](#real-world-examples)

---

## 🎯 What is AWS Lambda?

### Simple Answer:
AWS Lambda is like having a **magic worker who appears out of thin air** whenever someone needs something done, does the work perfectly, then disappears again. You only pay for the exact seconds they were working!

### Technical Answer:
AWS Lambda is a serverless, event-driven compute service that lets you run code without provisioning or managing servers. It automatically scales applications in response to incoming request traffic and manages all computing resources.

---

## 🧒 Simple Explanation

### The Restaurant Chef Analogy

Imagine you own a restaurant:

#### Traditional Restaurant (Normal Hosting):
- You hire chefs and pay them salary 24/7
- Chefs stand in the kitchen even when no customers
- You pay for their salary, kitchen equipment, utilities
- If 100 customers arrive, you need more chefs
- If no customers arrive, chefs still get paid

#### Lambda Restaurant (Serverless):
- You don't hire any chefs!
- When a customer orders, a chef magically appears
- The chef cooks the meal perfectly
- The chef disappears immediately after
- You only pay for the 5 minutes the chef was working
- If 100 customers order, 100 chefs appear simultaneously
- If no customers order, you pay nothing!

### Real-World Example: Instagram Photo Processing

When you upload a photo to Instagram:

1. **Traditional Way**: Instagram would need servers running 24/7 waiting for photo uploads
2. **Lambda Way**:
   - You upload a photo → Lambda function appears
   - Lambda resizes your photo → Function disappears
   - Lambda creates thumbnails → New function appears
   - Lambda sends notifications → Function disappears
   - You pay for 30 seconds of work instead of 24/7 servers!

---

## 🔬 Technical Deep Dive

### How Lambda Works Under the Hood

```
User Request → API Gateway → Lambda Service → Code Execution → Response
     ↓              ↓               ↓              ↓              ↓
  HTTP Request   Routes to     Finds or      Runs your      Returns
   to your      Lambda      Creates       Python/JS/     results to
   app        Function     Container      Node.js      user
```

### Key Concepts

#### 1. **Lambda Function** (The Code Container)
```python
# lambda_function.py
import json

def lambda_handler(event, context):
    """
    This is the entry point for Lambda
    event: Input data (HTTP request, S3 event, etc.)
    context: Runtime information (memory limit, time remaining, etc.)
    """

    # Process the event
    name = event.get('name', 'World')

    # Return response
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': f'Hello, {name}!',
            'request_id': context.aws_request_id
        })
    }
```

#### 2. **Event** (The Trigger Input)
Events can come from many sources:
```python
# API Gateway Event
{
    "resource": "/hello",
    "path": "/hello",
    "httpMethod": "POST",
    "headers": {
        "Content-Type": "application/json"
    },
    "body": "{\"name\": \"Alice\"}"
}

# S3 Event (file uploaded)
{
    "Records": [
        {
            "eventSource": "aws:s3",
            "s3": {
                "bucket": {"name": "my-bucket"},
                "object": {"key": "images/photo.jpg"}
            }
        }
    ]
}

# SQS Event (message received)
{
    "Records": [
        {
            "eventSource": "aws:sqs",
            "body": "{\"user_id\": \"123\", \"action\": \"send_email\"}"
        }
    ]
}
```

#### 3. **Context** (Runtime Information)
```python
def lambda_handler(event, context):
    print(f"Function name: {context.function_name}")
    print(f"Memory limit: {context.memory_limit_in_mb}MB")
    print(f"Time remaining: {context.get_remaining_time_in_millis()}ms")
    print(f"Request ID: {context.aws_request_id}")
    print(f"Log group: {context.log_group_name}")
    print(f"Log stream: {context.log_stream_name}")
```

#### 4. **Execution Environment**
- **Container**: Each invocation runs in an isolated container
- **Cold Start**: First invocation creates new container (slower)
- **Warm Start**: Reuses existing container (faster)
- **Concurrency**: Multiple containers can run simultaneously

### Lambda Limits and Configuration

| Resource | Default Limit | Maximum Limit |
|-----------|---------------|---------------|
| Memory | 128 MB | 10,240 MB (10 GB) |
| Execution Time | 3 seconds | 15 minutes |
| Payload Size | 6 MB | 6 MB |
| Concurrency | 1000 | Account limit |
| Temporary Storage | 512 MB | 10 GB |

### Pricing Model

Lambda charges based on:
1. **Invocations**: $0.20 per 1M requests
2. **Duration**: $0.0000166667 per GB-second

**Example Cost Calculation**:
- Function with 512MB memory
- Runs for 200ms (0.2 seconds)
- 1 million invocations per month

```
Duration cost: 0.5 GB × 0.2s × 1,000,000 × $0.0000166667 = $1.67
Invocation cost: 1,000,000 × $0.20/1,000,000 = $0.20
Total monthly cost: $1.87
```

---

## 🛠️ Setting Up AWS Lambda

### Step 1: Create AWS Account

1. Go to [https://aws.amazon.com/](https://aws.amazon.com/)
2. Click **"Create a Free Account"**
3. Fill in your information
4. Verify your email and phone number
5. Enter payment information (required, but you get free tier)

### Step 2: Access Lambda Console

1. Log into AWS Management Console
2. In the search bar, type "Lambda" and press Enter
3. Click on **Lambda** service

### Step 3: IAM Role Setup

Lambda needs permissions to access other AWS services.

#### 3.1 Go to IAM Service
1. In AWS Console, search for "IAM"
2. Click **Roles** in the left menu
3. Click **"Create role"**

#### 3.2 Create Lambda Role
1. **Trusted entity**: "AWS service"
2. **Use case**: "Lambda"
3. Click **Next**

#### 3.3 Add Permissions
Add these policies:
- **AWSLambdaBasicExecutionRole** (for CloudWatch logs)
- **AmazonS3ReadOnlyAccess** (if accessing S3)
- **AmazonDynamoDBFullAccess** (if accessing DynamoDB)

#### 3.4 Complete Role Creation
1. **Role name**: "lambda-execution-role"
2. **Description**: "Role for Lambda functions"
3. Click **"Create role"**

---

## 🔌 Creating Your First Function

### Method 1: Using AWS Console

#### Step 1: Create Function
1. In Lambda console, click **"Create function"**
2. **Function name**: "hello-world"
3. **Runtime**: "Python 3.9"
4. **Architecture**: "x86_64"
5. **Permissions**: "Use an existing role"
6. **Existing role**: "lambda-execution-role"
7. Click **"Create function"**

#### Step 2: Write Code
In the **Code source** section:
```python
import json

def lambda_handler(event, context):
    # Extract name from event, default to "World"
    name = event.get('name', 'World')

    # Create response
    response = {
        'message': f'Hello, {name}!',
        'timestamp': context.aws_request_id,
        'event_received': event
    }

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*'
        },
        'body': json.dumps(response)
    }
```

#### Step 3: Test Function
1. Click **"Test"** tab
2. **Event name**: "MyTest"
3. **Event JSON**:
```json
{
  "name": "Alice"
}
```
4. Click **"Test"**

#### Step 4: Deploy and Test
1. Click **"Deploy"** to save changes
2. Click **"Test"** again
3. You should see the response!

### Method 2: Using AWS CLI

#### Step 1: Install AWS CLI
```bash
pip install awscli
aws configure
```

#### Step 2: Create Lambda Function
```bash
aws lambda create-function \
  --function-name hello-world \
  --runtime python3.9 \
  --role arn:aws:iam::ACCOUNT_ID:role/lambda-execution-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://function.zip \
  --description "My first Lambda function"
```

#### Step 3: Update Function Code
```python
# lambda_function.py
import json

def lambda_handler(event, context):
    name = event.get('name', 'World')
    return {
        'statusCode': 200,
        'body': json.dumps({'message': f'Hello, {name}!'})
    }
```

```bash
# Package and deploy
zip function.zip lambda_function.py
aws lambda update-function-code \
  --function-name hello-world \
  --zip-file fileb://function.zip
```

### Method 3: Using AWS SAM (Recommended for This Project)

#### Step 1: Install SAM CLI
```bash
# Mac
brew install aws-sam-cli

# Windows
choco install aws-sam-cli

# Linux
pip install aws-sam-cli
```

#### Step 2: Create SAM Template
```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: 'Hello World Lambda Function'

Resources:
  HelloWorldFunction:
    Type: AWS::Serverless::Function
    Properties:
      FunctionName: hello-world
      Runtime: python3.9
      Handler: lambda_function.lambda_handler
      CodeUri: .
      Description: Hello World function
      MemorySize: 128
      Timeout: 30
      Events:
        HelloWorldApi:
          Type: HttpApi
          Properties:
            Path: /hello
            Method: get
```

#### Step 3: Create Function Code
```python
# lambda_function.py
import json

def lambda_handler(event, context):
    name = event.get('queryStringParameters', {}).get('name', 'World')

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json'
        },
        'body': json.dumps({
            'message': f'Hello, {name}!',
            'request_id': context.aws_request_id
        })
    }
```

#### Step 4: Deploy
```bash
sam build
sam deploy --guided
```

---

## 🐍 Django on Lambda

### Why Run Django on Lambda?

**Benefits:**
- **No server management**
- **Auto-scaling** based on traffic
- **Pay-per-use** pricing
- **Built-in monitoring** and logging
- **Easy deployment** with SAM

**Challenges:**
- **Cold starts** (first request is slower)
- **File system limitations** (read-only except /tmp)
- **Database connections** (need connection pooling)
- **Session management** (external storage required)

### Django Lambda Architecture

```
API Gateway → Lambda Function → Django WSGI Application
                   ↓
                Mangum Adapter
                   ↓
              Django Request/Response
                   ↓
             MongoDB/Other Services
```

### Setting Up Django for Lambda

#### Step 1: Install Dependencies
```bash
pip install django djangorestframework mangum mongoengine
```

#### Step 2: Lambda Handler
```python
# lambda_handler.py
import os
import sys
from mangum import Mangum
from django.core.wsgi import get_wsgi_application

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.lambda')

# Get Django WSGI application
django_app = get_wsgi_application()

# Create Mangum handler
handler = Mangum(django_app)

def lambda_handler(event, context):
    """AWS Lambda handler function"""
    try:
        return handler(event, context)
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': str({
                'error': 'Internal Server Error',
                'message': str(e)
            })
        }
```

#### Step 3: Django Lambda Settings
```python
# config/settings/lambda.py
from .base import *

# Lambda-specific settings
DEBUG = False
ALLOWED_HOSTS = ['*']

# Database configuration
import os
from django.conf import settings

# MongoDB connection for Lambda
MONGODB_SETTINGS = {
    'name': os.environ.get('MONGODB_NAME', 'aws_fullstack'),
    'host': os.environ.get('MONGODB_URI'),
    'connect': True,
    'connectTimeoutMS': 30000,
    'socketTimeoutMS': None,
    'retryWrites': True,
    'w': 'majority',
}

# Redis configuration for Lambda
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://localhost:6379/0'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'CONNECTION_POOL_KWARGS': {
                'max_connections': 20,
                'retry_on_timeout': True,
                'socket_connect_timeout': 5,
                'socket_timeout': 5,
            }
        },
        'KEY_PREFIX': 'aws_fullstack_lambda',
        'TIMEOUT': 300,
    }
}

# Session storage
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Logging for Lambda
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'lambda': {
            'format': '{"level": "%(levelname)s", "time": "%(asctime)s", "message": "%(message)s"}',
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'lambda',
            'level': 'INFO',
        },
    },
    'root': {
        'handlers': ['console'],
        'level': 'INFO',
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

#### Step 4: SAM Template for Django
```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: 'Django Application on AWS Lambda'

Globals:
  Function:
    Timeout: 30
    Runtime: python3.9
    MemorySize: 512
    Environment:
      Variables:
        DJANGO_SETTINGS_MODULE: config.settings.lambda
        SECRET_NAME: !Ref SecretsName
        MONGODB_URI: !Sub "{{resolve:secretsmanager:${SecretName}.SecretString:mongodb_uri}}"
        REDIS_URL: !Sub "redis://${RedisCluster.RedisEndpoint.Address}:${RedisCluster.RedisEndpoint.Port}/0"

Resources:
  # Lambda Function
  DjangoFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: .
      Handler: lambda_handler.lambda_handler
      Layers:
        - !Ref DjangoLayer
      Policies:
        - Version: '2012-10-17'
          Statement:
            - Effect: Allow
              Action:
                - secretsmanager:GetSecretValue
              Resource: !Sub "arn:aws:secretsmanager:${AWS::Region}:${AWS::AccountId}:secret:${SecretName}*"
            - Effect: Allow
              Action:
                - logs:CreateLogGroup
                - logs:CreateLogStream
                - logs:PutLogEvents
              Resource: !Sub "arn:aws:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/${AWS::StackName}-DjangoFunction:*"
      Events:
        Api:
          Type: HttpApi
          Properties:
            Path: /{proxy+}
            Method: ANY
      Tracing: Active

  # Lambda Layer for Django dependencies
  DjangoLayer:
    Type: AWS::Serverless::LayerVersion
    Properties:
      LayerName: django-dependencies
      Description: Dependencies for Django application
      ContentUri: layers/
      CompatibleRuntimes:
        - python3.9
      RetentionPolicy: Retain

  # API Gateway
  HttpApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      CorsConfiguration:
        AllowOrigins:
          - "*"
        AllowHeaders:
          - "*"
        AllowMethods:
          - "*"

Outputs:
  ApiUrl:
    Description: "API Gateway endpoint URL"
    Value: !Sub "https://${HttpApi}.execute-api.${AWS::Region}.amazonaws.com/"
```

---

## 🚀 Advanced Lambda Features

### 1. Environment Variables

```python
import os

def lambda_handler(event, context):
    # Access environment variables
    db_host = os.environ.get('DB_HOST')
    api_key = os.environ.get('API_KEY')
    debug_mode = os.environ.get('DEBUG', 'false').lower() == 'true'

    return {
        'statusCode': 200,
        'body': json.dumps({
            'db_host': db_host,
            'debug_mode': debug_mode
        })
    }
```

### 2. Lambda Layers

Create a layer for shared dependencies:
```bash
# Create layer directory structure
mkdir -p layer/python

# Install dependencies to layer
pip install requests pandas numpy -t layer/python

# Zip the layer
cd layer
zip -r ../layer.zip .
cd ..

# Deploy layer
aws lambda publish-layer-version \
  --layer-name my-dependencies \
  --zip-file fileb://layer.zip \
  --compatible-runtimes python3.9
```

### 3. Error Handling and Retries

```python
import json
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    try:
        # Your main logic here
        result = process_data(event)

        return {
            'statusCode': 200,
            'body': json.dumps(result)
        }

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return {
            'statusCode': 400,
            'body': json.dumps({'error': str(e)})
        }

    except ClientError as e:
        logger.error(f"AWS service error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': 'Service temporarily unavailable'})
        }

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise  # Let Lambda handle retries

def process_data(event):
    """Process the incoming event"""
    # Validate input
    if not event.get('data'):
        raise ValueError("Missing 'data' field")

    # Process the data
    return {'status': 'processed', 'data': event['data']}
```

### 4. Async Processing with SQS

```python
import json
import boto3

sqs = boto3.client('sqs')

def lambda_handler(event, context):
    """
    Main Lambda function that queues work for async processing
    """
    try:
        # Queue the work
        message = {
            'task': 'process_data',
            'data': event,
            'timestamp': context.aws_request_id
        }

        response = sqs.send_message(
            QueueUrl=os.environ.get('SQS_QUEUE_URL'),
            MessageBody=json.dumps(message)
        )

        return {
            'statusCode': 202,
            'body': json.dumps({
                'message': 'Task queued for processing',
                'message_id': response['MessageId']
            })
        }

    except Exception as e:
        logger.error(f"Failed to queue task: {e}")
        raise

def process_sqs_messages(event, context):
    """
    Separate Lambda function that processes queued messages
    """
    for record in event['Records']:
        try:
            message = json.loads(record['body'])
            process_single_message(message)

            # Delete message from queue
            sqs.delete_message(
                QueueUrl=os.environ.get('SQS_QUEUE_URL'),
                ReceiptHandle=record['receiptHandle']
            )

        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            # Message will be retried based on queue configuration

def process_single_message(message):
    """Process a single queued message"""
    task_type = message.get('task')
    data = message.get('data')

    if task_type == 'process_data':
        # Do the actual processing
        logger.info(f"Processing data: {data}")
        # ... processing logic here
```

### 5. Database Connection Pooling

```python
import pymongo
import os

# Global connection pool (reused across invocations)
mongo_client = None

def get_mongo_client():
    """Get or create MongoDB client"""
    global mongo_client

    if not mongo_client:
        mongo_uri = os.environ.get('MONGODB_URI')
        mongo_client = pymongo.MongoClient(
            mongo_uri,
            maxPoolSize=10,  # Maximum connections
            retryWrites=True,
            w="majority"
        )

    return mongo_client

def lambda_handler(event, context):
    """Lambda handler with database connection pooling"""
    try:
        # Get database client
        client = get_mongo_client()
        db = client[os.environ.get('DB_NAME')]

        # Perform database operations
        collection = db['users']
        result = collection.insert_one(event)

        return {
            'statusCode': 201,
            'body': json.dumps({
                'inserted_id': str(result.inserted_id)
            })
        }

    except Exception as e:
        logger.error(f"Database error: {e}")
        raise

# Cleanup function (optional)
def cleanup_handler(event, context):
    """Called when Lambda is about to be shut down"""
    global mongo_client
    if mongo_client:
        mongo_client.close()
        mongo_client = None
```

---

## 📋 Best Practices

### 1. Performance Optimization

#### Cold Start Mitigation
```python
# Initialize expensive resources outside handler
import json
import boto3

# Global variables (reused across invocations)
s3_client = boto3.client('s3')
dynamodb_client = boto3.client('dynamodb')

def lambda_handler(event, context):
    # Fast execution
    bucket = event['bucket']
    key = event['key']

    # Use pre-initialized clients
    obj = s3_client.get_object(Bucket=bucket, Key=key)

    return {
        'statusCode': 200,
        'body': obj['Body'].read().decode('utf-8')
    }
```

#### Memory Configuration
```python
# Monitor memory usage
import psutil
import os

def check_memory_usage():
    """Log memory usage for optimization"""
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    memory_mb = memory_info.rss / 1024 / 1024

    print(f"Memory usage: {memory_mb:.2f} MB")

    # Alert if using too much memory
    if memory_mb > 100:  # 100MB threshold
        print("WARNING: High memory usage detected!")
```

### 2. Security Best Practices

#### IAM Role Principle of Least Privilege
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::my-bucket/*"
    }
  ]
}
```

#### Environment Variable Encryption
```python
import boto3
import os
import json

def get_secret(secret_name):
    """Retrieve secret from AWS Secrets Manager"""
    client = boto3.client('secretsmanager')

    try:
        response = client.get_secret_value(SecretId=secret_name)
        secret = json.loads(response['SecretString'])
        return secret
    except Exception as e:
        print(f"Error retrieving secret: {e}")
        return None

# Use in Lambda handler
def lambda_handler(event, context):
    db_password = get_secret('my-db-secret').get('password')
    # Use password to connect to database
```

### 3. Monitoring and Logging

#### Structured Logging
```python
import json
import logging
from datetime import datetime

# Configure structured logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    # Structured log entry
    log_data = {
        'timestamp': datetime.utcnow().isoformat(),
        'request_id': context.aws_request_id,
        'function_name': context.function_name,
        'memory_limit': context.memory_limit_in_mb,
        'event': event
    }

    logger.info(json.dumps(log_data))

    try:
        result = process_event(event)

        # Success log
        logger.info(json.dumps({
            **log_data,
            'status': 'success',
            'result': result
        }))

        return result

    except Exception as e:
        # Error log
        logger.error(json.dumps({
            **log_data,
            'status': 'error',
            'error': str(e),
            'error_type': type(e).__name__
        }))

        raise
```

#### Custom Metrics
```python
import boto3
import json

cloudwatch = boto3.client('cloudwatch')

def publish_metric(metric_name, value, unit='Count'):
    """Publish custom metric to CloudWatch"""
    try:
        cloudwatch.put_metric_data(
            Namespace='MyApp',
            MetricData=[
                {
                    'MetricName': metric_name,
                    'Value': value,
                    'Unit': unit,
                    'Timestamp': datetime.utcnow()
                }
            ]
        )
    except Exception as e:
        print(f"Failed to publish metric: {e}")

def lambda_handler(event, context):
    start_time = datetime.utcnow()

    try:
        result = process_event(event)

        # Publish success metric
        publish_metric('ProcessingSuccess', 1)

        # Publish processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds()
        publish_metric('ProcessingTime', processing_time, 'Seconds')

        return result

    except Exception as e:
        # Publish error metric
        publish_metric('ProcessingError', 1)
        raise
```

---

## 🌟 Real-World Examples

### 1. Image Processing Service

```python
import boto3
import os
from PIL import Image
import io

s3 = boto3.client('s3')

def lambda_handler(event, context):
    """Process uploaded images: resize, add watermark, optimize"""

    for record in event['Records']:
        # Get S3 event details
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']

        # Download image
        response = s3.get_object(Bucket=bucket, Key=key)
        image_data = response['Body'].read()

        # Process image
        processed_images = process_image(image_data)

        # Save processed images
        for size, data in processed_images.items():
            output_key = f"processed/{size}/{key}"
            s3.put_object(
                Bucket=bucket,
                Key=output_key,
                Body=data,
                ContentType='image/jpeg'
            )

def process_image(image_data):
    """Create multiple sizes of the image"""
    img = Image.open(io.BytesIO(image_data))

    # Convert to RGB if necessary
    if img.mode != 'RGB':
        img = img.convert('RGB')

    processed = {}

    # Create thumbnails
    sizes = {
        'thumbnail': (150, 150),
        'medium': (500, 500),
        'large': (1000, 1000)
    }

    for size_name, size in sizes.items():
        resized_img = img.copy()
        resized_img.thumbnail(size, Image.Resampling.LANCZOS)

        # Save to bytes
        img_bytes = io.BytesIO()
        resized_img.save(img_bytes, format='JPEG', quality=85)
        processed[size_name] = img_bytes.getvalue()

    return processed
```

### 2. API Backend Service

```python
import json
import os
import jwt
import bcrypt
from datetime import datetime, timedelta

# Database connection (reuse across invocations)
db_connection = None

def get_db_connection():
    """Get database connection"""
    global db_connection
    if not db_connection:
        # Initialize database connection
        db_connection = connect_to_database()
    return db_connection

def lambda_handler(event, context):
    """API Gateway proxy integration"""

    # Parse HTTP request
    http_method = event['httpMethod']
    path = event['path']
    headers = event['headers']
    body = event.get('body', '{}')

    try:
        # Route based on path and method
        if path == '/api/auth/login' and http_method == 'POST':
            return handle_login(json.loads(body))
        elif path == '/api/auth/register' and http_method == 'POST':
            return handle_register(json.loads(body))
        elif path == '/api/users/profile' and http_method == 'GET':
            return handle_profile(headers)
        else:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'Not found'})
            }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def handle_login(data):
    """Handle user login"""
    db = get_db_connection()

    # Find user
    user = db.users.find_one({'email': data['email']})
    if not user:
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid credentials'})
        }

    # Verify password
    if not bcrypt.checkpw(data['password'].encode(), user['password']):
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid credentials'})
        }

    # Generate JWT token
    token = jwt.encode({
        'user_id': str(user['_id']),
        'exp': datetime.utcnow() + timedelta(hours=24)
    }, os.environ.get('JWT_SECRET'))

    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'application/json',
            'Set-Cookie': f'token={token}; HttpOnly; Secure; SameSite=Strict'
        },
        'body': json.dumps({
            'token': token,
            'user': {
                'id': str(user['_id']),
                'email': user['email'],
                'name': user['name']
            }
        })
    }
```

### 3. Data Processing Pipeline

```python
import json
import boto3
import pandas as pd
from io import StringIO

s3 = boto3.client('s3')
sqs = boto3.client('sqs')

def lambda_handler(event, context):
    """Process CSV files and send results to queue"""

    for record in event['Records']:
        # Get file details
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']

        # Download and process file
        try:
            # Read CSV from S3
            response = s3.get_object(Bucket=bucket, Key=key)
            csv_data = response['Body'].read().decode('utf-8')

            # Process with pandas
            df = pd.read_csv(StringIO(csv_data))

            # Data transformation
            processed_data = transform_data(df)

            # Split into chunks for parallel processing
            chunks = [processed_data[i:i+1000] for i in range(0, len(processed_data), 1000)]

            # Send each chunk to SQS for processing
            for i, chunk in enumerate(chunks):
                message = {
                    'chunk_id': i,
                    'total_chunks': len(chunks),
                    'data': chunk.to_dict('records'),
                    'source_file': key,
                    'timestamp': datetime.utcnow().isoformat()
                }

                sqs.send_message(
                    QueueUrl=os.environ.get('PROCESSING_QUEUE'),
                    MessageBody=json.dumps(message)
                )

            # Move processed file to archive
            archive_key = f"archive/{datetime.utcnow().strftime('%Y/%m/%d')}/{key}"
            s3.copy_object(
                CopySource={'Bucket': bucket, 'Key': key},
                Bucket=bucket,
                Key=archive_key
            )
            s3.delete_object(Bucket=bucket, Key=key)

        except Exception as e:
            print(f"Error processing file {key}: {e}")
            # Move to error folder
            error_key = f"error/{key}"
            s3.copy_object(
                CopySource={'Bucket': bucket, 'Key': key},
                Bucket=bucket,
                Key=error_key
            )
            s3.delete_object(Bucket=bucket, Key=key)

def transform_data(df):
    """Transform the data according to business rules"""

    # Remove duplicates
    df = df.drop_duplicates()

    # Handle missing values
    df = df.fillna({
        'name': 'Unknown',
        'email': 'unknown@example.com',
        'age': df['age'].median()
    })

    # Convert data types
    df['age'] = df['age'].astype(int)
    df['registration_date'] = pd.to_datetime(df['registration_date'])

    # Add computed columns
    df['age_group'] = pd.cut(df['age'],
                           bins=[0, 18, 30, 50, 100],
                           labels=['Child', 'Young Adult', 'Adult', 'Senior'])

    # Filter data
    df = df[df['age'] >= 18]  # Only adults

    return df.reset_index(drop=True)
```

---

## 🎯 Summary

### What You Learned:

1. **Lambda Basics**: Serverless compute service
2. **Event-Driven Architecture**: Trigger functions from various sources
3. **Django on Lambda**: Running web applications serverless
4. **Advanced Features**: Layers, error handling, connection pooling
5. **Best Practices**: Security, monitoring, optimization

### Key Benefits of Lambda:

- **Cost Effective**: Pay only for what you use
- **Auto-Scaling**: Handles any traffic automatically
- **No Server Management**: Focus on code, not infrastructure
- **High Availability**: Built-in redundancy and fault tolerance
- **Integration**: Works seamlessly with AWS services

### When to Use Lambda:

✅ **Great for:**
- API backends
- Data processing
- File processing
- Scheduled tasks
- Event-driven workflows

❌ **Not ideal for:**
- Long-running processes (>15 minutes)
- Stateful applications
- High-performance computing
- Applications requiring custom OS-level configurations

### Next Steps:

1. **Practice**: Build your own Lambda functions
2. **Experiment**: Try different event sources
3. **Monitor**: Set up CloudWatch alarms
4. **Optimize**: Improve cold start times and memory usage

---

**🎉 Congratulations! You now understand AWS Lambda from beginner to advanced level!**

*Next Tutorial: [03_API_GATEWAY_TUTORIAL.md](./03_API_GATEWAY_TUTORIAL.md)*