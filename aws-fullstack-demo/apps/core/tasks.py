"""
Background tasks using SQS for asynchronous processing.
"""

import json
import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from django.conf import settings
from django.core.mail import send_mail
from .aws_utils import sqs_manager, redis_manager
from .models import User, Product

logger = logging.getLogger(__name__)


class BaseTask:
    """Base class for background tasks."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        self.task_type = task_type
        self.data = data
        self.created_at = datetime.now(timezone.utc)
        self.attempts = 0
        self.max_attempts = 3

    def to_dict(self) -> Dict[str, Any]:
        """Convert task to dictionary for SQS."""
        return {
            'task_type': self.task_type,
            'data': self.data,
            'created_at': self.created_at.isoformat(),
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
        }

    @classmethod
    def from_dict(cls, task_dict: Dict[str, Any]) -> 'BaseTask':
        """Create task from dictionary."""
        task_type = task_dict['task_type']
        data = task_dict['data']

        # Create appropriate task instance based on type
        task_classes = {
            'send_welcome_email': SendWelcomeEmailTask,
            'send_password_reset': SendPasswordResetTask,
            'sync_product_data': SyncProductDataTask,
            'generate_report': GenerateReportTask,
            'cleanup_temp_files': CleanupTempFilesTask,
        }

        task_class = task_classes.get(task_type, cls)
        task = task_class(task_type, data)
        task.created_at = datetime.fromisoformat(task_dict['created_at'])
        task.attempts = task_dict.get('attempts', 0)
        task.max_attempts = task_dict.get('max_attempts', 3)

        return task

    def execute(self) -> Dict[str, Any]:
        """Execute the task. Override in subclasses."""
        return {'status': 'completed', 'message': 'Task completed'}

    def can_retry(self) -> bool:
        """Check if task can be retried."""
        return self.attempts < self.max_attempts

    def increment_attempts(self):
        """Increment attempt count."""
        self.attempts += 1


class SendWelcomeEmailTask(BaseTask):
    """Task to send welcome email to new users."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        super().__init__(task_type, data)
        self.user_id = data.get('user_id')
        self.email = data.get('email')
        self.user_name = data.get('user_name')

    def execute(self) -> Dict[str, Any]:
        """Send welcome email."""
        try:
            if not self.email:
                raise ValueError("Email is required for welcome email")

            subject = "Welcome to Our Platform!"
            message = f"""
            Hello {self.user_name or 'there'},

            Welcome to our platform! We're excited to have you on board.

            Your account has been successfully created and you can now start using our services.

            If you have any questions, please don't hesitate to contact our support team.

            Best regards,
            The Team
            """

            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[self.email],
                fail_silently=False,
            )

            logger.info(f"Welcome email sent to {self.email}")
            return {
                'status': 'completed',
                'message': f'Welcome email sent to {self.email}',
                'user_id': self.user_id,
                'email': self.email
            }

        except Exception as e:
            logger.error(f"Failed to send welcome email: {e}")
            return {
                'status': 'failed',
                'message': f'Failed to send welcome email: {str(e)}',
                'user_id': self.user_id,
                'email': self.email
            }


