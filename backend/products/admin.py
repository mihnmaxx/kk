"""
Admin configuration for products app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import Category, Product, ProductVariant, ProductImage


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'image_type', 'sort_order', 'is_active']
    readonly_fields = ['created_at']


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 0
    fields = ['name', 'sku', 'size', 'color', 'price', 'stock_quantity', 'is_active']
    readonly_fields = ['created_at']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category model."""

    list_display = [
        'name_vi', 'name_en', 'parent', 'age_group',
        'is_active', 'is_featured', 'sort_order', 'created_at'
    ]
    list_filter = ['age_group', 'is_active', 'is_featured', 'parent', 'created_at']
    search_fields = ['name_vi', 'name_en', 'description_vi', 'description_en']
    prepopulated_fields = {'slug': ('name_vi',)}
    ordering = ['sort_order', 'name_vi']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name_vi', 'name_en', 'slug', 'parent')
        }),
        (_('Content'), {
            'fields': ('description_vi', 'description_en')
        }),
        (_('Categorization'), {
            'fields': ('age_group',)
        }),
        (_('Display'), {
            'fields': ('image', 'icon', 'sort_order', 'is_active', 'is_featured')
        }),
        (_('SEO'), {
            'fields': ('seo_title_vi', 'seo_title_en', 'seo_description_vi', 'seo_description_en'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for Product model."""

    inlines = [ProductVariantInline, ProductImageInline]

    list_display = [
        'name_vi', 'sku', 'category', 'age_group', 'gender',
        'current_price', 'stock_status', 'is_active', 'is_featured', 'created_at'
    ]
    list_filter = [
        'category', 'age_group', 'gender', 'is_active', 'is_featured',
        'is_digital', 'track_inventory', 'created_at'
    ]
    search_fields = ['name_vi', 'name_en', 'sku', 'description_vi', 'description_en']
    prepopulated_fields = {'slug': ('name_vi',)}
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name_vi', 'name_en', 'slug', 'sku')
        }),
        (_('Content'), {
            'fields': ('description_vi', 'description_en', 'short_description_vi', 'short_description_en')
        }),
        (_('Pricing'), {
            'fields': ('price', 'sale_price', 'cost_price')
        }),
        (_('Categorization'), {
            'fields': ('category', 'age_group', 'gender')
        }),
        (_('Product Details'), {
            'fields': ('material', 'care_instructions', 'weight', 'dimensions')
        }),
        (_('Tags & Collections'), {
            'fields': ('tags', 'collections')
        }),
        (_('Inventory'), {
            'fields': ('track_inventory', 'stock_quantity', 'low_stock_threshold')
        }),
        (_('Status & Display'), {
            'fields': ('is_active', 'is_featured', 'is_digital', 'sort_order')
        }),
        (_('SEO'), {
            'fields': ('seo_title_vi', 'seo_title_en', 'seo_description_vi', 'seo_description_en'),
            'classes': ('collapse',)
        }),
        (_('Integration'), {
            'fields': ('kiotviet_id',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def current_price(self, obj):
        """Display current price with sale indicator."""
        if obj.is_on_sale:
            return format_html(
                '<span style="text-decoration: line-through;">{}</span> <strong style="color: red;">{}</strong>',
                f"{obj.price:,.0f}đ",
                f"{obj.sale_price:,.0f}đ"
            )
        return f"{obj.price:,.0f}đ"
    current_price.short_description = _('Current Price')

    def stock_status(self, obj):
        """Display stock status with color coding."""
        if not obj.track_inventory:
            return format_html('<span style="color: blue;">∞ Unlimited</span>')
        elif obj.stock_quantity == 0:
            return format_html('<span style="color: red;">⚠ Out of Stock</span>')
        elif obj.is_low_stock:
            return format_html('<span style="color: orange;">⚠ Low Stock ({})</span>', obj.stock_quantity)
        else:
            return format_html('<span style="color: green;">✓ In Stock ({})</span>', obj.stock_quantity)
    stock_status.short_description = _('Stock Status')


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    """Admin configuration for ProductVariant model."""

    list_display = [
        'product', 'name', 'sku', 'size', 'color',
        'current_price', 'stock_quantity', 'reserved_quantity', 'is_active'
    ]
    list_filter = ['product__category', 'size', 'color', 'is_active', 'created_at']
    search_fields = ['product__name_vi', 'name', 'sku', 'size', 'color']
    ordering = ['product', 'sort_order']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('product', 'name', 'sku')
        }),
        (_('Variant Attributes'), {
            'fields': ('size', 'color', 'color_code', 'material')
        }),
        (_('Pricing'), {
            'fields': ('price', 'sale_price', 'cost_price')
        }),
        (_('Inventory'), {
            'fields': ('stock_quantity', 'reserved_quantity')
        }),
        (_('Physical Attributes'), {
            'fields': ('weight', 'dimensions')
        }),
        (_('Status & Display'), {
            'fields': ('is_active', 'sort_order')
        }),
        (_('Integration'), {
            'fields': ('kiotviet_id',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    """Admin configuration for ProductImage model."""

    list_display = [
        'product', 'variant', 'image_type', 'image_preview',
        'alt_text', 'sort_order', 'is_active', 'created_at'
    ]
    list_filter = ['image_type', 'is_active', 'created_at']
    search_fields = ['product__name_vi', 'alt_text', 'title']
    ordering = ['product', 'sort_order']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('product', 'variant', 'image')
        }),
        (_('Image Details'), {
            'fields': ('alt_text', 'title', 'image_type')
        }),
        (_('Display'), {
            'fields': ('sort_order', 'is_active')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def image_preview(self, obj):
        """Display image preview in admin."""
        if obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 100px;" />',
                obj.image.url
            )
        return "No image"
    image_preview.short_description = _('Preview')
