"""
API views for products app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q, Prefetch, Min, Max, Count, Avg
from django.db import models, transaction
from django.core.cache import cache
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_headers

from kaydence_kaiser.responses import APIResponse, PaginatedAPIResponse
from kaydence_kaiser.pagination import StandardResultsSetPagination, SearchResultsPagination
from kaydence_kaiser.permissions import IsAdminOrReadOnly
from products.models import Category, Product, ProductVariant, ProductImage
from .serializers import (
    CategorySerializer, CategoryTreeSerializer, CategoryCreateUpdateSerializer,
    ProductListSerializer, ProductDetailSerializer, ProductSearchSerializer,
    ProductCreateUpdateSerializer, ProductVariantSerializer, ProductImageSerializer
)
from .filters import ProductFilter, CategoryFilter


class CategoryViewSet(ModelViewSet):
    """
    ViewSet for Category model with CRUD operations.
    """
    queryset = Category.objects.filter(is_active=True).select_related('parent').prefetch_related('children')
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = CategoryFilter
    search_fields = ['name_vi', 'name_en', 'description_vi', 'description_en']
    ordering_fields = ['name_vi', 'sort_order', 'created_at']
    ordering = ['sort_order', 'name_vi']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return CategoryCreateUpdateSerializer
        elif self.action == 'tree':
            return CategoryTreeSerializer
        return CategorySerializer

    def get_queryset(self):
        queryset = super().get_queryset()

        # Filter by parent for nested categories
        parent_id = self.request.query_params.get('parent')
        if parent_id:
            if parent_id == 'null':
                queryset = queryset.filter(parent__isnull=True)
            else:
                queryset = queryset.filter(parent_id=parent_id)

        return queryset

    @method_decorator(cache_page(60 * 15))  # Cache for 15 minutes
    @method_decorator(vary_on_headers('Accept-Language'))
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """Get category tree structure with caching."""
        cache_key = f"category_tree_{request.LANGUAGE_CODE}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return APIResponse.success(
                data=cached_data,
                message="Category tree retrieved successfully (cached)"
            )

        root_categories = self.get_queryset().filter(parent__isnull=True)
        serializer = self.get_serializer(root_categories, many=True)

        # Cache the result for 15 minutes
        cache.set(cache_key, serializer.data, 60 * 15)

        return APIResponse.success(
            data=serializer.data,
            message="Category tree retrieved successfully"
        )

    @action(detail=True, methods=['get'])
    def products(self, request, pk=None):
        """Get products in this category."""
        category = self.get_object()
        products = Product.objects.filter(
            category=category,
            is_active=True
        ).select_related('category').prefetch_related('images', 'variants')

        # Apply product filters
        product_filter = ProductFilter(request.GET, queryset=products)
        filtered_products = product_filter.qs

        return PaginatedAPIResponse.paginated_response(
            filtered_products,
            ProductListSerializer,
            request,
            pagination_class=StandardResultsSetPagination,
            message="Category products retrieved successfully"
        )


class ProductViewSet(ModelViewSet):
    """
    ViewSet for Product model with CRUD operations.
    """
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = ProductFilter
    search_fields = ['name_vi', 'name_en', 'sku']
    ordering_fields = ['name_vi', 'price', 'created_at', 'stock_quantity']
    ordering = ['-created_at']

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related('category').prefetch_related(
            'images',
            Prefetch('variants', queryset=ProductVariant.objects.filter(is_active=True))
        )
        return queryset

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProductCreateUpdateSerializer
        elif self.action == 'retrieve':
            return ProductDetailSerializer
        elif self.action == 'search':
            return ProductSearchSerializer
        return ProductListSerializer

    def get_pagination_class(self):
        if self.action == 'search':
            return SearchResultsPagination
        return StandardResultsSetPagination

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured products."""
        featured_products = self.get_queryset().filter(is_featured=True)

        return PaginatedAPIResponse.paginated_response(
            featured_products,
            ProductListSerializer,
            request,
            pagination_class=StandardResultsSetPagination,
            message="Featured products retrieved successfully"
        )

    @action(detail=True, methods=['get'])
    def variants(self, request, pk=None):
        """Get product variants."""
        product = self.get_object()
        variants = product.variants.filter(is_active=True)

        serializer = ProductVariantSerializer(variants, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message="Product variants retrieved successfully"
        )

    @action(detail=True, methods=['get'])
    def images(self, request, pk=None):
        """Get product images."""
        product = self.get_object()
        images = product.images.all().order_by('sort_order')

        serializer = ProductImageSerializer(images, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message="Product images retrieved successfully"
        )

    @action(detail=True, methods=['get'])
    def related(self, request, pk=None):
        """Get related products with intelligent recommendations."""
        product = self.get_object()

        # Cache key for related products
        cache_key = f"related_products_{product.id}_{request.LANGUAGE_CODE}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return APIResponse.success(
                data=cached_data,
                message="Related products retrieved successfully (cached)"
            )

        # Get related products with multiple criteria
        related_products = Product.objects.filter(
            Q(category=product.category) |
            Q(age_group=product.age_group) |
            Q(gender=product.gender),
            is_active=True
        ).exclude(id=product.id).select_related('category').prefetch_related('images').distinct()[:12]

        serializer = ProductListSerializer(related_products, many=True, context={'request': request})

        # Cache for 30 minutes
        cache.set(cache_key, serializer.data, 60 * 30)

        return APIResponse.success(
            data=serializer.data,
            message="Related products retrieved successfully"
        )

    @action(detail=False, methods=['post'])
    def bulk_update_prices(self, request):
        """Bulk update product prices."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        price_updates = request.data.get('products', [])
        if not price_updates:
            return APIResponse.validation_error(
                errors={'products': ['This field is required']},
                message="Products data is required"
            )

        updated_count = 0
        with transaction.atomic():
            for item in price_updates:
                product_id = item.get('id')
                price = item.get('price')
                sale_price = item.get('sale_price')

                if product_id and price is not None:
                    update_data = {'price': price}
                    if sale_price is not None:
                        update_data['sale_price'] = sale_price

                    updated = Product.objects.filter(id=product_id).update(**update_data)
                    updated_count += updated

        return APIResponse.success(
            message=f"Updated prices for {updated_count} products"
        )

    @action(detail=False, methods=['post'])
    def bulk_update_stock(self, request):
        """Bulk update product stock quantities."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        stock_updates = request.data.get('products', [])
        if not stock_updates:
            return APIResponse.validation_error(
                errors={'products': ['This field is required']},
                message="Products data is required"
            )

        updated_count = 0
        with transaction.atomic():
            for item in stock_updates:
                product_id = item.get('id')
                stock_quantity = item.get('stock_quantity')

                if product_id and stock_quantity is not None:
                    updated = Product.objects.filter(id=product_id).update(
                        stock_quantity=stock_quantity
                    )
                    updated_count += updated

        return APIResponse.success(
            message=f"Updated stock for {updated_count} products"
        )

    @action(detail=False, methods=['get'])
    def analytics(self, request):
        """Get product analytics data."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        # Cache analytics for 1 hour
        cache_key = "product_analytics"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return APIResponse.success(
                data=cached_data,
                message="Product analytics retrieved successfully (cached)"
            )

        analytics_data = {
            'total_products': Product.objects.filter(is_active=True).count(),
            'total_categories': Category.objects.filter(is_active=True).count(),
            'featured_products': Product.objects.filter(is_active=True, is_featured=True).count(),
            'out_of_stock': Product.objects.filter(is_active=True, stock_quantity=0).count(),
            'low_stock': Product.objects.filter(
                is_active=True,
                stock_quantity__lte=models.F('low_stock_threshold'),
                stock_quantity__gt=0
            ).count(),
            'products_by_category': list(
                Category.objects.filter(is_active=True).annotate(
                    product_count=Count('products', filter=Q(products__is_active=True))
                ).values('name_vi', 'product_count')
            ),
            'products_by_age_group': list(
                Product.objects.filter(is_active=True).values('age_group').annotate(
                    count=Count('id')
                ).order_by('age_group')
            ),
        }

        # Cache for 1 hour
        cache.set(cache_key, analytics_data, 60 * 60)

        return APIResponse.success(
            data=analytics_data,
            message="Product analytics retrieved successfully"
        )


class ProductVariantViewSet(ModelViewSet):
    """
    ViewSet for ProductVariant model.
    """
    serializer_class = ProductVariantSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['product', 'is_active', 'color', 'size', 'material']
    ordering_fields = ['name', 'price', 'stock_quantity', 'created_at']
    ordering = ['name']

    def get_queryset(self):
        return ProductVariant.objects.filter(is_active=True).select_related('product').prefetch_related('images')

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=True, methods=['get'])
    def stock_status(self, request, pk=None):
        """Get variant stock status."""
        variant = self.get_object()

        if variant.stock_quantity <= 0:
            status_text = 'out_of_stock'
        elif variant.stock_quantity <= variant.low_stock_threshold:
            status_text = 'low_stock'
        else:
            status_text = 'in_stock'

        return APIResponse.success(
            data={
                'variant_id': variant.id,
                'stock_quantity': variant.stock_quantity,
                'low_stock_threshold': variant.low_stock_threshold,
                'status': status_text,
                'is_in_stock': variant.stock_quantity > 0
            },
            message="Variant stock status retrieved successfully"
        )


class ProductImageViewSet(ModelViewSet):
    """
    ViewSet for ProductImage model with advanced image management.
    """
    serializer_class = ProductImageSerializer
    permission_classes = [IsAdminOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['product', 'image_type', 'is_active']
    ordering_fields = ['sort_order', 'created_at']
    ordering = ['sort_order']

    def get_queryset(self):
        return ProductImage.objects.filter(is_active=True).select_related('product')

    def perform_create(self, serializer):
        serializer.save()
        # Clear related product cache
        product_id = serializer.instance.product.id
        cache.delete_pattern(f"related_products_{product_id}_*")

    def perform_update(self, serializer):
        serializer.save()
        # Clear related product cache
        product_id = serializer.instance.product.id
        cache.delete_pattern(f"related_products_{product_id}_*")

    @action(detail=False, methods=['post'])
    def bulk_update_sort_order(self, request):
        """Bulk update image sort order."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        image_orders = request.data.get('images', [])
        if not image_orders:
            return APIResponse.validation_error(
                errors={'images': ['This field is required']},
                message="Images data is required"
            )

        updated_count = 0
        with transaction.atomic():
            for item in image_orders:
                image_id = item.get('id')
                sort_order = item.get('sort_order')

                if image_id and sort_order is not None:
                    updated = ProductImage.objects.filter(id=image_id).update(sort_order=sort_order)
                    updated_count += updated

        return APIResponse.success(
            message=f"Updated sort order for {updated_count} images"
        )

    @action(detail=True, methods=['post'])
    def set_as_main(self, request, pk=None):
        """Set image as main product image."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        image = self.get_object()

        with transaction.atomic():
            # Remove main type from other images of the same product
            ProductImage.objects.filter(
                product=image.product,
                image_type='main'
            ).update(image_type='gallery')

            # Set this image as main
            image.image_type = 'main'
            image.save()

        # Clear related caches
        cache.delete_pattern(f"related_products_{image.product.id}_*")

        return APIResponse.success(
            data=self.get_serializer(image).data,
            message="Image set as main successfully"
        )


class ProductSearchView(APIView):
    """
    Advanced product search with full-text search, filtering, and analytics.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        search_query = request.query_params.get('q', '').strip()

        if not search_query:
            return APIResponse.error(
                message="Search query is required",
                error_code="MISSING_SEARCH_QUERY"
            )

        # Log search query for analytics (in production, use proper analytics service)
        self._log_search_query(search_query, request)

        # Check cache first
        cache_key = f"search_{hash(search_query)}_{request.LANGUAGE_CODE}_{request.GET.urlencode()}"
        cached_data = cache.get(cache_key)

        if cached_data is not None:
            return APIResponse.success(
                data=cached_data,
                message=f"Search results for '{search_query}' (cached)"
            )

        # Base queryset with optimizations
        queryset = Product.objects.filter(is_active=True).select_related('category').prefetch_related(
            Prefetch('images', queryset=ProductImage.objects.filter(image_type='main'))
        )

        # Apply search filter
        product_filter = ProductFilter(request.GET, queryset=queryset)
        filtered_products = product_filter.qs

        # Advanced text search with ranking
        if search_query:
            # Exact name match gets highest priority
            exact_match = Q(name_vi__iexact=search_query) | Q(name_en__iexact=search_query)

            # Name contains gets second priority
            name_contains = Q(name_vi__icontains=search_query) | Q(name_en__icontains=search_query)

            # Description contains gets third priority
            desc_contains = Q(description_vi__icontains=search_query) | Q(description_en__icontains=search_query)

            # SKU match
            sku_match = Q(sku__icontains=search_query)

            # Combine with ranking
            filtered_products = filtered_products.filter(
                exact_match | name_contains | desc_contains | sku_match
            ).distinct()

            # Order by relevance (exact matches first) - simplified version
            filtered_products = filtered_products.order_by('-is_featured', '-created_at')

        # Get paginated results
        paginator = SearchResultsPagination()
        page = paginator.paginate_queryset(filtered_products, request)

        if page is not None:
            serializer = ProductSearchSerializer(page, many=True, context={'request': request})
            result = paginator.get_paginated_response(serializer.data)

            # Add search metadata
            result.data['search_meta'] = {
                'query': search_query,
                'total_results': filtered_products.count(),
                'suggestions': self._get_search_suggestions(search_query)
            }

            # Cache results for 10 minutes
            cache.set(cache_key, result.data, 60 * 10)

            return result

        serializer = ProductSearchSerializer(filtered_products, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message=f"Search results for '{search_query}'"
        )

    def _log_search_query(self, query, request):
        """Log search query for analytics."""
        # In production, this would log to analytics service
        # For now, we'll just increment a cache counter
        cache_key = f"search_count_{query.lower()}"
        current_count = cache.get(cache_key, 0)
        cache.set(cache_key, current_count + 1, 60 * 60 * 24)  # 24 hours

    def _get_search_suggestions(self, query):
        """Get search suggestions based on query."""
        if len(query) < 3:
            return []

        # Get popular search terms from cache
        suggestions = []

        # Suggest similar product names
        similar_products = Product.objects.filter(
            Q(name_vi__icontains=query) | Q(name_en__icontains=query),
            is_active=True
        ).values_list('name_vi', 'name_en')[:5]

        for name_vi, name_en in similar_products:
            if name_vi and query.lower() not in name_vi.lower():
                suggestions.append(name_vi)
            if name_en and query.lower() not in name_en.lower():
                suggestions.append(name_en)

        return suggestions[:3]


