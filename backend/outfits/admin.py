"""
Admin configuration for outfits app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import Outfit, OutfitSlot, OutfitLike, OutfitView


class OutfitSlotInline(admin.TabularInline):
    model = OutfitSlot
    extra = 0
    fields = ['slot_number', 'slot_type', 'product', 'variant', 'position_x', 'position_y', 'scale']
    readonly_fields = ['created_at']
    ordering = ['slot_number']


@admin.register(Outfit)
class OutfitAdmin(admin.ModelAdmin):
    """Admin configuration for Outfit model."""

    inlines = [OutfitSlotInline]

    list_display = [
        'name', 'user', 'category', 'occasion', 'season',
        'slot_count', 'total_price', 'view_count', 'like_count',
        'is_public', 'is_featured', 'created_at'
    ]
    list_filter = [
        'category', 'occasion', 'season', 'is_public',
        'is_featured', 'created_at'
    ]
    search_fields = ['name', 'description', 'user__email', 'share_token']
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('user', 'name', 'description')
        }),
        (_('Categorization'), {
            'fields': ('category', 'occasion', 'season')
        }),
        (_('Sharing & Visibility'), {
            'fields': ('share_token', 'is_public', 'is_featured')
        }),
        (_('Generated Content'), {
            'fields': ('generated_image',)
        }),
        (_('Statistics'), {
            'fields': ('view_count', 'like_count'),
            'classes': ('collapse',)
        }),
        (_('Session'), {
            'fields': ('session_key',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at', 'share_token', 'view_count', 'like_count']

    def slot_count(self, obj):
        """Display number of filled slots."""
        return f"{obj.slot_count}/3"
    slot_count.short_description = _('Slots Filled')

    def total_price(self, obj):
        """Display total price of outfit."""
        return f"{obj.total_price:,.0f}đ"
    total_price.short_description = _('Total Price')

    actions = ['mark_as_featured', 'mark_as_public', 'generate_images']

    def mark_as_featured(self, request, queryset):
        """Mark selected outfits as featured."""
        updated = queryset.update(is_featured=True)
        self.message_user(request, f"Marked {updated} outfits as featured.")
    mark_as_featured.short_description = _("Mark as featured")

    def mark_as_public(self, request, queryset):
        """Mark selected outfits as public."""
        updated = queryset.update(is_public=True)
        self.message_user(request, f"Marked {updated} outfits as public.")
    mark_as_public.short_description = _("Mark as public")

    def generate_images(self, request, queryset):
        """Generate images for selected outfits."""
        # This would trigger image generation task
        count = queryset.count()
        self.message_user(request, f"Queued image generation for {count} outfits.")
    generate_images.short_description = _("Generate images")


@admin.register(OutfitSlot)
class OutfitSlotAdmin(admin.ModelAdmin):
    """Admin configuration for OutfitSlot model."""

    list_display = [
        'outfit', 'slot_number', 'slot_type', 'product', 'variant',
        'is_filled', 'price', 'created_at'
    ]
    list_filter = ['slot_number', 'slot_type', 'created_at']
    search_fields = ['outfit__name', 'product__name_vi', 'variant__name']
    ordering = ['outfit', 'slot_number']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('outfit', 'slot_number', 'slot_type')
        }),
        (_('Product Assignment'), {
            'fields': ('product', 'variant')
        }),
        (_('Position & Style'), {
            'fields': ('position_x', 'position_y', 'scale', 'rotation')
        }),
        (_('Notes'), {
            'fields': ('notes',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def is_filled(self, obj):
        """Display if slot is filled."""
        if obj.is_filled:
            return format_html('<span style="color: green;">✓ Filled</span>')
        return format_html('<span style="color: gray;">Empty</span>')
    is_filled.short_description = _('Status')

    def price(self, obj):
        """Display price of item in slot."""
        if obj.price > 0:
            return f"{obj.price:,.0f}đ"
        return "Free"
    price.short_description = _('Price')


@admin.register(OutfitLike)
class OutfitLikeAdmin(admin.ModelAdmin):
    """Admin configuration for OutfitLike model."""

    list_display = ['user', 'outfit', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'outfit__name']
    ordering = ['-created_at']

    readonly_fields = ['created_at']


@admin.register(OutfitView)
class OutfitViewAdmin(admin.ModelAdmin):
    """Admin configuration for OutfitView model."""

    list_display = [
        'outfit', 'user', 'ip_address', 'session_key_short', 'created_at'
    ]
    list_filter = ['created_at']
    search_fields = ['outfit__name', 'user__email', 'ip_address']
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('outfit', 'user', 'session_key')
        }),
        (_('Tracking Info'), {
            'fields': ('ip_address', 'user_agent', 'referrer')
        }),
    )

    readonly_fields = ['created_at']

    def session_key_short(self, obj):
        """Display shortened session key."""
        if obj.session_key:
            return f"{obj.session_key[:8]}..."
        return "N/A"
    session_key_short.short_description = _('Session')
