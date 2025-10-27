"""
Django REST Framework views for the core application.
"""

import uuid
import json
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse
from django.core.cache import cache
from django.conf import settings

from .models import User, Product
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserSerializer,
    UserUpdateSerializer, PasswordChangeSerializer,
    PasswordResetRequestSerializer, PasswordResetConfirmSerializer,
    ProductSerializer, ProductCreateSerializer, TaskSerializer,
    HealthCheckSerializer, SystemInfoSerializer
)
from .tasks import (
    send_welcome_email, send_password_reset, sync_product_data,
    generate_report, cleanup_temp_files
)
from .aws_utils import check_aws_services, check_rate_limit
from apps.shared.exceptions import APIError, ValidationError


class IsAdminUser(permissions.BasePermission):
    """Custom permission to only allow admin users."""

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class IsOwnerOrAdmin(permissions.BasePermission):
    """Custom permission to only allow owners or admin users."""

    def has_object_permission(self, request, view, obj):
        return bool(
            request.user and (
                request.user.is_staff or
                (hasattr(obj, 'user_id') and obj.user_id == request.user.user_id) or
                (hasattr(obj, 'email') and obj.email == request.user.email)
            )
        )


class UserRegistrationView(generics.CreateAPIView):
    """API endpoint for user registration."""
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Register a new user."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Rate limiting
        client_ip = self._get_client_ip(request)
        if not check_rate_limit(f"register:{client_ip}", 5, 3600):  # 5 registrations per hour
            return Response(
                {"error": "Too many registration attempts. Please try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        # Create user
        user = serializer.save()

        # Queue welcome email
        send_welcome_email(
            user_id=str(user.user_id),
            email=user.email,
            user_name=user.profile.full_name if user.profile else None
        )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token

        return Response({
            'user': UserSerializer(user).data,
            'access_token': str(access_token),
            'refresh_token': str(refresh),
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0]
        return request.META.get('REMOTE_ADDR', 'unknown')


class UserLoginView(generics.CreateAPIView):
    """API endpoint for user login."""
    serializer_class = UserLoginSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Authenticate user and return tokens."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data['user']

        # Update last login
        user.update_last_login()

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token

        # Store refresh token for user
        user.add_refresh_token(str(refresh))

        return Response({
            'user': UserSerializer(user).data,
            'access_token': str(access_token),
            'refresh_token': str(refresh),
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)


class UserLogoutView(generics.DestroyAPIView):
    """API endpoint for user logout."""
    permission_classes = [permissions.IsAuthenticated]

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        """Logout user and revoke tokens."""
        try:
            # Get refresh token from request
            refresh_token = request.data.get('refresh_token')
            if refresh_token:
                # Remove from user's token list
                request.user.remove_refresh_token(refresh_token)

                # Blacklist token
                token = RefreshToken(refresh_token)
                token.blacklist()

            return Response({'message': 'Logout successful'}, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {'error': 'Logout failed', 'details': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class UserProfileView(generics.RetrieveUpdateAPIView):
    """API endpoint for user profile."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self) -> User:
        """Get current user."""
        return self.request.user

    def update(self, request: Request, *args, **kwargs) -> Response:
        """Update user profile."""
        instance = self.get_object()
        serializer = UserUpdateSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        # Only allow updating own profile unless admin
        if not request.user.is_staff and instance.user_id != request.user.user_id:
            return Response(
                {"error": "You can only update your own profile"},
                status=status.HTTP_403_FORBIDDEN
            )

        updated_user = serializer.save()
        return Response({
            'user': UserSerializer(updated_user).data,
            'message': 'Profile updated successfully'
        })


class PasswordChangeView(generics.UpdateAPIView):
    """API endpoint for password change."""
    serializer_class = PasswordChangeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def update(self, request: Request, *args, **kwargs) -> Response:
        """Change user password."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save()

        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class PasswordResetView(generics.CreateAPIView):
    """API endpoint for password reset request."""
    serializer_class = PasswordResetRequestSerializer
    permission_classes = [permissions.AllowAny]

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Request password reset."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        user = User.objects(email=email).first()

        if user:
            # Generate reset token (in real implementation, use proper token generation)
            reset_token = str(uuid.uuid4())

            # Cache token with 24-hour expiry
            cache.set(f"reset_token:{reset_token}", str(user.user_id), 86400)

            # Queue password reset email
            send_password_reset(
                user_id=str(user.user_id),
                email=user.email,
                reset_token=reset_token,
                user_name=user.profile.full_name if user.profile else None
            )

        # Always return success to prevent email enumeration
        return Response({
            'message': 'If an account with this email exists, a password reset link has been sent'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(generics.UpdateAPIView):
    """API endpoint for password reset confirmation."""
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [permissions.AllowAny]

    def update(self, request: Request, *args, **kwargs) -> Response:
        """Reset password with token."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        token = serializer.validated_data['token']
        new_password = serializer.validated_data['new_password']

        # Verify token and get user ID
        user_id = cache.get(f"reset_token:{token}")
        if not user_id:
            return Response(
                {'error': 'Invalid or expired reset token'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Find user
        user = User.objects(user_id=user_id).first()
        if not user:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Reset password
        user.set_password(new_password)

        # Clear token
        cache.delete(f"reset_token:{token}")

        return Response({
            'message': 'Password reset successful'
        }, status=status.HTTP_200_OK)


class ProductListCreateView(generics.ListCreateAPIView):
    """API endpoint for product list and creation."""
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        """Return appropriate serializer based on request method."""
        if self.request.method == 'POST':
            return ProductCreateSerializer
        return ProductSerializer

    def get_queryset(self):
        """Get filtered product queryset."""
        queryset = Product.objects.all()

        # Filter by status
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # Filter by category
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)

        # Search by name
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)

        return queryset

    def list(self, request: Request, *args, **kwargs) -> Response:
        """List products with caching."""
        # Generate cache key
        cache_key = f"products:{hash(str(request.query_params))}"

        # Try to get from cache
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(cached_data)

        # Get products
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response_data = self.get_paginated_response(serializer.data).data
        else:
            serializer = self.get_serializer(queryset, many=True)
            response_data = serializer.data

        # Cache for 5 minutes
        cache.set(cache_key, response_data, 300)

        return Response(response_data)

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Create a new product."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = serializer.save()

        # Clear product cache
        cache.delete_many([key for key in cache.keys() if key.startswith('products:')])

        return Response(
            ProductSerializer(product).data,
            status=status.HTTP_201_CREATED
        )


class ProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """API endpoint for product detail."""
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'product_id'

    def get_queryset(self):
        """Get product queryset."""
        return Product.objects.all()

    def retrieve(self, request: Request, *args, **kwargs) -> Response:
        """Get product details."""
        product = self.get_object()

        # Increment view count
        product.increment_view_count()

        return Response(ProductSerializer(product).data)

    def update(self, request: Request, *args, **kwargs) -> Response:
        """Update product."""
        product = self.get_object()

        # Check permissions (only creator or admin can update)
        if not request.user.is_staff and (
            not product.created_by or product.created_by.user_id != request.user.user_id
        ):
            return Response(
                {'error': 'You can only update your own products'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(product, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_product = serializer.save()

        # Clear cache
        cache.delete_many([key for key in cache.keys() if key.startswith('products:')])

        return Response(ProductSerializer(updated_product).data)

    def destroy(self, request: Request, *args, **kwargs) -> Response:
        """Delete product."""
        product = self.get_object()

        # Check permissions (only creator or admin can delete)
        if not request.user.is_staff and (
            not product.created_by or product.created_by.user_id != request.user.user_id
        ):
            return Response(
                {'error': 'You can only delete your own products'},
                status=status.HTTP_403_FORBIDDEN
            )

        product.delete()

        # Clear cache
        cache.delete_many([key for key in cache.keys() if key.startswith('products:')])

        return Response({'message': 'Product deleted successfully'}, status=status.HTTP_204_NO_CONTENT)


class TaskCreateView(generics.CreateAPIView):
    """API endpoint for creating background tasks."""
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request: Request, *args, **kwargs) -> Response:
        """Create and queue a background task."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_data = serializer.validated_data
        task_type = task_data.pop('task_type')
        delay_seconds = task_data.pop('delay_seconds', 0)

        # Create and queue task based on type
        task_id = None

        if task_type == 'send_welcome_email':
            task_id = send_welcome_email(**task_data, delay_seconds=delay_seconds)

        elif task_type == 'send_password_reset':
            task_id = send_password_reset(**task_data, delay_seconds=delay_seconds)

        elif task_type == 'sync_product_data':
            task_id = sync_product_data(**task_data, delay_seconds=delay_seconds)

        elif task_type == 'generate_report':
            task_id = generate_report(**task_data, delay_seconds=delay_seconds)

        elif task_type == 'cleanup_temp_files':
            task_id = cleanup_temp_files(**task_data, delay_seconds=delay_seconds)

        if task_id:
            return Response({
                'message': f'Task {task_type} queued successfully',
                'task_id': task_id,
                'task_type': task_type
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'error': 'Failed to queue task'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def system_info(request: Request) -> Response:
    """Get system information and available features."""
    serializer = SystemInfoSerializer({})
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def aws_health_check(request: Request) -> Response:
    """Check AWS services health."""
    try:
        health_status = check_aws_services()

        # Determine overall health
        if all(status == 'healthy' for status in health_status.values()):
            overall_status = 'healthy'
        elif any(status == 'unhealthy' for status in health_status.values()):
            overall_status = 'unhealthy'
        else:
            overall_status = 'degraded'

        return Response({
            'status': overall_status,
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'services': health_status,
            'environment': getattr(settings, 'ENVIRONMENT', 'unknown')
        })

    except Exception as e:
        return Response({
            'status': 'error',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def refresh_token(request: Request) -> Response:
    """Refresh JWT token."""
    try:
        refresh_token = request.data.get('refresh_token')
        if not refresh_token:
            return Response(
                {'error': 'Refresh token is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Verify refresh token belongs to user
        if refresh_token not in request.user.refresh_tokens:
            return Response(
                {'error': 'Invalid refresh token'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Generate new tokens
        token = RefreshToken(refresh_token)
        new_refresh = RefreshToken.for_user(request.user)
        access_token = new_refresh.access_token

        # Remove old token and add new one
        request.user.remove_refresh_token(refresh_token)
        request.user.add_refresh_token(str(new_refresh))

        return Response({
            'access_token': str(access_token),
            'refresh_token': str(new_refresh),
            'message': 'Token refreshed successfully'
        })

    except Exception as e:
        return Response(
            {'error': 'Token refresh failed', 'details': str(e)},
            status=status.HTTP_401_UNAUTHORIZED
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_stats(request: Request) -> Response:
    """Get current user statistics."""
    try:
        user = request.user

        # User products count
        products_count = Product.objects(created_by=user).count()
        active_products_count = Product.objects(created_by=user, status='active').count()

        # Recent activity
        recent_logins = user.login_count
        last_login = user.last_login.isoformat() if user.last_login else None

        stats = {
            'user_id': str(user.user_id),
            'email': user.email,
            'created_at': user.created_at.isoformat() if user.created_at else None,
            'statistics': {
                'total_products': products_count,
                'active_products': active_products_count,
                'recent_logins': recent_logins,
                'last_login': last_login,
                'is_verified': user.is_verified,
                'role': user.role
            }
        }

        return Response(stats)

    except Exception as e:
        return Response(
            {'error': 'Failed to get user stats', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )