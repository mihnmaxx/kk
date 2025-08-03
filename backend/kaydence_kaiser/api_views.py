"""
API root views and utilities for Kaydence & Kaiser.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.conf import settings
from django.db import connection
from django.core.cache import cache
from django.utils import timezone
import sys
import platform

from kaydence_kaiser.responses import APIResponse


class APIRootView(APIView):
    """
    API Root endpoint providing information about available API endpoints.
    """
    permission_classes = [permissions.AllowAny]
    
    def get(self, request, format=None):
        """
        Return a list of all available API endpoints.
        """
        api_endpoints = {
            'authentication': {
                'register': request.build_absolute_uri('/api/v1/auth/register/'),
                'login': request.build_absolute_uri('/api/v1/auth/login/'),
                'logout': request.build_absolute_uri('/api/v1/auth/logout/'),
                'me': request.build_absolute_uri('/api/v1/auth/me/'),
                'refresh': request.build_absolute_uri('/api/v1/auth/refresh/'),
            },
            'products': {
                'categories': request.build_absolute_uri('/api/v1/products/categories/'),
                'category_tree': request.build_absolute_uri('/api/v1/products/categories/tree/'),
                'products': request.build_absolute_uri('/api/v1/products/products/'),
                'search': request.build_absolute_uri('/api/v1/products/search/'),
                'featured': request.build_absolute_uri('/api/v1/products/featured/'),
                'filters': request.build_absolute_uri('/api/v1/products/filters/'),
            },
            'gift_boxes': {
                'templates': request.build_absolute_uri('/api/v1/giftboxes/templates/'),
                'variants': request.build_absolute_uri('/api/v1/giftboxes/variants/'),
                'giftboxes': request.build_absolute_uri('/api/v1/giftboxes/giftboxes/'),
                'create': request.build_absolute_uri('/api/v1/giftboxes/create/'),
                'calculate_price': request.build_absolute_uri('/api/v1/giftboxes/calculate-price/'),
            },
            'outfits': {
                'categories': request.build_absolute_uri('/api/v1/outfits/categories/'),
                'outfits': request.build_absolute_uri('/api/v1/outfits/outfits/'),
                'create': request.build_absolute_uri('/api/v1/outfits/create/'),
                'featured': request.build_absolute_uri('/api/v1/outfits/featured/'),
            },
            'orders': {
                'cart': request.build_absolute_uri('/api/v1/orders/cart/current/'),
                'orders': request.build_absolute_uri('/api/v1/orders/orders/'),
                'payments': request.build_absolute_uri('/api/v1/orders/payments/'),
            },
            'blog': {
                'posts': request.build_absolute_uri('/api/v1/blog/'),
            }
        }
        
        api_info = {
            'name': 'Kaydence & Kaiser API',
            'version': 'v1',
            'description': 'API for Kaydence & Kaiser - Premium Children\'s Fashion & Gift Box System',
            'documentation': {
                'swagger': request.build_absolute_uri('/api/docs/'),
                'redoc': request.build_absolute_uri('/api/redoc/'),
                'schema': request.build_absolute_uri('/api/schema/'),
            },
            'endpoints': api_endpoints,
            'features': [
                'Authentication & User Management',
                'Product Catalog with Multilingual Support',
                'Gift Box Customization System',
                'Outfit Builder (3-slot system)',
                'Shopping Cart & Order Management',
                'Advanced Search & Filtering',
                'Blog & Content Management',
                'Real-time Inventory Sync',
                'Payment Integration (PayOS, MoMo, VietQR)',
            ],
            'supported_languages': ['vi', 'en'],
            'current_language': request.LANGUAGE_CODE,
            'timestamp': timezone.now().isoformat(),
        }
        
        return APIResponse.success(
            data=api_info,
            message="Welcome to Kaydence & Kaiser API"
        )


class HealthCheckView(APIView):
    """
    Health check endpoint for monitoring system status.
    """
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """
        Return system health status.
        """
        health_data = {
            'status': 'healthy',
            'timestamp': timezone.now().isoformat(),
            'version': getattr(settings, 'VERSION', '1.0.0'),
            'environment': getattr(settings, 'ENVIRONMENT', 'development'),
            'services': self._check_services(),
            'system_info': self._get_system_info(),
        }
        
        # Determine overall health status
        service_statuses = [service['status'] for service in health_data['services'].values()]
        if 'unhealthy' in service_statuses:
            health_data['status'] = 'unhealthy'
            status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        elif 'degraded' in service_statuses:
            health_data['status'] = 'degraded'
            status_code = status.HTTP_200_OK
        else:
            status_code = status.HTTP_200_OK
        
        return Response(health_data, status=status_code)
    
    def _check_services(self):
        """
        Check the health of various services.
        """
        services = {}
        
        # Database check
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
            services['database'] = {
                'status': 'healthy',
                'message': 'Database connection successful'
            }
        except Exception as e:
            services['database'] = {
                'status': 'unhealthy',
                'message': f'Database connection failed: {str(e)}'
            }
        
        # Cache check
        try:
            cache_key = 'health_check_test'
            cache.set(cache_key, 'test_value', 60)
            cached_value = cache.get(cache_key)
            if cached_value == 'test_value':
                cache.delete(cache_key)
                services['cache'] = {
                    'status': 'healthy',
                    'message': 'Cache is working properly'
                }
            else:
                services['cache'] = {
                    'status': 'degraded',
                    'message': 'Cache read/write test failed'
                }
        except Exception as e:
            services['cache'] = {
                'status': 'unhealthy',
                'message': f'Cache connection failed: {str(e)}'
            }
        
        return services
    
    def _get_system_info(self):
        """
        Get system information.
        """
        return {
            'python_version': sys.version,
            'platform': platform.platform(),
            'django_version': getattr(settings, 'DJANGO_VERSION', 'Unknown'),
            'debug_mode': settings.DEBUG,
        }


class APIVersionView(APIView):
    """
    API version information endpoint.
    """
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """
        Return API version information.
        """
        version_info = {
            'current_version': 'v1',
            'supported_versions': ['v1'],
            'deprecated_versions': [],
            'latest_version': 'v1',
            'version_history': [
                {
                    'version': 'v1',
                    'release_date': '2025-01-01',
                    'status': 'stable',
                    'features': [
                        'Authentication & User Management',
                        'Product Catalog Management',
                        'Gift Box System',
                        'Outfit Builder',
                        'Shopping Cart & Orders',
                        'Advanced Search',
                        'Multilingual Support',
                    ],
                    'breaking_changes': [],
                }
            ],
            'migration_guides': {
                'v1': 'No migration needed - initial version'
            }
        }
        
        return APIResponse.success(
            data=version_info,
            message="API version information"
        )


class APIStatsView(APIView):
    """
    API usage statistics endpoint (admin only).
    """
    permission_classes = [permissions.IsAdminUser]
    
    def get(self, request):
        """
        Return API usage statistics.
        """
        # In production, this would connect to analytics service
        # For now, return mock data
        stats_data = {
            'total_requests': cache.get('api_total_requests', 0),
            'requests_today': cache.get('api_requests_today', 0),
            'active_users': cache.get('api_active_users', 0),
            'popular_endpoints': [
                {'endpoint': '/api/v1/products/products/', 'requests': 1250},
                {'endpoint': '/api/v1/products/search/', 'requests': 890},
                {'endpoint': '/api/v1/products/categories/', 'requests': 650},
                {'endpoint': '/api/v1/auth/login/', 'requests': 420},
                {'endpoint': '/api/v1/giftboxes/templates/', 'requests': 380},
            ],
            'response_times': {
                'average': '120ms',
                'p95': '250ms',
                'p99': '500ms'
            },
            'error_rates': {
                '2xx': 95.2,
                '4xx': 3.8,
                '5xx': 1.0
            }
        }
        
        return APIResponse.success(
            data=stats_data,
            message="API usage statistics"
        )
