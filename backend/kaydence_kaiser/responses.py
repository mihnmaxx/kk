"""
Custom response utilities for Kaydence & Kaiser API.
"""

from rest_framework.response import Response
from rest_framework import status
from collections import OrderedDict


class APIResponse:
    """
    Standardized API response format.
    """
    
    @staticmethod
    def success(data=None, message="Success", status_code=status.HTTP_200_OK, meta=None):
        """
        Success response format.
        """
        response_data = OrderedDict([
            ('success', True),
            ('message', message),
        ])
        
        if data is not None:
            response_data['data'] = data
            
        if meta is not None:
            response_data['meta'] = meta
            
        return Response(response_data, status=status_code)
    
    @staticmethod
    def error(message="An error occurred", errors=None, status_code=status.HTTP_400_BAD_REQUEST, error_code=None):
        """
        Error response format.
        """
        response_data = OrderedDict([
            ('success', False),
            ('message', message),
        ])
        
        if error_code:
            response_data['error_code'] = error_code
            
        if errors is not None:
            response_data['errors'] = errors
            
        return Response(response_data, status=status_code)
    
    @staticmethod
    def created(data=None, message="Created successfully", meta=None):
        """
        Created response format.
        """
        return APIResponse.success(data=data, message=message, status_code=status.HTTP_201_CREATED, meta=meta)
    
    @staticmethod
    def updated(data=None, message="Updated successfully", meta=None):
        """
        Updated response format.
        """
        return APIResponse.success(data=data, message=message, status_code=status.HTTP_200_OK, meta=meta)
    
    @staticmethod
    def deleted(message="Deleted successfully"):
        """
        Deleted response format.
        """
        return APIResponse.success(message=message, status_code=status.HTTP_204_NO_CONTENT)
    
    @staticmethod
    def not_found(message="Resource not found", error_code="NOT_FOUND"):
        """
        Not found response format.
        """
        return APIResponse.error(message=message, status_code=status.HTTP_404_NOT_FOUND, error_code=error_code)
    
    @staticmethod
    def unauthorized(message="Authentication required", error_code="UNAUTHORIZED"):
        """
        Unauthorized response format.
        """
        return APIResponse.error(message=message, status_code=status.HTTP_401_UNAUTHORIZED, error_code=error_code)
    
    @staticmethod
    def forbidden(message="Permission denied", error_code="FORBIDDEN"):
        """
        Forbidden response format.
        """
        return APIResponse.error(message=message, status_code=status.HTTP_403_FORBIDDEN, error_code=error_code)
    
    @staticmethod
    def validation_error(errors, message="Validation failed", error_code="VALIDATION_ERROR"):
        """
        Validation error response format.
        """
        return APIResponse.error(message=message, errors=errors, status_code=status.HTTP_400_BAD_REQUEST, error_code=error_code)
    
    @staticmethod
    def server_error(message="Internal server error", error_code="SERVER_ERROR"):
        """
        Server error response format.
        """
        return APIResponse.error(message=message, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, error_code=error_code)


class PaginatedAPIResponse:
    """
    Paginated response utilities.
    """
    
    @staticmethod
    def paginated_response(queryset, serializer_class, request, pagination_class=None, message="Success"):
        """
        Create paginated response.
        """
        from .pagination import StandardResultsSetPagination
        
        if pagination_class is None:
            pagination_class = StandardResultsSetPagination
            
        paginator = pagination_class()
        page = paginator.paginate_queryset(queryset, request)
        
        if page is not None:
            serializer = serializer_class(page, many=True, context={'request': request})
            return paginator.get_paginated_response(serializer.data)
        
        serializer = serializer_class(queryset, many=True, context={'request': request})
        return APIResponse.success(data=serializer.data, message=message)


# Common error codes
class ErrorCodes:
    """
    Standard error codes for the API.
    """
    
    # Authentication & Authorization
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    INVALID_TOKEN = "INVALID_TOKEN"
    
    # Validation
    VALIDATION_ERROR = "VALIDATION_ERROR"
    REQUIRED_FIELD = "REQUIRED_FIELD"
    INVALID_FORMAT = "INVALID_FORMAT"
    
    # Resources
    NOT_FOUND = "NOT_FOUND"
    ALREADY_EXISTS = "ALREADY_EXISTS"
    CONFLICT = "CONFLICT"
    
    # Business Logic
    INSUFFICIENT_STOCK = "INSUFFICIENT_STOCK"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    ORDER_CANCELLED = "ORDER_CANCELLED"
    CART_EMPTY = "CART_EMPTY"
    
    # System
    SERVER_ERROR = "SERVER_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"
    RATE_LIMITED = "RATE_LIMITED"
