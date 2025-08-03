"""
API URLs for blog app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
# router.register(r'posts', views.BlogPostViewSet, basename='blogpost')
# router.register(r'categories', views.BlogCategoryViewSet, basename='blogcategory')

urlpatterns = [
    # Blog endpoints (will be implemented in Phase 8)
    # path('posts/', views.BlogPostListView.as_view(), name='blog-posts'),
    # path('posts/<slug:slug>/', views.BlogPostDetailView.as_view(), name='blog-post-detail'),
    # path('categories/', views.BlogCategoryListView.as_view(), name='blog-categories'),
    
    # Placeholder for now
    path('', views.BlogPlaceholderView.as_view(), name='blog-placeholder'),
    
    # ViewSet routes
    path('', include(router.urls)),
]
