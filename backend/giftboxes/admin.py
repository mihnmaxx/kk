"""
Admin configuration for giftboxes app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import GiftBoxTemplate, GiftBoxVariant, GiftBox, GiftBoxSelectedVariant, GiftBoxItem


class GiftBoxVariantInline(admin.TabularInline):
    model = GiftBoxVariant
    extra = 1
    fields = ['name_vi', 'variant_type', 'price', 'is_default', 'is_active']


@admin.register(GiftBoxTemplate)
class GiftBoxTemplateAdmin(admin.ModelAdmin):
    """Admin configuration for GiftBoxTemplate model."""

    inlines = [GiftBoxVariantInline]

    list_display = [
        'name_vi', 'template_type', 'age_group', 'base_price',
        'min_items', 'max_items', 'is_active', 'is_featured', 'created_at'
    ]
    list_filter = ['template_type', 'age_group', 'is_active', 'is_featured', 'created_at']
    search_fields = ['name_vi', 'name_en', 'description_vi', 'description_en']
    prepopulated_fields = {'slug': ('name_vi',)}
    ordering = ['sort_order', 'name_vi']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name_vi', 'name_en', 'slug')
        }),
        (_('Content'), {
            'fields': ('description_vi', 'description_en')
        }),
        (_('Categorization'), {
            'fields': ('template_type', 'age_group')
        }),
        (_('Pricing & Limits'), {
            'fields': ('base_price', 'min_items', 'max_items')
        }),
        (_('Suggestions'), {
            'fields': ('suggested_items',)
        }),
        (_('Display'), {
            'fields': ('image', 'sort_order', 'is_active', 'is_featured')
        }),
        (_('SEO'), {
            'fields': ('seo_title_vi', 'seo_title_en', 'seo_description_vi', 'seo_description_en'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']


@admin.register(GiftBoxVariant)
class GiftBoxVariantAdmin(admin.ModelAdmin):
    """Admin configuration for GiftBoxVariant model."""

    list_display = [
        'template', 'name_vi', 'variant_type', 'price',
        'color', 'material', 'is_default', 'is_active', 'created_at'
    ]
    list_filter = ['template', 'variant_type', 'is_default', 'is_active', 'created_at']
    search_fields = ['name_vi', 'name_en', 'description_vi', 'template__name_vi']
    ordering = ['template', 'variant_type', 'sort_order']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('template', 'name_vi', 'name_en', 'variant_type')
        }),
        (_('Content'), {
            'fields': ('description_vi', 'description_en')
        }),
        (_('Pricing'), {
            'fields': ('price',)
        }),
        (_('Attributes'), {
            'fields': ('color', 'material', 'size')
        }),
        (_('Display'), {
            'fields': ('image', 'sort_order', 'is_active', 'is_default')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']


class GiftBoxSelectedVariantInline(admin.TabularInline):
    model = GiftBoxSelectedVariant
    extra = 0
    verbose_name_plural = _('Selected Variants')


class GiftBoxItemInline(admin.TabularInline):
    model = GiftBoxItem
    extra = 0
    fields = ['product', 'variant', 'quantity', 'price', 'gift_box_price', 'gift_wrap']
    readonly_fields = ['created_at']
    verbose_name_plural = _('Gift Box Items')


@admin.register(GiftBox)
class GiftBoxAdmin(admin.ModelAdmin):
    """Admin configuration for GiftBox model."""

    inlines = [GiftBoxSelectedVariantInline, GiftBoxItemInline]

    list_display = [
        'name', 'user', 'template', 'status', 'total_price',
        'item_count', 'is_public', 'created_at'
    ]
    list_filter = ['template', 'status', 'is_public', 'created_at']
    search_fields = ['name', 'user__email', 'recipient_name', 'share_token']
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('user', 'template', 'name')
        }),
        (_('Recipient Details'), {
            'fields': ('recipient_name', 'recipient_age', 'custom_message')
        }),
        (_('Pricing'), {
            'fields': ('base_price', 'variant_price', 'items_price', 'discount_amount', 'total_price'),
            'classes': ('collapse',)
        }),
        (_('Status & Sharing'), {
            'fields': ('status', 'share_token', 'is_public')
        }),
        (_('Session'), {
            'fields': ('session_key',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at', 'share_token']

    def item_count(self, obj):
        """Display total item count."""
        return obj.item_count
    item_count.short_description = _('Items')

    actions = ['recalculate_prices', 'mark_as_completed']

    def recalculate_prices(self, request, queryset):
        """Recalculate prices for selected gift boxes."""
        for gift_box in queryset:
            gift_box.calculate_total_price()
        self.message_user(request, f"Recalculated prices for {queryset.count()} gift boxes.")
    recalculate_prices.short_description = _("Recalculate prices")

    def mark_as_completed(self, request, queryset):
        """Mark selected gift boxes as completed."""
        updated = queryset.update(status='completed')
        self.message_user(request, f"Marked {updated} gift boxes as completed.")
    mark_as_completed.short_description = _("Mark as completed")


@admin.register(GiftBoxItem)
class GiftBoxItemAdmin(admin.ModelAdmin):
    """Admin configuration for GiftBoxItem model."""

    list_display = [
        'gift_box', 'product', 'variant', 'quantity',
        'price', 'gift_box_price', 'total_price', 'is_free_gift', 'created_at'
    ]
    list_filter = ['gift_wrap', 'created_at']
    search_fields = ['gift_box__name', 'product__name_vi', 'variant__name']
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('gift_box', 'product', 'variant', 'quantity')
        }),
        (_('Pricing'), {
            'fields': ('price', 'gift_box_price')
        }),
        (_('Customization'), {
            'fields': ('custom_message', 'gift_wrap')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def total_price(self, obj):
        """Display total price for this item."""
        return f"{obj.total_price:,.0f}đ"
    total_price.short_description = _('Total Price')

    def is_free_gift(self, obj):
        """Display if item is a free gift."""
        if obj.is_free_gift:
            return format_html('<span style="color: green;">✓ Free Gift</span>')
        return format_html('<span style="color: gray;">Regular Item</span>')
    is_free_gift.short_description = _('Free Gift')
