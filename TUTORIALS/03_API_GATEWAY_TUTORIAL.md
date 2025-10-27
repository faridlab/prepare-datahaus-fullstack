# 🚪 AWS API Gateway Complete Tutorial

*From "What's an API Gateway?" to "Building Production APIs"*

---

## 📚 Table of Contents

1. [What is API Gateway?](#what-is-api-gateway)
2. [Simple Explanation](#simple-explanation)
3. [Technical Deep Dive](#technical-deep-dive)
4. [Setting Up API Gateway](#setting-up-api-gateway)
5. [API Gateway with Lambda](#api-gateway-with-lambda)
6. [Advanced API Gateway Features](#advanced-api-gateway-features)
7. [Security and Authentication](#security-and-authentication)
8. [Best Practices](#best-practices)
9. [Real-World Examples](#real-world-examples)

---

## 🎯 What is API Gateway?

### Simple Answer:
API Gateway is like a **smart receptionist** for your application. It greets everyone at the front door, checks their ID, directs them to the right room, handles all the paperwork, and makes sure everything runs smoothly.

### Technical Answer:
Amazon API Gateway is a fully managed service that makes it easy for developers to create, publish, maintain, monitor, and secure APIs at any scale. It acts as a front door for applications to access data, business logic, or functionality from your backend services.

---

## 🧒 Simple Explanation

### The Apartment Building Analogy

Imagine an apartment building with hundreds of apartments (your backend services):

#### Without a Receptionist (No API Gateway):
- Visitors wander around looking for the right apartment
- Anyone can enter any apartment
- No record of who comes and goes
- Security is a nightmare
- No help for visitors who are lost

#### With a Receptionist (API Gateway):
- **Greets everyone** at the front door
- **Checks identification** before letting anyone in
- **Directs visitors** to the right apartment
- **Keeps a log** of all visitors
- **Handles special requests** (like wheelchair access)
- **Provides information** about building services
- **Manages crowds** during busy times

### Real-World Example: E-commerce Website

When you shop on Amazon:
1. You visit `amazon.com` (API Gateway)
2. API Gateway checks if you're logged in (authentication)
3. You search for "laptop" (API Gateway routes to search service)
4. You view product details (API Gateway routes to product service)
5. You add to cart (API Gateway routes to cart service)
6. You checkout (API Gateway routes to payment service)

All these requests go through the **same front door** (API Gateway) which handles security, routing, and monitoring!

---

## 🔬 Technical Deep Dive

### API Gateway Architecture

```
Client Request → API Gateway → Lambda/EC2/Other Services → Response
     ↓              ↓               ↓                      ↓
  HTTP/HTTPS    Routes to      Backend          Response flows
  Request       Backend        Services         back through
   (JSON/XML)    Service        (Lambda,         API Gateway
                  (Based on       EC2, etc.)        with proper
                   Path, Method)                     formatting)
```

### Key Concepts

#### 1. **API Types**

##### REST API (Traditional)
```
GET    /users          - Get all users
GET    /users/{id}     - Get specific user
POST   /users          - Create new user
PUT    /users/{id}     - Update user
DELETE /users/{id}     - Delete user
```

##### HTTP API (Modern, Simpler)
```
Better performance, lower cost
Simplified features
Perfect for Lambda integrations
```

##### WebSocket API (Real-time)
```
ws://api.example.com/chat
Real-time bidirectional communication
Perfect for chat, notifications, live updates
```

#### 2. **Resources and Methods**

```yaml
# Resource hierarchy
/
├── users
│   ├── GET    - List all users
│   ├── POST   - Create user
│   └── {user_id}
│       ├── GET    - Get user details
│       ├── PUT    - Update user
│       └── DELETE - Delete user
├── products
│   ├── GET    - List products
│   └── {product_id}
└── orders
    ├── GET    - List orders
    └── POST   - Create order
```

#### 3. **Integration Types**

##### Lambda Integration (Most Common)
```yaml
# Direct integration with AWS Lambda
Type: AWS_PROXY
Connection Type: LAMBDA_PROXY
```

##### HTTP Integration
```yaml
# Integration with any HTTP endpoint
Type: HTTP
Connection Type: HTTP
Endpoint URL: https://api.backend.com/users
```

##### Mock Integration
```yaml
# Returns predefined responses for testing
Type: MOCK
```

#### 4. **Request/Response Transformations**

##### Request Mapping Template
```javascript
// Transform incoming request before sending to Lambda
{
  "httpMethod": "$context.httpMethod",
  "path": "$context.path",
  "headers": {
    #foreach($header in $input.params().header)
    "$header.name": "$header.value"
    #end
  },
  "queryStringParameters": {
    #foreach($param in $input.params().querystring)
    "$param.name": "$param.value"
    #end
  },
  "body": "$input.body",
  "user": "$context.authorizer.claims.sub"
}
```

##### Response Mapping Template
```javascript
// Transform Lambda response before sending to client
#set($root = $input.path('$'))
{
  "isBase64Encoded": false,
  "statusCode": $root.statusCode,
  "headers": {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*"
  },
  "multiValueHeaders": {},
  "body": $root.body
}
```

---

## 🛠️ Setting Up API Gateway

### Step 1: Create API

#### Using AWS Console

1. Go to AWS Management Console
2. Search for "API Gateway" and click it
3. Click **"Create API"**
4. Choose API type:
   - **HTTP API** (Recommended for Lambda)
   - **REST API** (More features, more complex)
   - **WebSocket API** (Real-time communication)

#### Step 2: Configure API

##### For HTTP API (Recommended):
1. **API name**: "my-api"
2. **Protocol**: HTTP
3. **CORS**: Enable CORS if needed
4. Click **"Next"**

##### For REST API:
1. **API name**: "my-api"
2. **Protocol**: REST
3. **New API**: (Choose regional or edge optimized)
4. Click **"Create API"**

### Step 3: Create Routes

#### HTTP API Routes:
1. Go to **"Routes"** in left menu
2. Click **"Create"**
3. **Method**: GET
4. **Path**: /users
5. **Integration type**: Lambda
6. Select your Lambda function
7. Click **"Create"**

#### REST API Resources:
1. Go to **"Resources"** in left menu
2. Click **"Create Resource"**
3. **Resource name**: "users"
4. **Resource path**: /users
5. Click **"Create Resource"**

### Step 4: Create Methods

1. Select the resource (/users)
2. Click **"Create Method"**
3. **Method type**: GET
4. **Integration type**: Lambda Function
5. **Lambda function**: Select your function
6. Click **"Create Method"**

### Step 5. Deploy API

1. Go to **"Stages"** in left menu
2. Click **"Create stage"**
3. **Stage name**: "prod"
4. **Description**: "Production stage"
5. Click **"Create"**
6. Your API is now live!

---

## 🔌 API Gateway with Lambda

### Complete Integration Example

#### Step 1: Create Lambda Function

```python
# lambda_function.py
import json
import os
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ.get('USERS_TABLE'))

def lambda_handler(event, context):
    """
    Lambda handler for API Gateway
    Event contains HTTP request details from API Gateway
    """
    try:
        # Extract HTTP method and path
        http_method = event['httpMethod']
        path = event['path']
        path_parameters = event.get('pathParameters', {})
        query_parameters = event.get('queryStringParameters', {})
        headers = event.get('headers', {})
        body = event.get('body', '{}')

        # Route based on path and method
        if path == '/users' and http_method == 'GET':
            return handle_get_users(query_parameters)
        elif path == '/users' and http_method == 'POST':
            return handle_create_user(json.loads(body))
        elif path.startswith('/users/') and http_method == 'GET':
            user_id = path_parameters.get('userId')
            return handle_get_user(user_id)
        elif path.startswith('/users/') and http_method == 'PUT':
            user_id = path_parameters.get('userId')
            return handle_update_user(user_id, json.loads(body))
        elif path.startswith('/users/') and http_method == 'DELETE':
            user_id = path_parameters.get('userId')
            return handle_delete_user(user_id)
        else:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'Not found'})
            }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Internal server error',
                'message': str(e)
            })
        }

def handle_get_users(query_params):
    """Handle GET /users - List all users"""
    try:
        # Get pagination parameters
        limit = int(query_parameters.get('limit', 10))
        last_evaluated_key = query_parameters.get('startKey')

        # Build scan parameters
        scan_kwargs = {
            'Limit': limit
        }
        if last_evaluated_key:
            scan_kwargs['ExclusiveStartKey'] = {
                'user_id': last_evaluated_key
            }

        # Scan DynamoDB table
        response = table.scan(**scan_kwargs)

        users = response.get('Items', [])
        last_key = response.get('LastEvaluatedKey')

        # Format response
        result = {
            'users': users,
            'count': len(users)
        }

        if last_key:
            result['nextToken'] = last_key['user_id']

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(result)
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def handle_create_user(user_data):
    """Handle POST /users - Create new user"""
    try:
        # Validate required fields
        required_fields = ['email', 'name']
        for field in required_fields:
            if field not in user_data:
                return {
                    'statusCode': 400,
                    'body': json.dumps({
                        'error': f'Missing required field: {field}'
                    })
                }

        # Check if user already exists
        existing_user = table.get_item(
            Key={'user_id': user_data['email']}
        )

        if 'Item' in existing_user:
            return {
                'statusCode': 409,
                'body': json.dumps({
                    'error': 'User already exists'
                })
            }

        # Create user item
        user_item = {
            'user_id': user_data['email'],  # Using email as primary key
            'email': user_data['email'],
            'name': user_data['name'],
            'age': user_data.get('age'),
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'status': 'active'
        }

        # Save to DynamoDB
        table.put_item(Item=user_item)

        # Remove timestamp from response
        response_data = user_item.copy()
        del response_data['created_at']
        del response_data['updated_at']

        return {
            'statusCode': 201,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Location': f'/users/{user_data["email"]}'
            },
            'body': json.dumps({
                'message': 'User created successfully',
                'user': response_data
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def handle_get_user(user_id):
    """Handle GET /users/{id} - Get specific user"""
    try:
        if not user_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'User ID is required'})
            }

        # Get user from DynamoDB
        response = table.get_item(
            Key={'user_id': user_id}
        )

        if 'Item' not in response:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'User not found'})
            }

        user = response['Item']

        # Remove sensitive fields
        del user['created_at']
        del user['updated_at']

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(user)
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def handle_update_user(user_id, update_data):
    """Handle PUT /users/{id} - Update user"""
    try:
        if not user_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'User ID is required'})
            }

        # Check if user exists
        existing_user = table.get_item(
            Key={'user_id': user_id}
        )

        if 'Item' not in existing_user:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': 'User not found'})
            }

        # Prepare update expression
        update_expression = "SET "
        expression_attribute_names = {}
        expression_attribute_values = {}

        for key, value in update_data.items():
            if key != 'user_id':  # Don't update primary key
                update_expression += f"#{key} = :{key}, "
                expression_attribute_names[f"#{key}"] = key
                expression_attribute_values[f":{key}"] = value

        update_expression = update_expression.rstrip(", ")  # Remove trailing comma
        update_expression += ", updated_at = :updated"
        expression_attribute_values[":updated"] = datetime.utcnow().isoformat()

        # Update user
        table.update_item(
            Key={'user_id': user_id},
            UpdateExpression=update_expression,
            ExpressionAttributeNames=expression_attribute_names,
            ExpressionAttributeValues=expression_attribute_values
        )

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'message': 'User updated successfully',
                'user_id': user_id
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def handle_delete_user(user_id):
    """Handle DELETE /users/{id} - Delete user"""
    try:
        if not user_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'User ID is required'})
            }

        # Delete user
        table.delete_item(
            Key={'user_id': user_id}
        )

        return {
            'statusCode': 204,
            'headers': {
                'Access-Control-Allow-Origin': '*'
            },
            'body': ''
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

#### Step 2: Create API Gateway Using SAM

```yaml
# template.yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31
Description: 'API Gateway with Lambda Integration'

Globals:
  Function:
    Timeout: 30
    Runtime: python3.9
    MemorySize: 512
    Environment:
      Variables:
        USERS_TABLE: !Ref UsersTable

Resources:
  # DynamoDB Table
  UsersTable:
    Type: AWS::DynamoDB::Table
    Properties:
      TableName: users
      AttributeDefinitions:
        - AttributeName: user_id
          AttributeType: S
      KeySchema:
        - AttributeName: user_id
          KeyType: HASH
      BillingMode: PAY_PER_REQUEST
      StreamSpecification:
        StreamViewType: NEW_AND_OLD_IMAGES

  # Lambda Function
  UsersFunction:
    Type: AWS::Serverless::Function
    Properties:
      FunctionName: users-api-handler
      Handler: lambda_function.lambda_handler
      CodeUri: .
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref UsersTable
      Events:
        UsersApi:
          Type: HttpApi
          Properties:
            Path: /users
            Method: any
        UserApi:
          Type: HttpApi
          Properties:
            Path: /users/{proxy+}
            Method: any

  # API Gateway
  UsersApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      CorsConfiguration:
        AllowOrigins:
          - "*"
        AllowHeaders:
          - "*"
        AllowMethods:
          - "*"
      Auth:
        DefaultAuthorizer: JwtAuthorizer
        Authorizers:
          JwtAuthorizer:
            Identity:
              Headers:
                - Authorization
              ReauthorizeEvery: 300
              JwtConfiguration:
                Audience:
                  - !Ref CognitoUserPoolClient
                Issuer: !Sub "https://cognito-idp.${AWS::Region}.amazonaws.com/${CognitoUserPool}"

Outputs:
  ApiUrl:
    Description: "API Gateway endpoint URL"
    Value: !Sub "https://${UsersApi}.execute-api.${AWS::Region}.amazonaws.com/"

  UsersTable:
    Description: "Users DynamoDB table name"
    Value: !Ref UsersTable
```

#### Step 3: Deploy the API

```bash
# Build and deploy
sam build
sam deploy --guided

# Test the API
curl https://your-api-url.execute-api.us-east-1.amazonaws.com/users
```

---

## 🚀 Advanced API Gateway Features

### 1. Custom Domain Names

#### Using AWS Console
1. Go to API Gateway → Custom Domain Names
2. Click **"Create"**
3. **Domain name**: api.yourdomain.com
4. **Certificate**: Select or upload SSL certificate
5. **Endpoint type**: Regional
6. Click **"Create domain name"**

#### Using SAM
```yaml
# template.yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      Domain:
        DomainName: api.yourdomain.com
        CertificateArn: !Ref CertificateArn
        Route53:
          HostedZoneId: !Ref HostedZoneId
```

### 2. Request Validation

```yaml
# template.yaml
Resources:
  MyApi:
    Type: AWS::Serverless::Api
    Properties:
      DefinitionBody:
        swagger: "2.0"
        info:
          title: "My API"
          version: "1.0"
        paths:
          /users:
            post:
              x-amazon-apigateway-request-validator: "Validate body"
              parameters:
                - in: body
                  name: RequestBody
                  required: true
                  schema:
                    $ref: "#/definitions/User"
              responses:
                201:
                  description: "User created"
        definitions:
          User:
            type: object
            required:
              - email
              - name
            properties:
              email:
                type: string
                format: email
              name:
                type: string
                minLength: 1
                maxLength: 100
              age:
                type: integer
                minimum: 0
                maximum: 150
```

### 3. Usage Plans and API Keys

```yaml
# template.yaml
Resources:
  # Usage Plan
  MyUsagePlan:
    Type: AWS::ApiGateway::UsagePlan
    Properties:
      Name: "My Usage Plan"
      Description: "Usage plan for my API"
      Quota:
        Limit: 10000
        Period: MONTH
      Throttle:
        RateLimit: 100
        BurstLimit: 200

  # API Key
  MyApiKey:
    Type: AWS::ApiGateway::ApiKey
    Properties:
      Name: "My API Key"
      Description: "API key for my application"
      Enabled: true

  # Usage Plan Key
  MyUsagePlanKey:
    Type: AWS::ApiGateway::UsagePlanKey
    Properties:
      KeyId: !Ref MyApiKey
      KeyType: API_KEY
      UsagePlanId: !Ref MyUsagePlan
```

### 4. Stage Variables

```yaml
# template.yaml
Resources:
  MyApi:
    Type: AWS::Serverless::Api
    Properties:
      StageName: prod
      Variables:
        DATABASE_URL: !Ref DatabaseUrl
        REDIS_URL: !Ref RedisUrl
        DEBUG: "false"
```

### 5. Mapping Templates

#### Request Mapping Template
```yaml
Resources:
  MyMethod:
    Type: AWS::ApiGateway::Method
    Properties:
      Integration:
        Type: AWS
        IntegrationHttpMethod: POST
        Uri: !Sub "arn:aws:apigateway:${AWS::Region}:lambda:path/2015-03-31/functions/${MyLambdaFunction.Arn}/invocations"
        RequestTemplates:
          application/json: |
            #set($inputRoot = $input.path('$'))
            {
              "httpMethod": "$context.httpMethod",
              "path": "$context.path",
              "headers": {
                #foreach($header in $inputRoot.params().header)
                "$header.name": "$header.value"
                #end
              },
              "queryStringParameters": {
                #foreach($param in $inputRoot.params().querystring)
                "$param.name": "$param.value"
                #end
              },
              "body": $input.body,
              "requestContext": {
                "requestId": "$context.requestId",
                "stage": "$context.stage",
                "domainName": "$context.domainName",
                "httpMethod": "$context.httpMethod",
                "apiId": "$context.apiId",
                "requestTime": "$context.requestTime",
                "requestTimeEpoch": $context.requestTimeEpoch,
                "identity": {
                  "cognitoIdentityPoolId": "$context.identity.cognitoIdentityPoolId",
                  "accountId": "$context.identity.accountId",
                  "cognitoIdentityId": "$context.identity.cognitoIdentityId",
                  "caller": "$context.identity.caller",
                  "sourceIp": "$context.identity.sourceIp",
                  "principalOrgId": "$context.identity.principalOrgId",
                  "accessKey": "$context.identity.accessKey",
                  "cognitoAuthenticationType": "$context.identity.cognitoAuthenticationType",
                  "cognitoAuthenticationProvider": "$context.identity.cognitoAuthenticationProvider",
                  "userArn": "$context.identity.userArn",
                  "user": "$context.identity.user",
                  "userAgent": "$context.identity.userAgent",
                  "userAmr": "$context.identity.userAmr"
                },
                "resourcePath": "$context.resourcePath",
                "httpMethod": "$context.httpMethod",
                "apiId": "$context.apiId",
                "protocol": "$context.protocol",
                "requestTime": "$context.requestTime",
                "requestTimeEpoch": $context.requestTimeEpoch
              }
            }
```

#### Response Mapping Template
```yaml
Resources:
  MyMethod:
    Type: AWS::ApiGateway::Method
    Properties:
      Integration:
        Type: AWS
        IntegrationResponses:
          - StatusCode: 200
            ResponseParameters:
              method.response.header.Content-Type: "'application/json'"
              method.response.header.Access-Control-Allow-Origin: "'*'"
            ResponseTemplates:
              application/json: |
                #set($root = $input.path('$'))
                {
                  "isBase64Encoded": false,
                  "statusCode": $root.statusCode,
                  "headers": {
                    "Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "*"
                  },
                  "multiValueHeaders": {},
                  "body": $root.body
                }
```

---

## 🔐 Security and Authentication

### 1. JWT Authentication with Cognito

#### Step 1: Create Cognito User Pool

```yaml
# template.yaml
Resources:
  # Cognito User Pool
  MyUserPool:
    Type: AWS::Cognito::UserPool
    Properties:
      UserPoolName: my-user-pool
      Policies:
        PasswordPolicy:
          MinimumLength: 8
          RequireUppercase: true
          RequireLowercase: true
          RequireNumbers: true
          RequireSymbols: true
      AutoVerifiedAttributes:
        - email
      UsernameAttributes:
        - email
      Schema:
        - Name: email
          AttributeDataType: String
          Required: true
          Mutable: true

  # Cognito User Pool Client
  MyUserPoolClient:
    Type: AWS::Cognito::UserPoolClient
    Properties:
      UserPoolId: !Ref MyUserPool
      ClientName: my-app-client
      GenerateSecret: false
      ExplicitAuthFlows:
        - ALLOW_USER_SRP_AUTH
        - ALLOW_REFRESH_TOKEN_AUTH

  # Lambda Authorizer
  MyAuthorizer:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: authorizer/
      Handler: authorizer.lambda_handler
      Environment:
        Variables:
          USER_POOL_ID: !Ref MyUserPool
          CLIENT_ID: !Ref MyUserPoolClient
      Policies:
        - Version: '2012-10-17'
          Statement:
            - Effect: Allow
              Action:
                - cognito-idp:GetUser
              Resource: !GetAtt MyUserPool.Arn
```

#### Step 2: Lambda Authorizer

```python
# authorizer/lambda_function.py
import json
import boto3
import jwt
import os

cognito = boto3.client('cognito-idp')

def lambda_handler(event, context):
    """
    Custom Lambda authorizer for JWT validation
    """
    try:
        # Extract JWT token from headers
        token = extract_token_from_headers(event.get('headers', {}))
        if not token:
            return generate_policy('unauthorized', 'Deny', event['methodArn'])

        # Verify JWT token
        claims = verify_jwt_token(token)
        if not claims:
            return generate_policy('unauthorized', 'Deny', event['methodArn'])

        # Generate IAM policy
        return generate_policy(claims['sub'], 'Allow', event['methodArn'], claims)

    except Exception as e:
        print(f"Authorization error: {e}")
        return generate_policy('error', 'Deny', event['methodArn'])

def extract_token_from_headers(headers):
    """Extract JWT token from Authorization header"""
    auth_header = headers.get('Authorization') or headers.get('authorization')
    if not auth_header:
        return None

    # Handle "Bearer token" format
    parts = auth_header.split(' ')
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None

    return parts[1]

def verify_jwt_token(token):
    """Verify JWT token with Cognito"""
    try:
        # Get Cognito public keys
        jwks_url = f"https://cognito-idp.{os.environ['AWS_REGION']}.amazonaws.com/{os.environ['USER_POOL_ID']}/.well-known/jwks.json"
        jwks = requests.get(jwks_url).json()

        # Decode JWT without verification first
        unverified_header = jwt.get_unverified_header(token)
        key_id = unverified_header['kid']

        # Find matching key
        key = None
        for jwk in jwks['keys']:
            if jwk['kid'] == key_id:
                key = jwt.algorithms.RSAAlgorithm.from_jwk(jwk)
                break

        if not key:
            return None

        # Verify token
        verified_claims = jwt.decode(
            token,
            key,
            algorithms=['RS256'],
            audience=os.environ['CLIENT_ID'],
            issuer=f"https://cognito-idp.{os.environ['AWS_REGION']}.amazonaws.com/{os.environ['USER_POOL_ID']}"
        )

        return verified_claims

    except Exception as e:
        print(f"Token verification failed: {e}")
        return None

def generate_policy(principal_id, effect, resource, context=None):
    """Generate IAM policy for API Gateway"""
    auth_response = {
        'principalId': principal_id,
        'policyDocument': {
            'Version': '2012-10-17',
            'Statement': [
                {
                    'Action': 'execute-api:Invoke',
                    'Effect': effect,
                    'Resource': resource
                }
            ]
        }
    }

    # Add context if provided
    if context:
        auth_response['context'] = context

    return auth_response
```

### 2. API Keys and Usage Plans

```python
# Middleware to check API keys
def check_api_key(request):
    """Check if request has valid API key"""
    api_key = request.headers.get('x-api-key')

    if not api_key:
        return False, 'API key required'

    # Validate API key against database
    valid_keys = get_valid_api_keys()
    if api_key not in valid_keys:
        return False, 'Invalid API key'

    # Check usage limits
    usage = get_api_key_usage(api_key)
    if usage['current'] >= usage['limit']:
        return False, 'API rate limit exceeded'

    return True, 'Valid API key'

# Lambda handler with API key validation
def lambda_handler(event, context):
    """Lambda handler with API key validation"""

    # Check API key
    api_key = event['headers'].get('x-api-key')
    if not validate_api_key(api_key):
        return {
            'statusCode': 401,
            'body': json.dumps({'error': 'Invalid or missing API key'})
        }

    # Process request
    return process_request(event)
```

### 3. IP Whitelisting

```yaml
# template.yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      AccessLogSettings:
        DestinationArn: !GetAtt AccessLogGroup.Arn
        Format: '$context.identity.sourceIp,$context.requestTime,$context.httpMethod,$context.routeKey,$context.status,$context.protocol,$context.responseLength,$context.requestId'
      Auth:
        AddDefaultAuthorizerToCorsPreflight: false
        DefaultAuthorizer: IpAuthorizer
        Authorizers:
          IpAuthorizer:
            AuthorizerType: REQUEST
            IdentitySource:
              - $context.identity.sourceIp
            AuthorizerUri: !GetAtt IpAuthorizerFunction.Arn

  IpAuthorizerFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: ip_authorizer/
      Handler: ip_authorizer.lambda_handler
      Environment:
        Variables:
          ALLOWED_IPS: "192.168.1.0/24,10.0.0.0/8,203.0.113.0/24"
```

```python
# ip_authorizer/lambda_function.py
import json
import ipaddress
import os

def lambda_handler(event, context):
    """IP-based authorizer"""
    try:
        # Get client IP
        client_ip = event['requestContext']['identity']['sourceIp']

        # Check if IP is allowed
        if is_ip_allowed(client_ip):
            return generate_policy(client_ip, 'Allow', event['methodArn'])
        else:
            return generate_policy(client_ip, 'Deny', event['methodArn'])

    except Exception as e:
        print(f"IP authorization error: {e}")
        return generate_policy('error', 'Deny', event['methodArn'])

def is_ip_allowed(client_ip):
    """Check if client IP is in allowed list"""
    allowed_ips = os.environ.get('ALLOWED_IPS', '').split(',')
    client_ip_obj = ipaddress.ip_address(client_ip)

    for allowed_ip in allowed_ips:
        allowed_ip = allowed_ip.strip()
        try:
            if '/' in allowed_ip:
                # CIDR notation
                network = ipaddress.ip_network(allowed_ip)
                if client_ip_obj in network:
                    return True
            else:
                # Single IP
                allowed_ip_obj = ipaddress.ip_address(allowed_ip)
                if client_ip_obj == allowed_ip_obj:
                    return True
        except ValueError:
            continue

    return False

def generate_policy(principal_id, effect, resource):
    """Generate IAM policy"""
    return {
        'principalId': principal_id,
        'policyDocument': {
            'Version': '2012-10-17',
            'Statement': [
                {
                    'Action': 'execute-api:Invoke',
                    'Effect': effect,
                    'Resource': resource
                }
            ]
        },
        'context': {
            'ipAddress': principal_id
        }
    }
```

---

## 📋 Best Practices

### 1. Security

#### Use HTTPS Everywhere
```yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      Domain:
        DomainName: api.yourdomain.com
        CertificateArn: !Ref CertificateArn  # Required for HTTPS
```

#### Implement Rate Limiting
```yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      DefaultRouteSettings:
        ThrottlingBurstLimit: 200
        ThrottlingRateLimit: 100
```

#### Enable CORS Properly
```yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      CorsConfiguration:
        AllowOrigins:
          - "https://yourdomain.com"
          - "https://www.yourdomain.com"
        AllowHeaders:
          - "Content-Type"
          - "Authorization"
          - "X-Amz-Date"
          - "X-Api-Key"
        AllowMethods:
          - "GET"
          - "POST"
          - "PUT"
          - "DELETE"
          - "OPTIONS"
        MaxAge: 3600
```

### 2. Performance

#### Enable Caching
```yaml
Resources:
  MyApi:
    Type: AWS::Serverless::Api
    Properties:
      MethodSettings:
        - ResourcePath: "/*"
          HttpMethod: "*"
          CachingEnabled: true
          CacheTtlInSeconds: 300
          DataTraceEnabled: true
          LoggingLevel: INFO
          MetricsEnabled: true
```

#### Optimize Lambda Integration
```python
# Use Lambda proxy integration for better performance
def lambda_handler(event, context):
    # Handle all HTTP methods in one function
    method = event['httpMethod']
    path = event['path']

    # Route to appropriate handler
    if path == '/users':
        if method == 'GET':
            return handle_get_users(event)
        elif method == 'POST':
            return handle_create_user(event)
    # ... other routes

    return {
        'statusCode': 404,
        'body': json.dumps({'error': 'Not found'})
    }
```

### 3. Monitoring

#### Enable CloudWatch Logging
```yaml
Resources:
  MyApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      AccessLogSettings:
        DestinationArn: !GetAtt AccessLogGroup.Arn
        Format: |
          {
            "requestId": "$context.requestId",
            "ip": "$context.identity.sourceIp",
            "caller": "$context.identity.caller",
            "user": "$context.identity.user",
            "requestTime": "$context.requestTime",
            "httpMethod": "$context.httpMethod",
            "resourcePath": "$context.resourcePath",
            "status": "$context.status",
            "protocol": "$context.protocol",
            "responseLength": "$context.responseLength"
          }

  AccessLogGroup:
    Type: AWS::Logs::LogGroup
    Properties:
      RetentionInDays: 14
```

#### Custom Metrics
```python
import boto3
import json
import time

cloudwatch = boto3.client('cloudwatch')

def publish_api_metric(metric_name, value, unit='Count'):
    """Publish custom API metrics to CloudWatch"""
    try:
        cloudwatch.put_metric_data(
            Namespace='MyAPI',
            MetricData=[
                {
                    'MetricName': metric_name,
                    'Value': value,
                    'Unit': unit,
                    'Timestamp': int(time.time()),
                    'Dimensions': [
                        {
                            'Name': 'API',
                            'Value': 'MyAPI'
                        }
                    ]
                }
            ]
        )
    except Exception as e:
        print(f"Failed to publish metric: {e}")

# Use in Lambda handler
def lambda_handler(event, context):
    start_time = time.time()

    try:
        # Process request
        result = process_request(event)

        # Publish success metric
        publish_api_metric('APISuccess', 1)

        # Publish response time
        response_time = time.time() - start_time
        publish_api_metric('APIResponseTime', response_time, 'Seconds')

        return result

    except Exception as e:
        # Publish error metric
        publish_api_metric('APIError', 1)
        raise
```

---

## 🌟 Real-World Examples

### 1. E-commerce API

```yaml
# template.yaml
Resources:
  EcommerceApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      CorsConfiguration:
        AllowOrigins:
          - "https://shop.yourdomain.com"
        AllowHeaders:
          - "Content-Type"
          - "Authorization"
      DefaultRouteSettings:
        ThrottlingBurstLimit: 500
        ThrottlingRateLimit: 1000

  ProductService:
    Type: AWS::Serverless::Function
    Properties:
      Handler: products.lambda_handler
      Events:
        GetAllProducts:
          Type: HttpApi
          Properties:
            Path: /products
            Method: get
        GetProduct:
          Type: HttpApi
          Properties:
            Path: /products/{productId}
            Method: get
        CreateProduct:
          Type: HttpApi
          Properties:
            Path: /products
            Method: post
            Auth:
              Authorizer: JwtAuthorizer

  OrderService:
    Type: AWS::Serverless::Function
    Properties:
      Handler: orders.lambda_handler
      Events:
        CreateOrder:
          Type: HttpApi
          Properties:
            Path: /orders
            Method: post
            Auth:
              Authorizer: JwtAuthorizer
        GetUserOrders:
          Type: HttpApi
          Properties:
            Path: /orders/user/{userId}
            Method: get
            Auth:
              Authorizer: JwtAuthorizer
```

### 2. File Upload API

```python
# file_upload/lambda_function.py
import json
import boto3
import uuid
import os

s3 = boto3.client('s3')

def lambda_handler(event, context):
    """Handle file uploads through API Gateway"""

    http_method = event['httpMethod']
    content_type = event['headers'].get('content-type', '')

    if http_method == 'POST' and content_type.startswith('multipart/form-data'):
        return handle_file_upload(event)
    elif http_method == 'GET':
        return handle_get_files()
    else:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Invalid request'})
        }

def handle_file_upload(event):
    """Handle file upload"""
    try:
        # Extract file data from multipart form data
        # Note: This is simplified - in production, use a library
        # like 'multipart' or 'python-multipart'
        file_data = event['body']
        file_name = event['headers'].get('x-filename', str(uuid.uuid4()))

        # Generate unique filename
        file_extension = os.path.splitext(file_name)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"

        # Upload to S3
        s3.put_object(
            Bucket=os.environ.get('UPLOAD_BUCKET'),
            Key=f"uploads/{unique_filename}",
            Body=file_data,
            ContentType=content_type
        )

        # Generate download URL
        download_url = f"https://{os.environ.get('UPLOAD_BUCKET')}.s3.amazonaws.com/uploads/{unique_filename}"

        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'message': 'File uploaded successfully',
                'filename': unique_filename,
                'download_url': download_url
            })
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
```

### 3. WebSocket API for Real-time Chat

```yaml
# template.yaml
Resources:
  ChatWebSocket:
    Type: AWS::ApiGatewayV2::Api
    Properties:
      Name: chat-websocket
      ProtocolType: WEBSOCKET
      RouteSelectionExpression: "$request.body.action"

  ConnectRoute:
    Type: AWS::ApiGatewayV2::Route
    Properties:
      ApiId: !Ref ChatWebSocket
      RouteKey: $connect
      Target: !Join
        - /
        - integrations/
        - !Ref ConnectIntegration

  DisconnectRoute:
    Type: AWS::ApiGatewayV2::Route
    Properties:
      ApiId: !Ref ChatWebSocket
      RouteKey: $disconnect
      Target: !Join
        - /
        - integrations/
        - !Ref DisconnectIntegration

  SendMessageRoute:
    Type: AWS::ApiGatewayV2::Route
    Properties:
      ApiId: !Ref ChatWebSocket
      RouteKey: sendMessage
      Target: !Join
        - /
        - integrations/
        - !Ref SendMessageIntegration

  ConnectIntegration:
    Type: AWS::ApiGatewayV2::Integration
    Properties:
      ApiId: !Ref ChatWebSocket
      IntegrationType: AWS_PROXY
      IntegrationUri: !GetAtt ConnectFunction.Arn

  ConnectFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: chat.connect_handler
      Environment:
        Variables:
          CONNECTIONS_TABLE: !Ref ConnectionsTable
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref ConnectionsTable
```

```python
# chat/lambda_function.py
import json
import boto3
import os

dynamodb = boto3.resource('dynamodb')
connections_table = dynamodb.Table(os.environ.get('CONNECTIONS_TABLE'))

def connect_handler(event, context):
    """Handle WebSocket connection"""
    try:
        connection_id = event['requestContext']['connectionId']

        # Store connection
        connections_table.put_item(
            Item={
                'connection_id': connection_id,
                'connected_at': int(time.time()),
                'user_id': event['queryStringParameters'].get('user_id', 'anonymous')
            }
        )

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Connected'})
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def disconnect_handler(event, context):
    """Handle WebSocket disconnection"""
    try:
        connection_id = event['requestContext']['connectionId']

        # Remove connection
        connections_table.delete_item(
            Key={'connection_id': connection_id}
        )

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Disconnected'})
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def send_message_handler(event, context):
    """Handle sending messages to WebSocket connections"""
    try:
        # Get message data
        body = json.loads(event['body'])
        message = body.get('message')
        room = body.get('room', 'general')
        sender_id = body.get('sender_id')

        # Get all connections
        connections = connections_table.scan()

        # Send message to all connected clients
        for connection in connections['Items']:
            send_to_connection(
                connection['connection_id'],
                {
                    'type': 'message',
                    'message': message,
                    'room': room,
                    'sender_id': sender_id,
                    'timestamp': int(time.time())
                }
            )

        return {
            'statusCode': 200,
            'body': json.dumps({'message': 'Message sent'})
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }

def send_to_connection(connection_id, data):
    """Send data to specific WebSocket connection"""
    try:
        gatewayapi = boto3.client('apigatewaymanagementapi')
        gatewayapi.post_to_connection(
            ConnectionId=connection_id,
            Data=json.dumps(data)
        )
    except Exception as e:
        print(f"Failed to send to connection {connection_id}: {e}")
```

---

## 🎯 Summary

### What You Learned:

1. **API Gateway Basics**: Managed API service
2. **HTTP vs REST APIs**: Different types for different needs
3. **Lambda Integration**: Serverless backend architecture
4. **Security**: Authentication, authorization, API keys
5. **Advanced Features**: Custom domains, usage plans, caching
6. **Best Practices**: Security, performance, monitoring

### Key Benefits of API Gateway:

- **Managed Service**: No infrastructure to maintain
- **Scalable**: Handles any amount of traffic automatically
- **Secure**: Built-in authentication and authorization
- **Monitoring**: Detailed logging and metrics
- **Flexible**: Multiple integration types and protocols
- **Cost Effective**: Pay per request pricing

### When to Use API Gateway:

✅ **Perfect for:**
- REST APIs for web and mobile apps
- Microservices architectures
- Serverless applications
- API management and monitoring
- WebSocket real-time applications

❌ **Not ideal for:**
- High-frequency trading (latency sensitive)
- Large file transfers (use presigned URLs instead)
- Direct database access (use API layer)

### Next Steps:

1. **Practice**: Build your own API with API Gateway
2. **Experiment**: Try different integration types
3. **Secure**: Implement authentication and authorization
4. **Monitor**: Set up logging and metrics
5. **Optimize**: Implement caching and rate limiting

---

**🎉 Congratulations! You now understand API Gateway from beginner to advanced level!**

*Next Tutorial: [04_REDIS_ELASTICACHE_TUTORIAL.md](./04_REDIS_ELASTICACHE_TUTORIAL.md)*