class CategorySearchView(APIView):
    """
    Category search functionality.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        search_query = request.query_params.get('q', '')

        queryset = Category.objects.filter(is_active=True).select_related('parent')

        if search_query:
            queryset = queryset.filter(
                Q(name_vi__icontains=search_query) |
                Q(name_en__icontains=search_query) |
                Q(description_vi__icontains=search_query) |
                Q(description_en__icontains=search_query)
            ).distinct()

        serializer = CategorySerializer(queryset, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message="Category search results"
        )


class FeaturedProductsView(APIView):
    """
    Get featured products.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        featured_products = Product.objects.filter(
            is_active=True,
            is_featured=True
        ).select_related('category').prefetch_related('images')

        return PaginatedAPIResponse.paginated_response(
            featured_products,
            ProductListSerializer,
            request,
            pagination_class=StandardResultsSetPagination,
            message="Featured products retrieved successfully"
        )


class RecommendationsView(APIView):
    """
    Get general product recommendations.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        # Simple recommendation: newest products
        recommended_products = Product.objects.filter(
            is_active=True
        ).select_related('category').prefetch_related('images').order_by('-created_at')[:12]

        serializer = ProductListSerializer(recommended_products, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message="Product recommendations retrieved successfully"
        )


class ProductRecommendationsView(APIView):
    """
    Get recommendations for a specific product.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return APIResponse.not_found(message="Product not found")

        # Recommend products from same category
        recommended_products = Product.objects.filter(
            category=product.category,
            is_active=True
        ).exclude(id=product.id).select_related('category').prefetch_related('images')[:8]

        serializer = ProductListSerializer(recommended_products, many=True, context={'request': request})
        return APIResponse.success(
            data=serializer.data,
            message="Product recommendations retrieved successfully"
        )


