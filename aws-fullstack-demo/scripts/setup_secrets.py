#!/usr/bin/env python3
"""
Script to set up AWS Secrets Manager secrets for the application.
"""

import os
import sys
import json
import boto3
import argparse
import logging
from botocore.exceptions import ClientError

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SecretsManager:
    """AWS Secrets Manager utility class."""

    def __init__(self, region_name='us-east-1'):
        self.region_name = region_name
        self.client = boto3.client('secretsmanager', region_name=region_name)

    def create_secret(self, name: str, secret_data: dict, description: str = "") -> bool:
        """Create a new secret in AWS Secrets Manager."""
        try:
            response = self.client.create_secret(
                Name=name,
                Description=description,
                SecretString=json.dumps(secret_data, indent=2)
            )
            logger.info(f"Secret '{name}' created successfully. ARN: {response['ARN']}")
            return True
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceExistsException':
                logger.warning(f"Secret '{name}' already exists")
                return False
            else:
                logger.error(f"Error creating secret '{name}': {e}")
                return False

    def update_secret(self, name: str, secret_data: dict) -> bool:
        """Update an existing secret."""
        try:
            self.client.update_secret(
                SecretId=name,
                SecretString=json.dumps(secret_data, indent=2)
            )
            logger.info(f"Secret '{name}' updated successfully")
            return True
        except ClientError as e:
            logger.error(f"Error updating secret '{name}': {e}")
            return False

    def get_secret(self, name: str) -> dict:
        """Get a secret value."""
        try:
            response = self.client.get_secret_value(SecretId=name)
            return json.loads(response['SecretString'])
        except ClientError as e:
            logger.error(f"Error getting secret '{name}': {e}")
            return {}

    def delete_secret(self, name: str, force_delete: bool = False) -> bool:
        """Delete a secret."""
        try:
            kwargs = {'SecretId': name}
            if force_delete:
                kwargs['ForceDeleteWithoutRecovery'] = True

            self.client.delete_secret(**kwargs)
            logger.info(f"Secret '{name}' deleted successfully")
            return True
        except ClientError as e:
            logger.error(f"Error deleting secret '{name}': {e}")
            return False


def generate_mongodb_uri() -> str:
    """Generate MongoDB Atlas connection string."""
    # In a real scenario, you would get these from user input or environment
    return "mongodb+srv://username:password@cluster0.mongodb.net/aws_fullstack?retryWrites=true&w=majority"


def generate_jwt_secret() -> str:
    """Generate a secure JWT secret."""
    import secrets
    return secrets.token_urlsafe(32)


def generate_redis_auth_token() -> str:
    """Generate Redis auth token."""
    import secrets
    return secrets.token_urlsafe(24)


def create_application_secrets() -> dict:
    """Create application secrets dictionary."""
    return {
        "mongodb_uri": generate_mongodb_uri(),
        "jwt_secret_key": generate_jwt_secret(),
        "redis_auth_token": generate_redis_auth_token(),
        "aws_ses_user": "your-ses-smtp-user",
        "aws_ses_password": "your-ses-smtp-password",
        "django_secret_key": generate_jwt_secret(),
        "email_password": "your-email-password",
        "twilio_account_sid": "your-twilio-account-sid",
        "twilio_auth_token": "your-twilio-auth-token",
        "stripe_secret_key": "sk_test_your_stripe_secret_key",
        "stripe_webhook_secret": "whsec_your_webhook_secret",
    }


