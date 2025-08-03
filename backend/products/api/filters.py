"""
Filters for products API.
"""

import django_filters
from django.db import models
from django.utils.translation import gettext_lazy as _

from products.models import Product, Category, ProductVariant


class ProductFilter(django_filters.FilterSet):
    """
    Filter for Product model with advanced filtering options.
    """
    # Price range filters
    min_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='gte',
        label=_('Minimum price')
    )
    max_price = django_filters.NumberFilter(
        field_name='price',
        lookup_expr='lte',
        label=_('Maximum price')
    )
    
    # Price range for variants
    variant_min_price = django_filters.NumberFilter(
        method='filter_variant_min_price',
        label=_('Minimum variant price')
    )
    variant_max_price = django_filters.NumberFilter(
        method='filter_variant_max_price',
        label=_('Maximum variant price')
    )
    
    # Category filters
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(is_active=True),
        label=_('Category')
    )
    category_slug = django_filters.CharFilter(
        field_name='category__slug',
        lookup_expr='exact',
        label=_('Category slug')
    )
    
    # Category tree filter (includes subcategories)
    category_tree = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(is_active=True),
        method='filter_category_tree',
        label=_('Category tree')
    )
    
    # Text search filters
    search = django_filters.CharFilter(
        method='filter_search',
        label=_('Search')
    )
    name = django_filters.CharFilter(
        method='filter_name',
        lookup_expr='icontains',
        label=_('Name contains')
    )
    
    # Product attributes
    age_group = django_filters.ChoiceFilter(
        choices=[
            ('baby', 'Baby (0-3 tuổi)'),
            ('girls', 'Girls (2-10 tuổi)'),
            ('boys', 'Boys (2-10 tuổi)'),
        ],
        label=_('Age group')
    )
    gender = django_filters.ChoiceFilter(
        choices=[
            ('unisex', 'Unisex'),
            ('boy', 'Boy'),
            ('girl', 'Girl'),
        ],
        label=_('Gender')
    )

    material = django_filters.CharFilter(
        lookup_expr='icontains',
        label=_('Material')
    )
    
    # Stock filters
    in_stock = django_filters.BooleanFilter(
        method='filter_in_stock',
        label=_('In stock')
    )
    low_stock = django_filters.BooleanFilter(
        method='filter_low_stock',
        label=_('Low stock')
    )
    
    # Status filters
    is_featured = django_filters.BooleanFilter(
        label=_('Featured')
    )
    is_active = django_filters.BooleanFilter(
        label=_('Active')
    )
    is_digital = django_filters.BooleanFilter(
        label=_('Digital product')
    )
    
    # Date filters
    created_after = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='gte',
        label=_('Created after')
    )
    created_before = django_filters.DateTimeFilter(
        field_name='created_at',
        lookup_expr='lte',
        label=_('Created before')
    )
    
    # Ordering
    ordering = django_filters.OrderingFilter(
        fields=(
            ('name_vi', 'name'),
            ('price', 'price'),
            ('created_at', 'created'),
            ('updated_at', 'updated'),
            ('stock_quantity', 'stock'),
        ),
        field_labels={
            'name': _('Name'),
            'price': _('Price'),
            'created': _('Created date'),
            'updated': _('Updated date'),
            'stock': _('Stock quantity'),
        }
    )
    
    class Meta:
        model = Product
        fields = []
    
    def filter_variant_min_price(self, queryset, name, value):
        """Filter products by minimum variant price."""
        return queryset.filter(variants__price__gte=value).distinct()
    
    def filter_variant_max_price(self, queryset, name, value):
        """Filter products by maximum variant price."""
        return queryset.filter(variants__price__lte=value).distinct()
    
    def filter_category_tree(self, queryset, name, value):
        """Filter products by category and its subcategories."""
        if not value:
            return queryset
        
        # Get all descendant categories
        descendant_categories = value.get_descendants(include_self=True)
        return queryset.filter(category__in=descendant_categories)
    
    def filter_search(self, queryset, name, value):
        """Full-text search across product fields."""
        if not value:
            return queryset
        
        # Search in Vietnamese and English fields
        return queryset.filter(
            models.Q(name_vi__icontains=value) |
            models.Q(name_en__icontains=value) |
            models.Q(description_vi__icontains=value) |
            models.Q(description_en__icontains=value) |
            models.Q(short_description_vi__icontains=value) |
            models.Q(short_description_en__icontains=value) |
            models.Q(sku__icontains=value) |
            models.Q(material__icontains=value)
        ).distinct()
    
    def filter_name(self, queryset, name, value):
        """Filter by product name in current language."""
        from django.utils import translation
        lang = translation.get_language()
        
        if lang == 'en':
            return queryset.filter(
                models.Q(name_en__icontains=value) |
                models.Q(name_vi__icontains=value)
            )
        else:
            return queryset.filter(
                models.Q(name_vi__icontains=value) |
                models.Q(name_en__icontains=value)
            )
    
    def filter_in_stock(self, queryset, name, value):
        """Filter products that are in stock."""
        if value is True:
            # Products with variants
            with_variants = queryset.filter(
                variants__is_active=True,
                variants__stock_quantity__gt=0
            ).distinct()
            
            # Products without variants
            without_variants = queryset.filter(
                variants__isnull=True,
                stock_quantity__gt=0
            )
            
            return with_variants.union(without_variants)
        elif value is False:
            # Products out of stock
            with_variants_oos = queryset.filter(
                variants__is_active=True
            ).exclude(
                variants__stock_quantity__gt=0
            ).distinct()
            
            without_variants_oos = queryset.filter(
                variants__isnull=True,
                stock_quantity__lte=0
            )
            
            return with_variants_oos.union(without_variants_oos)
        
        return queryset
    
    def filter_low_stock(self, queryset, name, value):
        """Filter products with low stock."""
        if value is True:
            # Products with variants in low stock
            with_variants = queryset.filter(
                variants__is_active=True,
                variants__stock_quantity__lte=models.F('variants__low_stock_threshold'),
                variants__stock_quantity__gt=0
            ).distinct()
            
            # Products without variants in low stock
            without_variants = queryset.filter(
                variants__isnull=True,
                stock_quantity__lte=models.F('low_stock_threshold'),
                stock_quantity__gt=0
            )
            
            return with_variants.union(without_variants)
        
        return queryset


