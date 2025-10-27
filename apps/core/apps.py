"""
Django app configuration for the core application.

This module contains the Django app configuration for the core app,
which handles the main domain logic.
"""
from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Django application configuration for the core app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Core"

    def ready(self) -> None:
        """
        Perform initialization tasks when the app is ready.

        This method is called when the Django application registry is fully populated.
        """
        # Import signal handlers if needed
        try:
            from .infrastructure.messaging import tasks  # noqa: F401
        except ImportError:
            pass  # Celery might not be available in all environments