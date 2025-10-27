"""
Django REST Framework serializers for the core application.
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from .models import User, Product, Address, UserProfile
from .aws_utils import check_aws_services


class AddressSerializer(serializers.Serializer):
    """Serializer for Address embedded document."""
    street = serializers.CharField(max_length=200)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=20)
    country = serializers.CharField(max_length=100)
    is_primary = serializers.BooleanField(default=False)


class UserProfileSerializer(serializers.Serializer):
    """Serializer for UserProfile embedded document."""
    first_name = serializers.CharField(max_length=50, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=50, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    date_of_birth = serializers.DateTimeField(required=False, allow_null=True)
    bio = serializers.CharField(max_length=500, required=False, allow_blank=True)
    avatar_url = serializers.URLField(required=False, allow_blank=True)
    addresses = AddressSerializer(many=True, required=False)
    preferences = serializers.DictField(required=False)

    def validate(self, data):
        """Validate profile data."""
        # Ensure at least one field is provided
        if not data:
            raise ValidationError("At least one profile field must be provided")

        return data


class UserRegistrationSerializer(serializers.Serializer):
    """Serializer for user registration."""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        min_length=8,
        write_only=True,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    profile = UserProfileSerializer(required=False)

    def validate_email(self, value):
        """Validate email uniqueness."""
        email = value.lower().strip()
        if User.objects(email=email).first():
            raise serializers.ValidationError("User with this email already exists")
        return email

    def validate(self, data):
        """Validate registration data."""
        password = data.get('password')
        confirm_password = data.get('confirm_password')

        if password != confirm_password:
            raise serializers.ValidationError("Passwords do not match")

        return data

    def create(self, validated_data):
        """Create new user."""
        profile_data = validated_data.pop('profile', None)
        email = validated_data.pop('email')
        password = validated_data.pop('confirm_password')

        # Create user
        user = User.create_user(email=email, password=password)

        # Set profile if provided
        if profile_data:
            user.update_profile(profile_data)

        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login."""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, data):
        """Validate login credentials."""
        email = data.get('email').lower().strip()
        password = data.get('password')

        # Find user by email
        user = User.objects(email=email).first()
        if not user:
            raise serializers.ValidationError("Invalid email or password")

        # Check password
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid email or password")

        # Check if user is active
        if not user.is_active:
            raise serializers.ValidationError("Account is deactivated")

        data['user'] = user
        return data


class UserSerializer(serializers.Serializer):
    """Serializer for user data."""
    user_id = serializers.UUIDField(read_only=True)
    email = serializers.EmailField(read_only=True)
    profile = UserProfileSerializer(read_only=True)
    is_active = serializers.BooleanField(read_only=True)
    is_verified = serializers.BooleanField(read_only=True)
    role = serializers.CharField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    last_login = serializers.DateTimeField(read_only=True)
    login_count = serializers.IntegerField(read_only=True)

    def to_representation(self, instance):
        """Convert user instance to representation."""
        data = instance.to_dict()
        return data


class UserUpdateSerializer(serializers.Serializer):
    """Serializer for updating user profile."""
    profile = UserProfileSerializer(required=False)
    role = serializers.ChoiceField(
        choices=['user', 'admin', 'moderator'],
        required=False
    )
    is_active = serializers.BooleanField(required=False)

    def validate(self, data):
        """Validate update data."""
        # Only allow role changes for admins
        if 'role' in data and not self.context['request'].user.is_staff:
            raise serializers.ValidationError("Only administrators can change user roles")

        # Only allow activation/deactivation for admins
        if 'is_active' in data and not self.context['request'].user.is_staff:
            raise serializers.ValidationError("Only administrators can activate/deactivate users")

        return data

    def update(self, instance, validated_data):
        """Update user instance."""
        profile_data = validated_data.pop('profile', None)
        role = validated_data.pop('role', None)
        is_active = validated_data.pop('is_active', None)

        # Update profile
        if profile_data:
            instance.update_profile(profile_data)

        # Update role (admin only)
        if role is not None:
            instance.role = role

        # Update active status (admin only)
        if is_active is not None:
            instance.is_active = is_active

        # Save changes
        instance.save()

        return instance


class PasswordChangeSerializer(serializers.Serializer):
    """Serializer for password change."""
    current_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        min_length=8,
        write_only=True,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate_current_password(self, value):
        """Validate current password."""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect")
        return value

    def validate(self, data):
        """Validate password change data."""
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')

        if new_password != confirm_password:
            raise serializers.ValidationError("New passwords do not match")

        return data

    def save(self):
        """Change user password."""
        user = self.context['request'].user
        new_password = self.validated_data['new_password']
        user.set_password(new_password)
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request."""
    email = serializers.EmailField(required=True)

    def validate_email(self, value):
        """Validate email exists."""
        email = value.lower().strip()
        user = User.objects(email=email).first()
        if not user:
            raise serializers.ValidationError("No user found with this email address")
        return email


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation."""
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True,
        min_length=8,
        write_only=True,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )

    def validate(self, data):
        """Validate password reset data."""
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')

        if new_password != confirm_password:
            raise serializers.ValidationError("Passwords do not match")

        # Validate token (in a real implementation, you'd check against stored tokens)
        token = data.get('token')
        if not token or len(token) < 10:
            raise serializers.ValidationError("Invalid reset token")

        return data


