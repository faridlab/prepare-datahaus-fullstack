"""
AWS utilities for integrating with various AWS services.
"""

import os
import json
import boto3
import logging
from typing import Dict, Any, Optional, List
from botocore.exceptions import ClientError, NoCredentialsError
from django.conf import settings
from django.core.cache import cache
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class SecretsManager:
    """AWS Secrets Manager integration for secure credential storage."""

    def __init__(self, region_name: str = None):
        self.region_name = region_name or os.environ.get('AWS_REGION', 'us-east-1')
        self.client = None
        self._secret_cache = {}

    def _get_client(self):
        """Get Secrets Manager client with lazy initialization."""
        if not self.client:
            try:
                self.client = boto3.client(
                    'secretsmanager',
                    region_name=self.region_name
                )
            except NoCredentialsError:
                logger.warning("AWS credentials not found, using mock secrets")
                return None
        return self.client

    def get_secret(self, secret_name: str, use_cache: bool = True) -> Dict[str, Any]:
        """
        Retrieve secret from AWS Secrets Manager.

        Args:
            secret_name: Name of the secret to retrieve
            use_cache: Whether to use cached secret value

        Returns:
            Dictionary containing secret values
        """
        cache_key = f"secret:{secret_name}"

        # Check cache first
        if use_cache and cache_key in self._secret_cache:
            return self._secret_cache[cache_key]

        client = self._get_client()
        if not client:
            return {}

        try:
            response = client.get_secret_value(SecretId=secret_name)
            secret_string = response.get('SecretString')

            if secret_string:
                secret_data = json.loads(secret_string)

                # Cache the secret
                if use_cache:
                    self._secret_cache[cache_key] = secret_data

                return secret_data
            else:
                logger.warning(f"Secret {secret_name} has no SecretString")
                return {}

        except ClientError as e:
            logger.error(f"Failed to retrieve secret {secret_name}: {e}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse secret JSON for {secret_name}: {e}")
            return {}

    def create_secret(self, name: str, secret_value: Dict[str, Any], description: str = "") -> bool:
        """
        Create a new secret in AWS Secrets Manager.

        Args:
            name: Secret name
            secret_value: Dictionary of secret values
            description: Secret description

        Returns:
            True if successful, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            client.create_secret(
                Name=name,
                Description=description,
                SecretString=json.dumps(secret_value)
            )
            logger.info(f"Created secret: {name}")
            return True

        except ClientError as e:
            logger.error(f"Failed to create secret {name}: {e}")
            return False

    def update_secret(self, name: str, secret_value: Dict[str, Any]) -> bool:
        """
        Update an existing secret.

        Args:
            name: Secret name
            secret_value: Dictionary of secret values

        Returns:
            True if successful, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            client.update_secret(
                SecretId=name,
                SecretString=json.dumps(secret_value)
            )
            logger.info(f"Updated secret: {name}")
            return True

        except ClientError as e:
            logger.error(f"Failed to update secret {name}: {e}")
            return False

    def delete_secret(self, name: str, force_delete: bool = False) -> bool:
        """
        Delete a secret.

        Args:
            name: Secret name
            force_delete: Whether to force delete without recovery window

        Returns:
            True if successful, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            kwargs = {'SecretId': name}
            if force_delete:
                kwargs['ForceDeleteWithoutRecovery'] = True

            client.delete_secret(**kwargs)
            logger.info(f"Deleted secret: {name}")
            return True

        except ClientError as e:
            logger.error(f"Failed to delete secret {name}: {e}")
            return False


class SQSManager:
    """Amazon SQS manager for message queue operations."""

    def __init__(self, queue_url: str = None, region_name: str = None):
        self.queue_url = queue_url or os.environ.get('SQS_QUEUE_URL')
        self.region_name = region_name or os.environ.get('AWS_REGION', 'us-east-1')
        self.client = None

    def _get_client(self):
        """Get SQS client with lazy initialization."""
        if not self.client:
            try:
                self.client = boto3.client(
                    'sqs',
                    region_name=self.region_name
                )
            except NoCredentialsError:
                logger.warning("AWS credentials not found, SQS operations will be mocked")
                return None
        return self.client

    def send_message(self, message_body: Dict[str, Any], delay_seconds: int = 0) -> Optional[str]:
        """
        Send a message to SQS queue.

        Args:
            message_body: Dictionary containing message data
            delay_seconds: Delay in seconds before message is available

        Returns:
            Message ID if successful, None otherwise
        """
        if not self.queue_url:
            logger.error("SQS queue URL not configured")
            return None

        client = self._get_client()
        if not client:
            # Mock message ID for local development
            mock_id = f"mock-{datetime.now().timestamp()}"
            logger.info(f"Mock SQS message sent: {mock_id}")
            return mock_id

        try:
            message_json = json.dumps(message_body, default=str)

            response = client.send_message(
                QueueUrl=self.queue_url,
                MessageBody=message_json,
                DelaySeconds=delay_seconds
            )

            message_id = response.get('MessageId')
            logger.info(f"Sent SQS message: {message_id}")
            return message_id

        except ClientError as e:
            logger.error(f"Failed to send SQS message: {e}")
            return None

    def receive_messages(self, max_messages: int = 10, wait_time: int = 20) -> List[Dict[str, Any]]:
        """
        Receive messages from SQS queue.

        Args:
            max_messages: Maximum number of messages to receive
            wait_time: Time to wait for messages (long polling)

        Returns:
            List of message dictionaries
        """
        if not self.queue_url:
            logger.error("SQS queue URL not configured")
            return []

        client = self._get_client()
        if not client:
            # Return empty list for local development
            return []

        try:
            response = client.receive_message(
                QueueUrl=self.queue_url,
                MaxNumberOfMessages=max_messages,
                WaitTimeSeconds=wait_time,
                AttributeNames=['All'],
                MessageAttributeNames=['All']
            )

            messages = response.get('Messages', [])
            logger.info(f"Received {len(messages)} messages from SQS")
            return messages

        except ClientError as e:
            logger.error(f"Failed to receive SQS messages: {e}")
            return []

    def delete_message(self, receipt_handle: str) -> bool:
        """
        Delete a message from SQS queue.

        Args:
            receipt_handle: Message receipt handle

        Returns:
            True if successful, False otherwise
        """
        if not self.queue_url:
            logger.error("SQS queue URL not configured")
            return False

        client = self._get_client()
        if not client:
            # Mock deletion for local development
            logger.info("Mock SQS message deleted")
            return True

        try:
            client.delete_message(
                QueueUrl=self.queue_url,
                ReceiptHandle=receipt_handle
            )
            logger.info("Deleted SQS message")
            return True

        except ClientError as e:
            logger.error(f"Failed to delete SQS message: {e}")
            return False

    def get_queue_attributes(self) -> Dict[str, Any]:
        """
        Get SQS queue attributes.

        Returns:
            Dictionary of queue attributes
        """
        if not self.queue_url:
            logger.error("SQS queue URL not configured")
            return {}

        client = self._get_client()
        if not client:
            return {}

        try:
            response = client.get_queue_attributes(
                QueueUrl=self.queue_url,
                AttributeNames=['All']
            )
            return response.get('Attributes', {})

        except ClientError as e:
            logger.error(f"Failed to get SQS queue attributes: {e}")
            return {}


class RedisManager:
    """Redis/ElastiCache manager for caching operations."""

    def __init__(self, redis_url: str = None):
        import redis
        self.redis_url = redis_url or getattr(settings, 'REDIS_URL', 'redis://localhost:6379/0')
        self.redis_client = None

    def _get_client(self):
        """Get Redis client with lazy initialization."""
        if not self.redis_client:
            try:
                import redis
                self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
                # Test connection
                self.redis_client.ping()
                logger.info("Connected to Redis")
            except Exception as e:
                logger.warning(f"Failed to connect to Redis: {e}")
                self.redis_client = None
        return self.redis_client

    def set(self, key: str, value: Any, timeout: int = 300) -> bool:
        """
        Set a value in Redis.

        Args:
            key: Cache key
            value: Value to store
            timeout: Timeout in seconds

        Returns:
            True if successful, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            serialized_value = json.dumps(value, default=str)
            return client.setex(key, timeout, serialized_value)
        except Exception as e:
            logger.error(f"Failed to set Redis key {key}: {e}")
            return False

    def get(self, key: str) -> Any:
        """
        Get a value from Redis.

        Args:
            key: Cache key

        Returns:
            Deserialized value or None
        """
        client = self._get_client()
        if not client:
            return None

        try:
            value = client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Failed to get Redis key {key}: {e}")
            return None

    def delete(self, key: str) -> bool:
        """
        Delete a key from Redis.

        Args:
            key: Cache key

        Returns:
            True if successful, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            return bool(client.delete(key))
        except Exception as e:
            logger.error(f"Failed to delete Redis key {key}: {e}")
            return False

    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment a numeric value in Redis.

        Args:
            key: Cache key
            amount: Amount to increment

        Returns:
            New value or None
        """
        client = self._get_client()
        if not client:
            return None

        try:
            return client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Failed to increment Redis key {key}: {e}")
            return None

    def exists(self, key: str) -> bool:
        """
        Check if a key exists in Redis.

        Args:
            key: Cache key

        Returns:
            True if key exists, False otherwise
        """
        client = self._get_client()
        if not client:
            return False

        try:
            return bool(client.exists(key))
        except Exception as e:
            logger.error(f"Failed to check Redis key {key}: {e}")
            return False