class CategoryFilter(django_filters.FilterSet):
    """
    Filter for Category model.
    """
    # Parent category filters
    parent = django_filters.ModelChoiceFilter(
        queryset=Category.objects.filter(is_active=True),
        label=_('Parent category')
    )
    parent_isnull = django_filters.BooleanFilter(
        field_name='parent',
        lookup_expr='isnull',
        label=_('Root categories')
    )
    
    # Text search
    search = django_filters.CharFilter(
        method='filter_search',
        label=_('Search')
    )
    name = django_filters.CharFilter(
        method='filter_name',
        label=_('Name contains')
    )
    
    # Category attributes
    age_group = django_filters.ChoiceFilter(
        choices=[
            ('baby', 'Baby (0-3 tuổi)'),
            ('girls', 'Girls (2-10 tuổi)'),
            ('boys', 'Boys (2-10 tuổi)'),
        ],
        label=_('Age group')
    )
    
    # Status filters
    is_active = django_filters.BooleanFilter(
        label=_('Active')
    )
    is_featured = django_filters.BooleanFilter(
        label=_('Featured')
    )
    
    # Ordering
    ordering = django_filters.OrderingFilter(
        fields=(
            ('name_vi', 'name'),
            ('sort_order', 'sort_order'),
            ('created_at', 'created'),
        ),
        field_labels={
            'name': _('Name'),
            'sort_order': _('Sort order'),
            'created': _('Created date'),
        }
    )
    
    class Meta:
        model = Category
        fields = []
    
    def filter_search(self, queryset, name, value):
        """Search in category fields."""
        if not value:
            return queryset
        
        return queryset.filter(
            models.Q(name_vi__icontains=value) |
            models.Q(name_en__icontains=value) |
            models.Q(description_vi__icontains=value) |
            models.Q(description_en__icontains=value)
        ).distinct()
    
    def filter_name(self, queryset, name, value):
        """Filter by category name in current language."""
        from django.utils import translation
        lang = translation.get_language()
        
        if lang == 'en':
            return queryset.filter(
                models.Q(name_en__icontains=value) |
                models.Q(name_vi__icontains=value)
            )
        else:
            return queryset.filter(
                models.Q(name_vi__icontains=value) |
                models.Q(name_en__icontains=value)
            )