class SendPasswordResetTask(BaseTask):
    """Task to send password reset email."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        super().__init__(task_type, data)
        self.user_id = data.get('user_id')
        self.email = data.get('email')
        self.reset_token = data.get('reset_token')
        self.user_name = data.get('user_name')

    def execute(self) -> Dict[str, Any]:
        """Send password reset email."""
        try:
            if not self.email or not self.reset_token:
                raise ValueError("Email and reset token are required")

            subject = "Password Reset Request"
            message = f"""
            Hello {self.user_name or 'there'},

            You requested a password reset for your account.

            Click the link below to reset your password:
            {getattr(settings, 'FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={self.reset_token}

            This link will expire in 24 hours.

            If you didn't request this password reset, please ignore this email.

            Best regards,
            The Team
            """

            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[self.email],
                fail_silently=False,
            )

            logger.info(f"Password reset email sent to {self.email}")
            return {
                'status': 'completed',
                'message': f'Password reset email sent to {self.email}',
                'user_id': self.user_id,
                'email': self.email
            }

        except Exception as e:
            logger.error(f"Failed to send password reset email: {e}")
            return {
                'status': 'failed',
                'message': f'Failed to send password reset email: {str(e)}',
                'user_id': self.user_id,
                'email': self.email
            }


class SyncProductDataTask(BaseTask):
    """Task to synchronize product data with external systems."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        super().__init__(task_type, data)
        self.product_id = data.get('product_id')
        self.sync_type = data.get('sync_type', 'full')
        self.target_system = data.get('target_system')

    def execute(self) -> Dict[str, Any]:
        """Synchronize product data."""
        try:
            if not self.product_id:
                raise ValueError("Product ID is required")

            # Get product from database
            product = Product.objects(product_id=self.product_id).first()
            if not product:
                raise ValueError(f"Product {self.product_id} not found")

            # Simulate sync with external system
            logger.info(f"Syncing product {self.product_id} to {self.target_system}")

            # Simulate API call delay
            time.sleep(2)

            # Update last sync timestamp
            sync_key = f"product_sync:{self.product_id}:{self.target_system}"
            redis_manager.set(sync_key, {
                'last_sync': datetime.now(timezone.utc).isoformat(),
                'sync_type': self.sync_type,
                'status': 'success'
            }, timeout=3600)

            logger.info(f"Product {self.product_id} synced successfully")
            return {
                'status': 'completed',
                'message': f'Product {self.product_id} synced to {self.target_system}',
                'product_id': str(self.product_id),
                'sync_type': self.sync_type,
                'target_system': self.target_system
            }

        except Exception as e:
            logger.error(f"Failed to sync product {self.product_id}: {e}")
            return {
                'status': 'failed',
                'message': f'Failed to sync product: {str(e)}',
                'product_id': str(self.product_id) if self.product_id else None,
                'sync_type': self.sync_type,
                'target_system': self.target_system
            }


class GenerateReportTask(BaseTask):
    """Task to generate and email reports."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        super().__init__(task_type, data)
        self.report_type = data.get('report_type')
        self.recipient_email = data.get('recipient_email')
        self.parameters = data.get('parameters', {})

    def execute(self) -> Dict[str, Any]:
        """Generate and send report."""
        try:
            if not self.report_type or not self.recipient_email:
                raise ValueError("Report type and recipient email are required")

            logger.info(f"Generating {self.report_type} report for {self.recipient_email}")

            # Simulate report generation
            time.sleep(3)

            # Generate sample report data
            if self.report_type == 'user_summary':
                total_users = User.objects(is_active=True).count()
                new_users = User.objects(
                    created_at__gte=datetime.now(timezone.utc).replace(hour=0, minute=0, second=0)
                ).count()

                report_data = {
                    'report_type': self.report_type,
                    'generated_at': datetime.now(timezone.utc).isoformat(),
                    'summary': {
                        'total_active_users': total_users,
                        'new_users_today': new_users,
                    }
                }

            elif self.report_type == 'product_summary':
                total_products = Product.objects(status='active').count()
                low_stock_products = Product.objects(
                    status='active',
                    inventory_quantity__lt=10
                ).count()

                report_data = {
                    'report_type': self.report_type,
                    'generated_at': datetime.now(timezone.utc).isoformat(),
                    'summary': {
                        'total_active_products': total_products,
                        'low_stock_products': low_stock_products,
                    }
                }

            else:
                raise ValueError(f"Unknown report type: {self.report_type}")

            # Send report via email
            subject = f"{self.report_type.replace('_', ' ').title()} Report"
            message = f"""
            Hello,

            Your {self.report_type.replace('_', ' ').title()} report has been generated.

            Report Summary:
            {json.dumps(report_data['summary'], indent=2)}

            This is an automated report generated at {report_data['generated_at']}.

            Best regards,
            The Team
            """

            send_mail(
                subject=subject,
                message=message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[self.recipient_email],
                fail_silently=False,
            )

            logger.info(f"Report {self.report_type} sent to {self.recipient_email}")
            return {
                'status': 'completed',
                'message': f'Report {self.report_type} sent to {self.recipient_email}',
                'report_type': self.report_type,
                'recipient_email': self.recipient_email,
                'report_data': report_data
            }

        except Exception as e:
            logger.error(f"Failed to generate report {self.report_type}: {e}")
            return {
                'status': 'failed',
                'message': f'Failed to generate report: {str(e)}',
                'report_type': self.report_type,
                'recipient_email': self.recipient_email
            }


class CleanupTempFilesTask(BaseTask):
    """Task to clean up temporary files."""

    def __init__(self, task_type: str, data: Dict[str, Any]):
        super().__init__(task_type, data)
        self.file_pattern = data.get('file_pattern', '*')
        self.max_age_hours = data.get('max_age_hours', 24)

    def execute(self) -> Dict[str, Any]:
        """Clean up temporary files."""
        try:
            logger.info(f"Cleaning up temporary files with pattern: {self.file_pattern}")

            # Simulate file cleanup
            time.sleep(1)

            # In a real implementation, you would:
            # 1. List files matching the pattern
            # 2. Check file age
            # 3. Delete old files
            # 4. Log deleted files

            cleaned_files = 10  # Simulated count

            logger.info(f"Cleaned up {cleaned_files} temporary files")
            return {
                'status': 'completed',
                'message': f'Cleaned up {cleaned_files} temporary files',
                'file_pattern': self.file_pattern,
                'max_age_hours': self.max_age_hours,
                'cleaned_files': cleaned_files
            }

        except Exception as e:
            logger.error(f"Failed to cleanup temporary files: {e}")
            return {
                'status': 'failed',
                'message': f'Failed to cleanup temporary files: {str(e)}',
                'file_pattern': self.file_pattern,
                'max_age_hours': self.max_age_hours
            }


# Task queue functions
def queue_task(task: BaseTask, delay_seconds: int = 0) -> Optional[str]:
    """
    Queue a task for background processing.

    Args:
        task: Task instance to queue
        delay_seconds: Delay before processing

    Returns:
        Message ID if successful, None otherwise
    """
    message_id = sqs_manager.send_message(task.to_dict(), delay_seconds)
    if message_id:
        logger.info(f"Task {task.task_type} queued with ID: {message_id}")
    else:
        logger.error(f"Failed to queue task {task.task_type}")
    return message_id


def process_email_queue(event, context):
    """
    AWS Lambda handler for processing SQS messages.

    This function is used by the SQS-triggered Lambda function
    to process background tasks.

    Args:
        event: Lambda event containing SQS messages
        context: Lambda context

    Returns:
        Processed messages result
    """
    processed_messages = []
    failed_messages = []

    try:
        for record in event.get('Records', []):
            try:
                # Parse message body
                message_body = json.loads(record['body'])
                task = BaseTask.from_dict(message_body)

                logger.info(f"Processing task: {task.task_type}")

                # Execute task
                result = task.execute()

                if result['status'] == 'completed':
                    logger.info(f"Task {task.task_type} completed successfully")
                    processed_messages.append({
                        'messageId': record['messageId'],
                        'taskId': task.task_type,
                        'result': result
                    })
                else:
                    logger.error(f"Task {task.task_type} failed: {result['message']}")

                    # Retry logic
                    if task.can_retry():
                        task.increment_attempts()
                        logger.info(f"Retrying task {task.task_type} (attempt {task.attempts})")

                        # Re-queue with exponential backoff
                        delay = min(300, 30 * (2 ** task.attempts))  # Max 5 minutes
                        queue_task(task, delay_seconds=delay)
                    else:
                        logger.error(f"Task {task.task_type} exceeded max attempts")
                        failed_messages.append({
                            'messageId': record['messageId'],
                            'taskId': task.task_type,
                            'error': result['message']
                        })

            except Exception as e:
                logger.error(f"Error processing message {record.get('messageId')}: {e}")
                failed_messages.append({
                    'messageId': record.get('messageId'),
                    'error': str(e)
                })

    except Exception as e:
        logger.error(f"Error processing SQS event: {e}")

    return {
        'statusCode': 200,
        'body': json.dumps({
            'processed': len(processed_messages),
            'failed': len(failed_messages),
            'processed_messages': processed_messages,
            'failed_messages': failed_messages,
        }, default=str)
    }


# Task creation helper functions
def send_welcome_email(user_id: str, email: str, user_name: str = None) -> Optional[str]:
    """Queue welcome email task."""
    task = SendWelcomeEmailTask('send_welcome_email', {
        'user_id': user_id,
        'email': email,
        'user_name': user_name
    })
    return queue_task(task)


def send_password_reset(user_id: str, email: str, reset_token: str, user_name: str = None) -> Optional[str]:
    """Queue password reset email task."""
    task = SendPasswordResetTask('send_password_reset', {
        'user_id': user_id,
        'email': email,
        'reset_token': reset_token,
        'user_name': user_name
    })
    return queue_task(task)


def sync_product_data(product_id: str, target_system: str, sync_type: str = 'full') -> Optional[str]:
    """Queue product sync task."""
    task = SyncProductDataTask('sync_product_data', {
        'product_id': product_id,
        'target_system': target_system,
        'sync_type': sync_type
    })
    return queue_task(task)


def generate_report(report_type: str, recipient_email: str, parameters: Dict[str, Any] = None) -> Optional[str]:
    """Queue report generation task."""
    task = GenerateReportTask('generate_report', {
        'report_type': report_type,
        'recipient_email': recipient_email,
        'parameters': parameters or {}
    })
    return queue_task(task)


def cleanup_temp_files(file_pattern: str = '*', max_age_hours: int = 24) -> Optional[str]:
    """Queue cleanup task."""
    task = CleanupTempFilesTask('cleanup_temp_files', {
        'file_pattern': file_pattern,
        'max_age_hours': max_age_hours
    })
    return queue_task(task)