# Global instances
secrets_manager = SecretsManager()
sqs_manager = SQSManager()
redis_manager = RedisManager()


def check_aws_services() -> Dict[str, str]:
    """
    Check the health of AWS services.

    Returns:
        Dictionary of service health status
    """
    health_status = {}

    # Check Redis
    try:
        if redis_manager._get_client():
            test_key = "health_check_test"
            redis_manager.set(test_key, "ok", 10)
            if redis_manager.get(test_key) == "ok":
                health_status['redis'] = 'healthy'
                redis_manager.delete(test_key)
            else:
                health_status['redis'] = 'unhealthy: read/write test failed'
        else:
            health_status['redis'] = 'unhealthy: connection failed'
    except Exception as e:
        health_status['redis'] = f'unhealthy: {str(e)}'

    # Check SQS
    try:
        if sqs_manager.queue_url:
            attributes = sqs_manager.get_queue_attributes()
            if attributes:
                health_status['sqs'] = 'healthy'
            else:
                health_status['sqs'] = 'unhealthy: could not retrieve attributes'
        else:
            health_status['sqs'] = 'not_configured'
    except Exception as e:
        health_status['sqs'] = f'unhealthy: {str(e)}'

    # Check Secrets Manager
    try:
        secret_name = os.environ.get('SECRET_NAME')
        if secret_name:
            secret_data = secrets_manager.get_secret(secret_name)
            if secret_data:
                health_status['secrets_manager'] = 'healthy'
            else:
                health_status['secrets_manager'] = 'unhealthy: could not retrieve secret'
        else:
            health_status['secrets_manager'] = 'not_configured'
    except Exception as e:
        health_status['secrets_manager'] = f'unhealthy: {str(e)}'

    return health_status


# Cache decorators
def cache_result(timeout: int = 300, key_prefix: str = ""):
    """
    Decorator to cache function results.

    Args:
        timeout: Cache timeout in seconds
        key_prefix: Prefix for cache key
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args) + str(kwargs))}"

            # Try to get from cache
            result = redis_manager.get(cache_key)
            if result is not None:
                return result

            # Execute function and cache result
            result = func(*args, **kwargs)
            redis_manager.set(cache_key, result, timeout)

            return result
        return wrapper
    return decorator


# Rate limiting
def check_rate_limit(identifier: str, limit: int, window: int) -> bool:
    """
    Check if identifier exceeds rate limit.

    Args:
        identifier: Unique identifier (IP, user ID, etc.)
        limit: Maximum number of requests
        window: Time window in seconds

    Returns:
        True if within limit, False otherwise
    """
    key = f"rate_limit:{identifier}"

    # Get current count
    current_count = redis_manager.get(key) or 0

    if current_count >= limit:
        return False

    # Increment counter
    new_count = redis_manager.increment(key)

    # Set expiry if first request
    if new_count == 1:
        redis_manager.set(key, new_count, window)

    return new_count <= limit