def setup_secrets(update: bool = False, region: str = 'us-east-1'):
    """Main function to setup secrets."""
    secret_name = 'aws-fullstack-secrets'

    logger.info(f"Setting up secrets for region: {region}")

    # Initialize Secrets Manager
    secrets_manager = SecretsManager(region_name=region)

    # Generate secrets
    logger.info("Generating application secrets...")
    secret_data = create_application_secrets()

    # Save secrets to local file for backup
    local_secrets_file = '.secrets.backup.json'
    try:
        with open(local_secrets_file, 'w') as f:
            json.dump(secret_data, f, indent=2)
        logger.info(f"Secrets backed up to: {local_secrets_file}")
    except Exception as e:
        logger.warning(f"Could not backup secrets to file: {e}")

    # Create or update secret in AWS
    if update:
        logger.info("Updating existing secret...")
        success = secrets_manager.update_secret(secret_name, secret_data)
    else:
        logger.info("Creating new secret...")
        success = secrets_manager.create_secret(
            name=secret_name,
            secret_data=secret_data,
            description="AWS Full Stack Django Application Secrets"
        )

        # If secret already exists, update it
        if not success:
            logger.info("Secret already exists, updating...")
            success = secrets_manager.update_secret(secret_name, secret_data)

    if success:
        logger.info("✅ Secrets setup completed successfully!")

        # Display information about updating values
        print("\n" + "="*60)
        print("IMPORTANT: Update the following values in AWS Secrets Manager")
        print("="*60)
        print("1. MongoDB URI - Replace with your actual MongoDB Atlas connection string")
        print("2. AWS SES credentials - Replace with your actual SES SMTP credentials")
        print("3. Email password - Replace with your actual email password")
        print("4. Twilio credentials - Replace with your actual Twilio credentials")
        print("5. Stripe keys - Replace with your actual Stripe API keys")
        print("\nYou can update these values in the AWS Secrets Manager console.")
        print(f"Secret name: {secret_name}")
        print(f"Region: {region}")
        print("="*60)

    else:
        logger.error("❌ Failed to setup secrets")
        sys.exit(1)


def verify_secrets(region: str = 'us-east-1'):
    """Verify that secrets are properly configured."""
    secret_name = 'aws-fullstack-secrets'

    logger.info("Verifying secrets configuration...")

    secrets_manager = SecretsManager(region_name=region)
    secret_data = secrets_manager.get_secret(secret_name)

    if not secret_data:
        logger.error("❌ Secret not found or could not be retrieved")
        return False

    # Check for placeholder values
    placeholders = [
        'username', 'password', 'your-', 'sk_test_', 'whsec_',
        'your-twilio', 'your-stripe'
    ]

    issues = []
    for key, value in secret_data.items():
        if isinstance(value, str) and any(placeholder in value.lower() for placeholder in placeholders):
            issues.append(f"{key}: Contains placeholder value")

    if issues:
        logger.warning("⚠️  Some secrets contain placeholder values:")
        for issue in issues:
            logger.warning(f"   - {issue}")
        return False
    else:
        logger.info("✅ All secrets appear to be properly configured")
        return True


def list_secrets(region: str = 'us-east-1'):
    """List all secrets for this application."""
    secret_name = 'aws-fullstack-secrets'

    logger.info(f"Listing secrets for region: {region}")

    secrets_manager = SecretsManager(region_name=region)
    secret_data = secrets_manager.get_secret(secret_name)

    if secret_data:
        print(f"\nSecrets in '{secret_name}':")
        print("-" * 40)
        for key in sorted(secret_data.keys()):
            value = secret_data[key]
            # Mask sensitive values
            if any(sensitive in key.lower() for sensitive in ['password', 'secret', 'key', 'token']):
                masked_value = value[:8] + "..." if len(value) > 8 else "***"
                print(f"{key}: {masked_value}")
            else:
                print(f"{key}: {value}")
    else:
        logger.error(f"Secret '{secret_name}' not found")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Setup AWS Secrets Manager for the application')
    parser.add_argument('--update', action='store_true', help='Update existing secret')
    parser.add_argument('--verify', action='store_true', help='Verify secret configuration')
    parser.add_argument('--list', action='store_true', help='List secret values')
    parser.add_argument('--region', default='us-east-1', help='AWS region')

    args = parser.parse_args()

    if args.verify:
        verify_secrets(args.region)
    elif args.list:
        list_secrets(args.region)
    else:
        setup_secrets(update=args.update, region=args.region)


if __name__ == '__main__':
    main()