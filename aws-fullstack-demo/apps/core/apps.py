"""
Django app configuration for the core application.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Core app configuration."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.core'
    verbose_name = 'Core Application'

    def ready(self):
        """Initialize app when Django starts."""
        # Import signals
        try:
            from . import signals
        except ImportError:
            pass

        # Connect MongoDB signals
        try:
            from mongoengine import signals
            from .models import User, Product
            signals.pre_save.connect(User.pre_save)
            signals.post_save.connect(User.post_save)
            signals.pre_save.connect(Product.pre_save)
            signals.post_save.connect(Product.post_save)
        except Exception as e:
            print(f"Warning: Could not connect MongoDB signals: {e}")