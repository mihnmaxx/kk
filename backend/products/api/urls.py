"""
API URLs for products app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename='category')
router.register(r'products', views.ProductViewSet, basename='product')
router.register(r'variants', views.ProductVariantViewSet, basename='productvariant')

urlpatterns = [
    # Search endpoints
    path('search/', views.ProductSearchView.as_view(), name='product-search'),
    path('categories/search/', views.CategorySearchView.as_view(), name='category-search'),
    
    # Featured and recommendations
    path('featured/', views.FeaturedProductsView.as_view(), name='featured-products'),
    path('recommendations/', views.RecommendationsView.as_view(), name='recommendations'),
    path('products/<uuid:product_id>/recommendations/', views.ProductRecommendationsView.as_view(), name='product-recommendations'),
    
    # Product details and variants
    path('products/<uuid:product_id>/variants/', views.ProductVariantsView.as_view(), name='product-variants'),
    path('products/<uuid:product_id>/images/', views.ProductImagesView.as_view(), name='product-images'),
    
    # Category products
    path('categories/<int:category_id>/products/', views.CategoryProductsView.as_view(), name='category-products'),
    
    # Filters and facets
    path('filters/', views.ProductFiltersView.as_view(), name='product-filters'),
    
    # ViewSet routes
    path('', include(router.urls)),
]