class ProductVariantsView(APIView):
    """
    Get variants for a specific product.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return APIResponse.not_found(message="Product not found")

        variants = product.variants.filter(is_active=True).prefetch_related('images')
        serializer = ProductVariantSerializer(variants, many=True, context={'request': request})

        return APIResponse.success(
            data=serializer.data,
            message="Product variants retrieved successfully"
        )


class ProductImagesView(APIView):
    """
    Get images for a specific product.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, product_id):
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return APIResponse.not_found(message="Product not found")

        images = product.images.all().order_by('sort_order')
        serializer = ProductImageSerializer(images, many=True, context={'request': request})

        return APIResponse.success(
            data=serializer.data,
            message="Product images retrieved successfully"
        )


class CategoryProductsView(APIView):
    """
    Get products for a specific category.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request, category_id):
        try:
            category = Category.objects.get(id=category_id, is_active=True)
        except Category.DoesNotExist:
            return APIResponse.not_found(message="Category not found")

        products = Product.objects.filter(
            category=category,
            is_active=True
        ).select_related('category').prefetch_related('images')

        # Apply filters
        product_filter = ProductFilter(request.GET, queryset=products)
        filtered_products = product_filter.qs

        return PaginatedAPIResponse.paginated_response(
            filtered_products,
            ProductListSerializer,
            request,
            pagination_class=StandardResultsSetPagination,
            message=f"Products in category '{category.name_vi}'"
        )

    @action(detail=False, methods=['post'])
    def bulk_update_sort_order(self, request):
        """Bulk update category sort order."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        category_orders = request.data.get('categories', [])
        if not category_orders:
            return APIResponse.validation_error(
                errors={'categories': ['This field is required']},
                message="Categories data is required"
            )

        with transaction.atomic():
            for item in category_orders:
                category_id = item.get('id')
                sort_order = item.get('sort_order')

                if category_id and sort_order is not None:
                    Category.objects.filter(id=category_id).update(sort_order=sort_order)

        # Clear cache after bulk update
        cache.delete_pattern("category_tree_*")

        return APIResponse.success(
            message=f"Updated sort order for {len(category_orders)} categories"
        )

    @action(detail=False, methods=['post'])
    def bulk_toggle_active(self, request):
        """Bulk toggle category active status."""
        if not request.user.is_staff:
            return APIResponse.forbidden(message="Admin access required")

        category_ids = request.data.get('category_ids', [])
        is_active = request.data.get('is_active', True)

        if not category_ids:
            return APIResponse.validation_error(
                errors={'category_ids': ['This field is required']},
                message="Category IDs are required"
            )

        updated_count = Category.objects.filter(
            id__in=category_ids
        ).update(is_active=is_active)

        # Clear cache after bulk update
        cache.delete_pattern("category_tree_*")

        action = "activated" if is_active else "deactivated"
        return APIResponse.success(
            message=f"Successfully {action} {updated_count} categories"
        )


