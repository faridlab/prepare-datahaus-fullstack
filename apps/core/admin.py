"""
Django admin configuration for the core application.

This module contains Django admin configurations for the core models.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .infrastructure.persistence.models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Django admin configuration for the User model.

    This admin configuration extends Django's base UserAdmin to
    include our custom user fields.
    """

    list_display = (
        "email",
        "name",
        "is_active",
        "is_verified",
        "is_staff",
        "is_superuser",
        "created_at",
        "last_login",
    )
    list_filter = (
        "is_active",
        "is_verified",
        "is_staff",
        "is_superuser",
        "created_at",
        "last_login",
    )
    search_fields = ("email", "name")
    ordering = ("-created_at",)
    readonly_fields = ("id", "created_at", "updated_at", "last_login", "date_joined")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("name",)}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_verified",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (
            "Important dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                    "created_at",
                    "updated_at",
                ),
            },
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "name",
                    "password1",
                    "password2",
                ),
            },
        ),
    )

    def get_queryset(self, request):
        """Get the queryset for the admin list view."""
        return super().get_queryset(request).select_related()

    def get_readonly_fields(self, request, obj=None):
        """Get readonly fields based on object state."""
        if obj:  # editing an existing object
            return self.readonly_fields + ("email",)
        return self.readonly_fields