"""
Custom middleware for Kaydence & Kaiser API.
"""

import time
import logging
from django.core.cache import cache
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from rest_framework import status

logger = logging.getLogger(__name__)


class APIMetricsMiddleware(MiddlewareMixin):
    """
    Middleware to track API usage metrics.
    """
    
    def process_request(self, request):
        """
        Start timing the request and increment counters.
        """
        if request.path.startswith('/api/'):
            request.start_time = time.time()
            
            # Increment total requests counter
            cache_key = 'api_total_requests'
            current_count = cache.get(cache_key, 0)
            cache.set(cache_key, current_count + 1, None)  # Never expire
            
            # Increment daily requests counter
            today = timezone.now().date().isoformat()
            daily_key = f'api_requests_{today}'
            daily_count = cache.get(daily_key, 0)
            cache.set(daily_key, daily_count + 1, 60 * 60 * 24)  # 24 hours
            
            # Track endpoint usage
            endpoint_key = f'api_endpoint_{request.path}'
            endpoint_count = cache.get(endpoint_key, 0)
            cache.set(endpoint_key, endpoint_count + 1, 60 * 60 * 24)  # 24 hours
    
    def process_response(self, request, response):
        """
        Log response time and status.
        """
        if hasattr(request, 'start_time') and request.path.startswith('/api/'):
            response_time = time.time() - request.start_time
            
            # Log slow requests
            if response_time > 1.0:  # Slower than 1 second
                logger.warning(
                    f"Slow API request: {request.method} {request.path} "
                    f"took {response_time:.2f}s"
                )
            
            # Track response times
            response_time_key = f'api_response_time_{request.path}'
            times = cache.get(response_time_key, [])
            times.append(response_time)
            # Keep only last 100 response times
            if len(times) > 100:
                times = times[-100:]
            cache.set(response_time_key, times, 60 * 60)  # 1 hour
            
            # Track status codes
            status_key = f'api_status_{response.status_code}'
            status_count = cache.get(status_key, 0)
            cache.set(status_key, status_count + 1, 60 * 60 * 24)  # 24 hours
        
        return response


class APIVersionMiddleware(MiddlewareMixin):
    """
    Middleware to handle API versioning and deprecation warnings.
    """
    
    def process_request(self, request):
        """
        Check API version and add deprecation warnings if needed.
        """
        if request.path.startswith('/api/'):
            # Extract version from URL
            path_parts = request.path.strip('/').split('/')
            if len(path_parts) >= 2 and path_parts[1].startswith('v'):
                version = path_parts[1]
                request.api_version = version
                
                # Check for deprecated versions
                deprecated_versions = []  # Add deprecated versions here
                if version in deprecated_versions:
                    logger.warning(
                        f"Deprecated API version {version} used by {request.META.get('REMOTE_ADDR')}"
                    )
            else:
                request.api_version = 'v1'  # Default version
    
    def process_response(self, request, response):
        """
        Add version headers to response.
        """
        if hasattr(request, 'api_version'):
            response['X-API-Version'] = request.api_version
            response['X-API-Supported-Versions'] = 'v1'
            
            # Add deprecation warning header if needed
            deprecated_versions = []
            if request.api_version in deprecated_versions:
                response['X-API-Deprecation-Warning'] = (
                    f"API version {request.api_version} is deprecated. "
                    "Please upgrade to the latest version."
                )
        
        return response


class CORSMiddleware(MiddlewareMixin):
    """
    Custom CORS middleware for API endpoints.
    """
    
    def process_response(self, request, response):
        """
        Add CORS headers to API responses.
        """
        if request.path.startswith('/api/'):
            # Allow specific origins in production
            allowed_origins = [
                'http://localhost:3000',  # Next.js dev server
                'http://127.0.0.1:3000',
                'https://kaydencekaiser.com',
                'https://www.kaydencekaiser.com',
                'https://en.kaydencekaiser.com',
            ]
            
            origin = request.META.get('HTTP_ORIGIN')
            if origin in allowed_origins:
                response['Access-Control-Allow-Origin'] = origin
            
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Allow-Headers'] = (
                'Accept, Accept-Language, Authorization, Content-Type, '
                'X-Requested-With, X-API-Version'
            )
            response['Access-Control-Expose-Headers'] = (
                'X-API-Version, X-API-Supported-Versions, X-API-Deprecation-Warning'
            )
            response['Access-Control-Allow-Credentials'] = 'true'
            response['Access-Control-Max-Age'] = '86400'  # 24 hours
        
        return response


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers to API responses.
    """
    
    def process_response(self, request, response):
        """
        Add security headers.
        """
        if request.path.startswith('/api/'):
            # Security headers
            response['X-Content-Type-Options'] = 'nosniff'
            response['X-Frame-Options'] = 'DENY'
            response['X-XSS-Protection'] = '1; mode=block'
            response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
            
            # API-specific headers
            response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            response['Pragma'] = 'no-cache'
            response['Expires'] = '0'
        
        return response


class RateLimitMiddleware(MiddlewareMixin):
    """
    Simple rate limiting middleware for API endpoints.
    """
    
    def process_request(self, request):
        """
        Check rate limits for API requests.
        """
        if request.path.startswith('/api/'):
            # Get client IP
            client_ip = self.get_client_ip(request)
            
            # Different limits for different endpoints
            if request.path.startswith('/api/v1/auth/'):
                limit = 10  # 10 requests per minute for auth endpoints
            elif request.path.startswith('/api/v1/products/search/'):
                limit = 60  # 60 searches per minute
            else:
                limit = 100  # 100 requests per minute for other endpoints
            
            # Check rate limit
            cache_key = f'rate_limit_{client_ip}_{request.path}'
            current_requests = cache.get(cache_key, 0)
            
            if current_requests >= limit:
                return JsonResponse({
                    'success': False,
                    'message': 'Rate limit exceeded. Please try again later.',
                    'error_code': 'RATE_LIMITED',
                    'retry_after': 60
                }, status=status.HTTP_429_TOO_MANY_REQUESTS)
            
            # Increment counter
            cache.set(cache_key, current_requests + 1, 60)  # 1 minute window
    
    def get_client_ip(self, request):
        """
        Get the client's IP address.
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log API requests for debugging and monitoring.
    """
    
    def process_request(self, request):
        """
        Log incoming API requests.
        """
        if request.path.startswith('/api/') and not request.path.startswith('/api/health/'):
            logger.info(
                f"API Request: {request.method} {request.path} "
                f"from {request.META.get('REMOTE_ADDR')} "
                f"User-Agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}"
            )
    
    def process_response(self, request, response):
        """
        Log API responses.
        """
        if (request.path.startswith('/api/') and 
            not request.path.startswith('/api/health/') and
            response.status_code >= 400):
            
            logger.error(
                f"API Error: {request.method} {request.path} "
                f"returned {response.status_code} "
                f"from {request.META.get('REMOTE_ADDR')}"
            )
        
        return response
