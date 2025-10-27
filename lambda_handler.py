"""
AWS Lambda handler for Django application.
This file serves as the entry point for Lambda function execution.
"""

import os
import sys
from django.core.wsgi import get_wsgi_application

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.lambda')

# Get Django WSGI application
django_app = get_wsgi_application()


def lambda_handler(event, context):
    """
    AWS Lambda handler function.

    Args:
        event: Lambda event dictionary containing request information
        context: Lambda runtime context object

    Returns:
        API Gateway compatible response dictionary
    """
    try:
        # Import mangum for ASGI/WSGI Lambda adapter
        from mangum import Mangum

        # Create Mangum handler
        handler = Mangum(django_app)

        # Process the event
        response = handler(event, context)

        return response

    except Exception as e:
        # Log error
        print(f"Lambda handler error: {str(e)}")

        # Return error response
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
            },
            'body': str({
                'error': 'Internal Server Error',
                'message': 'An unexpected error occurred',
                'details': str(e) if os.getenv('DEBUG') == 'True' else None
            })
        }


# For local testing
if __name__ == '__main__':
    # Simple test event
    test_event = {
        'httpMethod': 'GET',
        'path': '/',
        'headers': {
            'host': 'localhost'
        },
        'body': None,
        'isBase64Encoded': False
    }

    class MockContext:
        def __init__(self):
            self.function_name = 'test-function'
            self.function_version = '$LATEST'
            self.invoked_function_arn = 'arn:aws:lambda:us-east-1:123456789012:function:test-function'
            self.memory_limit_in_mb = 128
            self.aws_request_id = 'test-request-id'
            self.log_group_name = '/aws/lambda/test-function'
            self.log_stream_name = '2023/01/01/[$LATEST]test-stream'
            self.get_remaining_time_in_millis = lambda: 30000

    print("Testing Lambda handler locally...")
    response = lambda_handler(test_event, MockContext())
    print(f"Response: {response}")