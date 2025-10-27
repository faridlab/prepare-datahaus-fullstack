"""
Django app configuration for the shared application.

This module contains the Django app configuration for the shared app,
which provides utilities and shared functionality.
"""
from django.apps import AppConfig


class SharedConfig(AppConfig):
    """Django application configuration for the shared app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.shared"
    verbose_name = "Shared"

    def ready(self) -> None:
        """
        Perform initialization tasks when the app is ready.

        This method is called when the Django application registry is fully populated.
        """
        pass