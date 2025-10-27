#!/usr/bin/env python3
"""
Local testing script for the AWS Full Stack Django application.
"""

import os
import sys
import json
import time
import subprocess
import requests
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings.testing')

import django
django.setup()

from django.test import TestCase, Client
from django.core.management import execute_from_command_line


class LocalTester:
    """Local testing utility class."""

    def __init__(self):
        self.base_url = 'http://localhost:8000'
        self.client = Client()
        self.test_results = []

    def log(self, message: str, level: str = "INFO"):
        """Log test messages."""
        prefix = {
            "INFO": "📋",
            "SUCCESS": "✅",
            "ERROR": "❌",
            "WARNING": "⚠️"
        }.get(level, "📋")
        print(f"{prefix} {message}")

    def run_django_tests(self):
        """Run Django test suite."""
        self.log("Running Django test suite...")
        try:
            result = subprocess.run([
                sys.executable, 'manage.py', 'test',
                '--verbosity=2',
                '--failfast'
            ], cwd=project_root, capture_output=True, text=True)

            if result.returncode == 0:
                self.log("Django tests passed!", "SUCCESS")
                return True
            else:
                self.log("Django tests failed!", "ERROR")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                return False
        except Exception as e:
            self.log(f"Error running Django tests: {e}", "ERROR")
            return False

    def test_database_connection(self):
        """Test MongoDB connection."""
        self.log("Testing MongoDB connection...")
        try:
            from mongoengine import connection
            db = connection.get_db()
            if db:
                self.log("MongoDB connection successful!", "SUCCESS")
                return True
            else:
                self.log("MongoDB connection failed!", "ERROR")
                return False
        except Exception as e:
            self.log(f"MongoDB connection error: {e}", "ERROR")
            return False

    def test_redis_connection(self):
        """Test Redis connection."""
        self.log("Testing Redis connection...")
        try:
            from django.core.cache import cache
            cache.set('test_key', 'test_value', 10)
            value = cache.get('test_key')
            if value == 'test_value':
                cache.delete('test_key')
                self.log("Redis connection successful!", "SUCCESS")
                return True
            else:
                self.log("Redis connection failed!", "ERROR")
                return False
        except Exception as e:
            self.log(f"Redis connection error: {e}", "ERROR")
            return False

    def test_health_check(self):
        """Test health check endpoint."""
        self.log("Testing health check endpoint...")
        try:
            response = self.client.get('/health/')
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'healthy':
                    self.log("Health check passed!", "SUCCESS")
                    return True
                else:
                    self.log(f"Health check returned: {data.get('status')}", "WARNING")
                    return False
            else:
                self.log(f"Health check failed with status: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Health check error: {e}", "ERROR")
            return False

    def test_system_info(self):
        """Test system info endpoint."""
        self.log("Testing system info endpoint...")
        try:
            response = self.client.get('/api/v1/system/info/')
            if response.status_code == 200:
                data = response.json()
                required_fields = ['name', 'version', 'features', 'endpoints']
                missing_fields = [field for field in required_fields if field not in data]

                if not missing_fields:
                    self.log("System info endpoint working!", "SUCCESS")
                    return True
                else:
                    self.log(f"System info missing fields: {missing_fields}", "WARNING")
                    return False
            else:
                self.log(f"System info failed with status: {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"System info error: {e}", "ERROR")
            return False

    def test_user_registration(self):
        """Test user registration."""
        self.log("Testing user registration...")
        try:
            response = self.client.post('/api/v1/auth/register/', {
                'email': 'test@example.com',
                'password': 'TestPass123!',
                'confirm_password': 'TestPass123!',
                'profile': {
                    'first_name': 'Test',
                    'last_name': 'User'
                }
            }, content_type='application/json')

            if response.status_code == 201:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.log("User registration successful!", "SUCCESS")
                    return data
                else:
                    self.log("User registration response missing tokens", "WARNING")
                    return False
            else:
                self.log(f"User registration failed with status: {response.status_code}", "ERROR")
                print("Response:", response.json())
                return False
        except Exception as e:
            self.log(f"User registration error: {e}", "ERROR")
            return False

    def test_user_login(self):
        """Test user login."""
        self.log("Testing user login...")
        try:
            response = self.client.post('/api/v1/auth/login/', {
                'email': 'test@example.com',
                'password': 'TestPass123!'
            }, content_type='application/json')

            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'refresh_token' in data:
                    self.log("User login successful!", "SUCCESS")
                    return data
                else:
                    self.log("User login response missing tokens", "WARNING")
                    return False
            else:
                self.log(f"User login failed with status: {response.status_code}", "ERROR")
                print("Response:", response.json())
                return False
        except Exception as e:
            self.log(f"User login error: {e}", "ERROR")
            return False

    def test_product_crud(self, auth_token: str = None):
        """Test product CRUD operations."""
        self.log("Testing product CRUD operations...")
        try:
            headers = {}
            if auth_token:
                headers['HTTP_AUTHORIZATION'] = f'Bearer {auth_token}'

            # Create product
            product_data = {
                'sku': 'TEST-001',
                'name': 'Test Product',
                'price': '29.99',
                'description': 'A test product',
                'category': 'Test Category'
            }

            response = self.client.post(
                '/api/v1/products/',
                json.dumps(product_data),
                content_type='application/json',
                **headers
            )

            if response.status_code == 201:
                product = response.json()
                product_id = product.get('product_id')
                self.log("Product creation successful!", "SUCCESS")

                # Get product
                response = self.client.get(f'/api/v1/products/{product_id}/', **headers)
                if response.status_code == 200:
                    self.log("Product retrieval successful!", "SUCCESS")

                    # Update product
                    update_data = {'name': 'Updated Test Product'}
                    response = self.client.patch(
                        f'/api/v1/products/{product_id}/',
                        json.dumps(update_data),
                        content_type='application/json',
                        **headers
                    )
                    if response.status_code == 200:
                        self.log("Product update successful!", "SUCCESS")

                        # Delete product
                        response = self.client.delete(f'/api/v1/products/{product_id}/', **headers)
                        if response.status_code == 204:
                            self.log("Product deletion successful!", "SUCCESS")
                            return True
                        else:
                            self.log(f"Product deletion failed: {response.status_code}", "ERROR")
                    else:
                        self.log(f"Product update failed: {response.status_code}", "ERROR")
                else:
                    self.log(f"Product retrieval failed: {response.status_code}", "ERROR")
            else:
                self.log(f"Product creation failed: {response.status_code}", "ERROR")
                print("Response:", response.json())

            return False
        except Exception as e:
            self.log(f"Product CRUD error: {e}", "ERROR")
            return False

    def test_background_tasks(self, auth_token: str = None):
        """Test background task creation."""
        self.log("Testing background task creation...")
        try:
            headers = {}
            if auth_token:
                headers['HTTP_AUTHORIZATION'] = f'Bearer {auth_token}'

            task_data = {
                'task_type': 'cleanup_temp_files',
                'parameters': {
                    'file_pattern': '*.tmp',
                    'max_age_hours': 1
                }
            }

            response = self.client.post(
                '/api/v1/tasks/',
                json.dumps(task_data),
                content_type='application/json',
                **headers
            )

            if response.status_code == 201:
                data = response.json()
                if 'task_id' in data:
                    self.log("Background task creation successful!", "SUCCESS")
                    return True
                else:
                    self.log("Background task response missing task_id", "WARNING")
                    return False
            else:
                self.log(f"Background task creation failed: {response.status_code}", "ERROR")
                print("Response:", response.json())
                return False
        except Exception as e:
            self.log(f"Background task error: {e}", "ERROR")
            return False

    def run_all_tests(self):
        """Run all tests."""
        self.log("Starting local test suite...")
        self.log("="*50)

        total_tests = 0
        passed_tests = 0

        # Test basic connectivity
        tests = [
            ('Database Connection', self.test_database_connection),
            ('Redis Connection', self.test_redis_connection),
            ('Django Tests', self.run_django_tests),
            ('Health Check', self.test_health_check),
            ('System Info', self.test_system_info),
        ]

        for test_name, test_func in tests:
            total_tests += 1
            if test_func():
                passed_tests += 1

        # Test authentication-dependent features
        auth_token = None
        registration_result = self.test_user_registration()
        if registration_result:
            total_tests += 1
            passed_tests += 1
            auth_token = registration_result.get('access_token')

            # Test login
            login_result = self.test_user_login()
            if login_result:
                total_tests += 1
                passed_tests += 1
                auth_token = login_result.get('access_token')

            # Test product CRUD
            total_tests += 1
            if self.test_product_crud(auth_token):
                passed_tests += 1

            # Test background tasks
            total_tests += 1
            if self.test_background_tasks(auth_token):
                passed_tests += 1

        # Print results
        self.log("="*50)
        self.log(f"Test Results: {passed_tests}/{total_tests} passed",
                "SUCCESS" if passed_tests == total_tests else "WARNING")

        if passed_tests == total_tests:
            self.log("All tests passed! 🎉", "SUCCESS")
        else:
            failed_tests = total_tests - passed_tests
            self.log(f"{failed_tests} test(s) failed!", "ERROR")

        return passed_tests == total_tests


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Run local tests for AWS Full Stack Django')
    parser.add_argument('--database-only', action='store_true', help='Test database connections only')
    parser.add_argument('--api-only', action='store_true', help='Test API endpoints only')
    parser.add_argument('--full', action='store_true', help='Run full test suite (default)')

    args = parser.parse_args()

    tester = LocalTester()

    if args.database_only:
        tester.test_database_connection()
        tester.test_redis_connection()
    elif args.api_only:
        # Test API endpoints (requires running server)
        try:
            response = requests.get(f"{tester.base_url}/health/", timeout=5)
            if response.status_code == 200:
                tester.run_all_tests()
            else:
                print("❌ Server is not responding correctly. Please start the server first.")
        except requests.exceptions.RequestException:
            print("❌ Server is not running. Please start the server with: python manage.py runserver")
    else:
        # Run full test suite
        tester.run_all_tests()


if __name__ == '__main__':
    main()