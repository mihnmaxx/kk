"""
Custom exception handling for Kaydence & Kaiser API.
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.http import Http404
from django.core.exceptions import PermissionDenied, ValidationError
from collections import OrderedDict
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns consistent error responses.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)
    
    if response is not None:
        # Get the view and request from context
        view = context.get('view')
        request = context.get('request')
        
        # Log the exception
        logger.error(
            f"API Exception in {view.__class__.__name__}: {exc}",
            extra={
                'request': request,
                'view': view.__class__.__name__ if view else None,
                'exception': str(exc),
                'status_code': response.status_code
            }
        )
        
        # Create custom error response
        custom_response_data = OrderedDict([
            ('success', False),
            ('message', get_error_message(exc, response)),
            ('error_code', get_error_code(exc, response.status_code)),
        ])
        
        # Add detailed errors if available
        if hasattr(response, 'data') and response.data:
            if isinstance(response.data, dict):
                # Handle field-specific validation errors
                if 'non_field_errors' in response.data:
                    custom_response_data['errors'] = response.data['non_field_errors']
                elif len(response.data) == 1 and 'detail' in response.data:
                    # Single error message
                    pass  # Already handled in message
                else:
                    # Field validation errors
                    custom_response_data['errors'] = response.data
            elif isinstance(response.data, list):
                custom_response_data['errors'] = response.data
        
        response.data = custom_response_data
    
    return response


def get_error_message(exc, response):
    """
    Get appropriate error message based on exception type.
    """
    if hasattr(response, 'data') and response.data:
        if isinstance(response.data, dict):
            if 'detail' in response.data:
                return str(response.data['detail'])
            elif 'non_field_errors' in response.data:
                return str(response.data['non_field_errors'][0]) if response.data['non_field_errors'] else "Validation error"
        elif isinstance(response.data, list) and response.data:
            return str(response.data[0])
    
    # Default messages based on exception type
    if isinstance(exc, Http404):
        return "Resource not found"
    elif isinstance(exc, PermissionDenied):
        return "Permission denied"
    elif isinstance(exc, ValidationError):
        return "Validation error"
    elif hasattr(exc, 'detail'):
        return str(exc.detail)
    
    return "An error occurred"


def get_error_code(exc, status_code):
    """
    Get appropriate error code based on exception and status code.
    """
    from .responses import ErrorCodes
    
    # Map status codes to error codes
    status_code_mapping = {
        status.HTTP_400_BAD_REQUEST: ErrorCodes.VALIDATION_ERROR,
        status.HTTP_401_UNAUTHORIZED: ErrorCodes.UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN: ErrorCodes.FORBIDDEN,
        status.HTTP_404_NOT_FOUND: ErrorCodes.NOT_FOUND,
        status.HTTP_409_CONFLICT: ErrorCodes.CONFLICT,
        status.HTTP_429_TOO_MANY_REQUESTS: ErrorCodes.RATE_LIMITED,
        status.HTTP_500_INTERNAL_SERVER_ERROR: ErrorCodes.SERVER_ERROR,
        status.HTTP_503_SERVICE_UNAVAILABLE: ErrorCodes.SERVICE_UNAVAILABLE,
    }
    
    # Check for specific exception types
    if isinstance(exc, Http404):
        return ErrorCodes.NOT_FOUND
    elif isinstance(exc, PermissionDenied):
        return ErrorCodes.FORBIDDEN
    elif isinstance(exc, ValidationError):
        return ErrorCodes.VALIDATION_ERROR
    
    # Check for custom error codes in exception
    if hasattr(exc, 'error_code'):
        return exc.error_code
    
    # Return based on status code
    return status_code_mapping.get(status_code, ErrorCodes.SERVER_ERROR)


class APIException(Exception):
    """
    Base exception class for API-specific errors.
    """
    def __init__(self, message, error_code=None, status_code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        super().__init__(message)


class ValidationException(APIException):
    """
    Exception for validation errors.
    """
    def __init__(self, message, errors=None):
        super().__init__(message, error_code="VALIDATION_ERROR", status_code=status.HTTP_400_BAD_REQUEST)
        self.errors = errors


class BusinessLogicException(APIException):
    """
    Exception for business logic errors.
    """
    def __init__(self, message, error_code):
        super().__init__(message, error_code=error_code, status_code=status.HTTP_400_BAD_REQUEST)


class InsufficientStockException(BusinessLogicException):
    """
    Exception for insufficient stock errors.
    """
    def __init__(self, product_name, available_stock=0):
        message = f"Insufficient stock for {product_name}. Available: {available_stock}"
        super().__init__(message, error_code="INSUFFICIENT_STOCK")


class PaymentFailedException(BusinessLogicException):
    """
    Exception for payment failures.
    """
    def __init__(self, message="Payment failed"):
        super().__init__(message, error_code="PAYMENT_FAILED")


class OrderCancelledException(BusinessLogicException):
    """
    Exception for cancelled orders.
    """
    def __init__(self, message="Order has been cancelled"):
        super().__init__(message, error_code="ORDER_CANCELLED")


class CartEmptyException(BusinessLogicException):
    """
    Exception for empty cart operations.
    """
    def __init__(self, message="Cart is empty"):
        super().__init__(message, error_code="CART_EMPTY")
