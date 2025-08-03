"""
Management command to generate API documentation.
"""

import json
import os
from django.core.management.base import BaseCommand
from django.conf import settings
from django.urls import reverse
from django.test import RequestFactory
from rest_framework.test import APIClient


class Command(BaseCommand):
    help = 'Generate API documentation and examples'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='api_docs.json',
            help='Output file for API documentation'
        )
        parser.add_argument(
            '--format',
            type=str,
            choices=['json', 'markdown'],
            default='json',
            help='Output format'
        )

    def handle(self, *args, **options):
        output_file = options['output']
        output_format = options['format']
        
        self.stdout.write('Generating API documentation...')
        
        # Generate documentation
        if output_format == 'json':
            docs = self.generate_json_docs()
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(docs, f, indent=2, ensure_ascii=False)
        elif output_format == 'markdown':
            docs = self.generate_markdown_docs()
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(docs)
        
        self.stdout.write(
            self.style.SUCCESS(f'API documentation generated: {output_file}')
        )

    def generate_json_docs(self):
        """Generate JSON API documentation."""
        return {
            'info': {
                'title': 'Kaydence & Kaiser API',
                'version': 'v1',
                'description': 'API for Kaydence & Kaiser - Premium Children\'s Fashion & Gift Box System',
                'contact': {
                    'name': 'API Support',
                    'email': 'api@kaydencekaiser.com'
                }
            },
            'servers': [
                {
                    'url': 'https://api.kaydencekaiser.com',
                    'description': 'Production server'
                },
                {
                    'url': 'http://localhost:8000',
                    'description': 'Development server'
                }
            ],
            'endpoints': {
                'authentication': {
                    'register': {
                        'method': 'POST',
                        'url': '/api/v1/auth/register/',
                        'description': 'Register a new user account',
                        'request_body': {
                            'username': 'string',
                            'email': 'string',
                            'password': 'string',
                            'password_confirm': 'string',
                            'first_name': 'string',
                            'last_name': 'string'
                        },
                        'response': {
                            'success': True,
                            'data': {
                                'user': 'User object',
                                'token': 'Access token object'
                            }
                        }
                    },
                    'login': {
                        'method': 'POST',
                        'url': '/api/v1/auth/login/',
                        'description': 'Login with email and password',
                        'request_body': {
                            'email': 'string',
                            'password': 'string'
                        }
                    }
                },
                'products': {
                    'list': {
                        'method': 'GET',
                        'url': '/api/v1/products/products/',
                        'description': 'List all products with pagination and filtering',
                        'query_params': {
                            'page': 'integer',
                            'page_size': 'integer',
                            'category': 'integer',
                            'min_price': 'decimal',
                            'max_price': 'decimal',
                            'age_group': 'string',
                            'gender': 'string',
                            'search': 'string'
                        }
                    },
                    'search': {
                        'method': 'GET',
                        'url': '/api/v1/products/search/',
                        'description': 'Advanced product search with ranking',
                        'query_params': {
                            'q': 'string (required)',
                            'category': 'integer',
                            'min_price': 'decimal',
                            'max_price': 'decimal'
                        }
                    }
                },
                'categories': {
                    'list': {
                        'method': 'GET',
                        'url': '/api/v1/products/categories/',
                        'description': 'List all product categories'
                    },
                    'tree': {
                        'method': 'GET',
                        'url': '/api/v1/products/categories/tree/',
                        'description': 'Get category tree structure'
                    }
                }
            },
            'authentication_schemes': {
                'bearer_token': {
                    'type': 'http',
                    'scheme': 'bearer',
                    'description': 'OAuth2 Bearer token authentication'
                }
            },
            'error_codes': {
                'UNAUTHORIZED': 'Authentication required',
                'FORBIDDEN': 'Permission denied',
                'NOT_FOUND': 'Resource not found',
                'VALIDATION_ERROR': 'Input validation failed',
                'RATE_LIMITED': 'Too many requests',
                'SERVER_ERROR': 'Internal server error'
            }
        }

    def generate_markdown_docs(self):
        """Generate Markdown API documentation."""
        return """# Kaydence & Kaiser API Documentation

## Overview

The Kaydence & Kaiser API provides access to our premium children's fashion and gift box system.

### Base URL
- Production: `https://api.kaydencekaiser.com`
- Development: `http://localhost:8000`

### Authentication

All API requests require authentication using OAuth2 Bearer tokens.

```http
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Endpoints

### Authentication

#### Register
```http
POST /api/v1/auth/register/
Content-Type: application/json

{
  "username": "testuser",
  "email": "test@example.com",
  "password": "securepassword",
  "password_confirm": "securepassword",
  "first_name": "Test",
  "last_name": "User"
}
```

#### Login
```http
POST /api/v1/auth/login/
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "securepassword"
}
```

### Products

#### List Products
```http
GET /api/v1/products/products/
```

Query Parameters:
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)
- `category`: Filter by category ID
- `min_price`: Minimum price filter
- `max_price`: Maximum price filter
- `age_group`: Filter by age group (baby, girls, boys)
- `gender`: Filter by gender (unisex, boy, girl)
- `search`: Search in product names and descriptions

#### Search Products
```http
GET /api/v1/products/search/?q=cotton
```

### Categories

#### List Categories
```http
GET /api/v1/products/categories/
```

#### Category Tree
```http
GET /api/v1/products/categories/tree/
```

## Response Format

All API responses follow this format:

```json
{
  "success": true,
  "message": "Success message",
  "data": {
    // Response data
  },
  "meta": {
    // Pagination and metadata (for paginated responses)
  }
}
```

## Error Handling

Error responses include:

```json
{
  "success": false,
  "message": "Error description",
  "error_code": "ERROR_CODE",
  "errors": {
    // Field-specific errors (for validation errors)
  }
}
```

## Rate Limiting

API requests are rate limited:
- Authentication endpoints: 10 requests/minute
- Search endpoints: 60 requests/minute
- Other endpoints: 100 requests/minute

Rate limit headers are included in responses:
- `X-RateLimit-Limit`: Request limit per window
- `X-RateLimit-Remaining`: Remaining requests in current window
- `X-RateLimit-Reset`: Time when the rate limit resets

## Versioning

The API uses URL-based versioning. Current version is `v1`.

Version headers:
- `X-API-Version`: Current API version
- `X-API-Supported-Versions`: List of supported versions

## Support

For API support, contact: api@kaydencekaiser.com
"""