class ProductSerializer(serializers.Serializer):
    """Serializer for product data."""
    product_id = serializers.UUIDField(read_only=True)
    sku = serializers.CharField(max_length=50, required=True)
    name = serializers.CharField(max_length=200, required=True)
    description = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    short_description = serializers.CharField(max_length=200, required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=10, decimal_places=2, required=True, min_value=0)
    compare_price = serializers.DecimalField(
        max_digits=10, decimal_places=2, required=False, min_value=0, allow_null=True
    )
    inventory_quantity = serializers.IntegerField(required=True, default=0, min_value=0)
    track_inventory = serializers.BooleanField(default=True)
    allow_backorder = serializers.BooleanField(default=False)
    status = serializers.ChoiceField(
        choices=['active', 'draft', 'archived'],
        default='draft'
    )
    category = serializers.CharField(max_length=100, required=False, allow_blank=True)
    subcategory = serializers.CharField(max_length=100, required=False, allow_blank=True)
    tags = serializers.ListField(
        child=serializers.CharField(max_length=50),
        required=False,
        default=list
    )
    options = serializers.DictField(required=False, default=dict)
    variants = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list
    )
    images = serializers.ListField(
        child=serializers.URLField(),
        required=False,
        default=list
    )
    featured_image = serializers.URLField(required=False, allow_blank=True)
    meta_title = serializers.CharField(max_length=200, required=False, allow_blank=True)
    meta_description = serializers.CharField(max_length=500, required=False, allow_blank=True)
    slug = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def validate_sku(self, value):
        """Validate SKU uniqueness."""
        sku = value.upper().strip()
        instance = getattr(self, 'instance', None)

        # Check if SKU already exists (excluding current instance)
        existing_product = Product.objects(sku=sku).first()
        if existing_product and (not instance or existing_product.product_id != instance.product_id):
            raise serializers.ValidationError("Product with this SKU already exists")

        return sku

    def validate(self, data):
        """Validate product data."""
        compare_price = data.get('compare_price')
        price = data.get('price')

        if compare_price and compare_price < price:
            raise serializers.ValidationError("Compare price must be greater than or equal to regular price")

        return data

    def create(self, validated_data):
        """Create new product."""
        sku = validated_data.pop('sku')
        name = validated_data.pop('name')
        price = validated_data.pop('price')

        return Product.create_product(
            sku=sku,
            name=name,
            price=price,
            **validated_data
        )

    def update(self, instance, validated_data):
        """Update product instance."""
        for key, value in validated_data.items():
            if hasattr(instance, key):
                setattr(instance, key, value)

        instance.save()
        return instance

    def to_representation(self, instance):
        """Convert product instance to representation."""
        return instance.to_dict()


class ProductCreateSerializer(ProductSerializer):
    """Serializer for product creation with additional fields."""
    created_by = serializers.UUIDField(read_only=True)

    def create(self, validated_data):
        """Create product with user association."""
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            user = User.objects(user_id=request.user.user_id).first()
            if user:
                validated_data['created_by'] = user

        return super().create(validated_data)


class TaskSerializer(serializers.Serializer):
    """Serializer for background tasks."""
    task_type = serializers.ChoiceField(
        choices=[
            'send_welcome_email',
            'send_password_reset',
            'sync_product_data',
            'generate_report',
            'cleanup_temp_files'
        ],
        required=True
    )
    recipient_email = serializers.EmailField(required=False)
    user_id = serializers.UUIDField(required=False)
    product_id = serializers.UUIDField(required=False)
    report_type = serializers.ChoiceField(
        choices=['user_summary', 'product_summary'],
        required=False
    )
    parameters = serializers.DictField(required=False, default=dict)
    delay_seconds = serializers.IntegerField(default=0, min_value=0)

    def validate(self, data):
        """Validate task data based on task type."""
        task_type = data.get('task_type')

        if task_type == 'send_welcome_email':
            if not data.get('user_id') or not data.get('recipient_email'):
                raise serializers.ValidationError("user_id and recipient_email are required for welcome email")

        elif task_type == 'send_password_reset':
            if not data.get('user_id') or not data.get('recipient_email'):
                raise serializers.ValidationError("user_id and recipient_email are required for password reset")

        elif task_type == 'sync_product_data':
            if not data.get('product_id') or not data.get('target_system'):
                raise serializers.ValidationError("product_id and target_system are required for product sync")
            if 'target_system' not in data:
                data['target_system'] = 'default'

        elif task_type == 'generate_report':
            if not data.get('report_type') or not data.get('recipient_email'):
                raise serializers.ValidationError("report_type and recipient_email are required for report generation")

        return data


class HealthCheckSerializer(serializers.Serializer):
    """Serializer for health check response."""
    status = serializers.CharField()
    version = serializers.CharField()
    environment = serializers.CharField()
    services = serializers.DictField()
    timestamp = serializers.DateTimeField()


class ServiceHealthSerializer(serializers.Serializer):
    """Serializer for individual service health."""
    service_name = serializers.CharField()
    status = serializers.ChoiceField(choices=['healthy', 'unhealthy', 'degraded', 'not_configured'])
    details = serializers.CharField(required=False, allow_blank=True)
    last_check = serializers.DateTimeField()
    response_time = serializers.FloatField(required=False, allow_null=True)


class SystemInfoSerializer(serializers.Serializer):
    """Serializer for system information."""
    name = serializers.CharField()
    version = serializers.CharField()
    environment = serializers.CharField()
    features = serializers.ListField(child=serializers.CharField())
    endpoints = serializers.DictField()
    documentation = serializers.DictField()
    aws_services = serializers.DictField(read_only=True)

    def __init__(self, *args, **kwargs):
        """Initialize with AWS services status."""
        super().__init__(*args, **kwargs)
        self.fields['aws_services'] = serializers.DictField(
            child=serializers.CharField(),
            read_only=True,
            default=check_aws_services()
        )