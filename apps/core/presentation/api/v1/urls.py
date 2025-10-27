"""
URL configuration for API v1.

This module contains the URL patterns for the v1 API endpoints.
"""
from django.urls import path

from . import views

app_name = "api_v1"

urlpatterns = [
    # User endpoints
    path("users/", views.UserCreateView.as_view(), name="user-create"),
    path("users/me/", views.user_profile, name="user-profile"),
    path("users/list/", views.list_users, name="user-list"),
]