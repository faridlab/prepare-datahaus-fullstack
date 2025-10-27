"""
URL configuration for the core application.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'core'

# API endpoints
urlpatterns = [
    # Authentication endpoints
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    path('refresh-token/', views.refresh_token, name='refresh_token'),

    # Password management
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    path('password/reset/', views.PasswordResetView.as_view(), name='password_reset'),
    path('password/reset/confirm/', views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),

    # User profile
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('stats/', views.user_stats, name='user_stats'),

    # Products
    path('products/', views.ProductListCreateView.as_view(), name='product_list_create'),
    path('products/<uuid:product_id>/', views.ProductDetailView.as_view(), name='product_detail'),

    # Background tasks
    path('tasks/', views.TaskCreateView.as_view(), name='task_create'),

    # System information
    path('system/info/', views.system_info, name='system_info'),
    path('system/health/', views.aws_health_check, name='aws_health_check'),
]