class ProductFiltersView(APIView):
    """
    Get available filter options for products.
    """
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        # Get filter options from database
        categories = Category.objects.filter(is_active=True).values('id', 'name_vi', 'name_en')
        materials = Product.objects.filter(is_active=True).values_list('material', flat=True).distinct()

        # Price range
        price_range = Product.objects.filter(is_active=True).aggregate(
            min_price=Min('price'),
            max_price=Max('price')
        )

        filter_data = {
            'categories': list(categories),
            'materials': [material for material in materials if material],
            'age_groups': [
                {'value': 'baby', 'label': 'Baby (0-3 tuổi)'},
                {'value': 'girls', 'label': 'Girls (2-10 tuổi)'},
                {'value': 'boys', 'label': 'Boys (2-10 tuổi)'},
            ],
            'genders': [
                {'value': 'unisex', 'label': 'Unisex'},
                {'value': 'boy', 'label': 'Boy'},
                {'value': 'girl', 'label': 'Girl'},
            ],
            'price_range': price_range,
            'ordering_options': [
                {'value': 'name', 'label': 'Name A-Z'},
                {'value': '-name', 'label': 'Name Z-A'},
                {'value': 'price', 'label': 'Price Low to High'},
                {'value': '-price', 'label': 'Price High to Low'},
                {'value': '-created_at', 'label': 'Newest First'},
                {'value': 'created_at', 'label': 'Oldest First'},
            ]
        }

        return APIResponse.success(
            data=filter_data,
            message="Product filters retrieved successfully"
        )
