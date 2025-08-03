"""
Base test classes and utilities for Kaydence & Kaiser API tests.
"""

import json
from django.test import TestCase, TransactionTestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from oauth2_provider.models import Application, AccessToken
from django.utils import timezone
from datetime import timedelta

User = get_user_model()


class BaseAPITestCase(APITestCase):
    """
    Base test case for API endpoints with authentication support.
    """
    
    @classmethod
    def setUpTestData(cls):
        """Set up test data for the test case."""
        # Create OAuth2 application
        cls.application = Application.objects.create(
            name="Test Application",
            user=None,
            client_type=Application.CLIENT_CONFIDENTIAL,
            authorization_grant_type=Application.GRANT_AUTHORIZATION_CODE,
        )
        
        # Create test users
        cls.admin_user = User.objects.create_user(
            username='admin_test',
            email='admin@test.com',
            password='testpass123',
            first_name='Admin',
            last_name='Test',
            is_staff=True,
            is_superuser=True,
            is_verified=True
        )
        
        cls.regular_user = User.objects.create_user(
            username='user_test',
            email='user@test.com',
            password='testpass123',
            first_name='User',
            last_name='Test',
            is_verified=True
        )
        
        cls.unverified_user = User.objects.create_user(
            username='unverified_test',
            email='unverified@test.com',
            password='testpass123',
            first_name='Unverified',
            last_name='Test',
            is_verified=False
        )
    
    def setUp(self):
        """Set up for each test method."""
        self.client = APIClient()
        
        # Create access tokens
        self.admin_token = self.create_access_token(self.admin_user)
        self.user_token = self.create_access_token(self.regular_user)
        self.unverified_token = self.create_access_token(self.unverified_user)
    
    def create_access_token(self, user):
        """Create an access token for a user."""
        return AccessToken.objects.create(
            user=user,
            application=self.application,
            token=f'test-token-{user.id}',
            expires=timezone.now() + timedelta(hours=1),
            scope='read write'
        )
    
    def authenticate_user(self, user_type='regular'):
        """Authenticate a user for API requests."""
        if user_type == 'admin':
            token = self.admin_token
        elif user_type == 'unverified':
            token = self.unverified_token
        else:
            token = self.user_token
        
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token.token}')
    
    def unauthenticate(self):
        """Remove authentication credentials."""
        self.client.credentials()
    
    def assertAPIResponse(self, response, expected_status=status.HTTP_200_OK, 
                         expected_success=True, check_data=True):
        """
        Assert API response format and status.
        """
        self.assertEqual(response.status_code, expected_status)
        
        # Parse JSON response
        try:
            data = response.json()
        except json.JSONDecodeError:
            self.fail(f"Response is not valid JSON: {response.content}")
        
        # Check response structure
        self.assertIn('success', data)
        self.assertEqual(data['success'], expected_success)
        
        if expected_success:
            self.assertIn('message', data)
            if check_data:
                self.assertIn('data', data)
        else:
            self.assertIn('message', data)
            # Error responses may have error_code and errors fields
        
        return data
    
    def assertPaginatedResponse(self, response, expected_status=status.HTTP_200_OK):
        """
        Assert paginated API response format.
        """
        data = self.assertAPIResponse(response, expected_status)
        
        # Check pagination fields
        self.assertIn('count', data)
        self.assertIn('results', data)
        self.assertIsInstance(data['results'], list)
        
        return data
    
    def create_test_data(self):
        """Override in subclasses to create test-specific data."""
        pass


class AuthenticationTestMixin:
    """
    Mixin for testing authentication requirements.
    """
    
    def test_unauthenticated_access(self):
        """Test that unauthenticated requests are rejected."""
        self.unauthenticate()
        response = self.client.get(self.url)
        self.assertAPIResponse(
            response, 
            expected_status=status.HTTP_401_UNAUTHORIZED,
            expected_success=False
        )
    
    def test_invalid_token(self):
        """Test that invalid tokens are rejected."""
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalid-token')
        response = self.client.get(self.url)
        self.assertAPIResponse(
            response,
            expected_status=status.HTTP_401_UNAUTHORIZED,
            expected_success=False
        )


class AdminRequiredTestMixin:
    """
    Mixin for testing admin-only endpoints.
    """
    
    def test_regular_user_access_denied(self):
        """Test that regular users cannot access admin endpoints."""
        self.authenticate_user('regular')
        response = self.client.get(self.url)
        self.assertAPIResponse(
            response,
            expected_status=status.HTTP_403_FORBIDDEN,
            expected_success=False
        )
    
    def test_admin_user_access_allowed(self):
        """Test that admin users can access admin endpoints."""
        self.authenticate_user('admin')
        response = self.client.get(self.url)
        # Should not be forbidden (may be 200, 404, etc. depending on endpoint)
        self.assertNotEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class PaginationTestMixin:
    """
    Mixin for testing pagination functionality.
    """
    
    def test_pagination_default(self):
        """Test default pagination."""
        response = self.client.get(self.url)
        data = self.assertPaginatedResponse(response)
        
        # Check default page size
        self.assertLessEqual(len(data['results']), 20)  # Default page size
    
    def test_pagination_custom_page_size(self):
        """Test custom page size."""
        response = self.client.get(f"{self.url}?page_size=5")
        data = self.assertPaginatedResponse(response)
        
        # Should respect custom page size
        self.assertLessEqual(len(data['results']), 5)
    
    def test_pagination_invalid_page(self):
        """Test invalid page number."""
        response = self.client.get(f"{self.url}?page=999999")
        self.assertAPIResponse(
            response,
            expected_status=status.HTTP_404_NOT_FOUND,
            expected_success=False
        )


class FilteringTestMixin:
    """
    Mixin for testing filtering functionality.
    """
    
    def test_filtering_basic(self):
        """Test basic filtering functionality."""
        # Override in subclasses with specific filter tests
        pass


class SearchTestMixin:
    """
    Mixin for testing search functionality.
    """
    
    def test_search_empty_query(self):
        """Test search with empty query."""
        response = self.client.get(f"{self.url}?q=")
        # Should handle empty query gracefully
        self.assertIn(response.status_code, [
            status.HTTP_200_OK,
            status.HTTP_400_BAD_REQUEST
        ])
    
    def test_search_valid_query(self):
        """Test search with valid query."""
        response = self.client.get(f"{self.url}?q=test")
        data = self.assertPaginatedResponse(response)
        
        # Should return search results
        self.assertIsInstance(data['results'], list)


class APITestRunner:
    """
    Utility class for running comprehensive API tests.
    """
    
    @staticmethod
    def run_endpoint_tests(test_case, endpoint_url, methods=None):
        """
        Run standard tests for an API endpoint.
        """
        if methods is None:
            methods = ['GET']
        
        results = {}
        
        for method in methods:
            try:
                if method == 'GET':
                    response = test_case.client.get(endpoint_url)
                elif method == 'POST':
                    response = test_case.client.post(endpoint_url, {})
                elif method == 'PUT':
                    response = test_case.client.put(endpoint_url, {})
                elif method == 'PATCH':
                    response = test_case.client.patch(endpoint_url, {})
                elif method == 'DELETE':
                    response = test_case.client.delete(endpoint_url)
                else:
                    continue
                
                results[method] = {
                    'status_code': response.status_code,
                    'success': response.status_code < 500
                }
            except Exception as e:
                results[method] = {
                    'status_code': 500,
                    'success': False,
                    'error': str(e)
                }
        
        return results
