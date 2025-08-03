"""
API views for blog app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from kaydence_kaiser.responses import APIResponse


class BlogPlaceholderView(APIView):
    """
    Placeholder view for blog API.
    Will be implemented in Phase 8.
    """
    
    def get(self, request):
        return APIResponse.success(
            data={
                'available_endpoints': [
                    '/api/v1/blog/posts/',
                    '/api/v1/blog/categories/',
                ]
            },
            message='Blog API will be implemented in Phase 8'
        )
