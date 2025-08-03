"""
Admin configuration for orders app.
"""

from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import Cart, CartItem, Order, OrderItem, Payment


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    fields = ['product', 'variant', 'gift_box', 'outfit', 'quantity', 'unit_price', 'total_price']
    readonly_fields = ['total_price', 'created_at']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """Admin configuration for Cart model."""

    inlines = [CartItemInline]

    list_display = [
        'id_short', 'user', 'session_key_short', 'item_count',
        'total_amount', 'status', 'created_at', 'updated_at'
    ]
    list_filter = ['status', 'created_at', 'updated_at']
    search_fields = ['user__email', 'session_key']
    ordering = ['-updated_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('user', 'session_key', 'currency')
        }),
        (_('Totals'), {
            'fields': ('subtotal', 'discount_amount', 'tax_amount', 'shipping_amount', 'total_amount')
        }),
        (_('Status & Timing'), {
            'fields': ('status', 'expires_at')
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def id_short(self, obj):
        """Display shortened ID."""
        return str(obj.id)[:8]
    id_short.short_description = _('ID')

    def session_key_short(self, obj):
        """Display shortened session key."""
        if obj.session_key:
            return f"{obj.session_key[:8]}..."
        return "N/A"
    session_key_short.short_description = _('Session')

    def item_count(self, obj):
        """Display item count."""
        return obj.item_count
    item_count.short_description = _('Items')

    actions = ['calculate_totals', 'mark_as_abandoned']

    def calculate_totals(self, request, queryset):
        """Recalculate totals for selected carts."""
        for cart in queryset:
            cart.calculate_totals()
        self.message_user(request, f"Recalculated totals for {queryset.count()} carts.")
    calculate_totals.short_description = _("Recalculate totals")

    def mark_as_abandoned(self, request, queryset):
        """Mark selected carts as abandoned."""
        updated = queryset.update(status='abandoned')
        self.message_user(request, f"Marked {updated} carts as abandoned.")
    mark_as_abandoned.short_description = _("Mark as abandoned")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    fields = ['item_name', 'item_sku', 'quantity', 'unit_price', 'total_price', 'is_fulfilled']
    readonly_fields = ['total_price', 'created_at']


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ['payment_method', 'amount', 'status', 'transaction_id', 'created_at']
    readonly_fields = ['created_at']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin configuration for Order model."""

    inlines = [OrderItemInline, PaymentInline]

    list_display = [
        'order_number', 'customer_name', 'customer_email', 'status',
        'payment_status', 'total_amount', 'item_count', 'created_at'
    ]
    list_filter = [
        'status', 'payment_status', 'payment_method',
        'created_at', 'shipped_at', 'delivered_at'
    ]
    search_fields = [
        'order_number', 'user__email', 'guest_email',
        'billing_address__name', 'tracking_number'
    ]
    ordering = ['-created_at']

    fieldsets = (
        (_('Order Information'), {
            'fields': ('order_number', 'user', 'guest_email')
        }),
        (_('Addresses'), {
            'fields': ('billing_address', 'shipping_address')
        }),
        (_('Totals'), {
            'fields': ('currency', 'subtotal', 'discount_amount', 'tax_amount', 'shipping_amount', 'total_amount')
        }),
        (_('Status'), {
            'fields': ('status', 'payment_status', 'payment_method')
        }),
        (_('Shipping'), {
            'fields': ('shipping_method', 'tracking_number', 'shipped_at', 'delivered_at')
        }),
        (_('Notes'), {
            'fields': ('customer_notes', 'admin_notes')
        }),
        (_('Integration'), {
            'fields': ('kiotviet_id',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    def customer_name(self, obj):
        """Display customer name."""
        return obj.customer_name
    customer_name.short_description = _('Customer')

    def customer_email(self, obj):
        """Display customer email."""
        return obj.customer_email
    customer_email.short_description = _('Email')

    def item_count(self, obj):
        """Display item count."""
        return obj.item_count
    item_count.short_description = _('Items')

    actions = ['mark_as_processing', 'mark_as_shipped', 'mark_as_delivered', 'cancel_orders']

    def mark_as_processing(self, request, queryset):
        """Mark selected orders as processing."""
        updated = queryset.filter(status='paid').update(status='processing')
        self.message_user(request, f"Marked {updated} orders as processing.")
    mark_as_processing.short_description = _("Mark as processing")

    def mark_as_shipped(self, request, queryset):
        """Mark selected orders as shipped."""
        from django.utils import timezone
        updated = queryset.filter(status='processing').update(status='shipped', shipped_at=timezone.now())
        self.message_user(request, f"Marked {updated} orders as shipped.")
    mark_as_shipped.short_description = _("Mark as shipped")

    def mark_as_delivered(self, request, queryset):
        """Mark selected orders as delivered."""
        from django.utils import timezone
        updated = queryset.filter(status='shipped').update(status='delivered', delivered_at=timezone.now())
        self.message_user(request, f"Marked {updated} orders as delivered.")
    mark_as_delivered.short_description = _("Mark as delivered")

    def cancel_orders(self, request, queryset):
        """Cancel selected orders."""
        count = 0
        for order in queryset:
            if order.cancel("Cancelled by admin"):
                count += 1
        self.message_user(request, f"Cancelled {count} orders.")
    cancel_orders.short_description = _("Cancel orders")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin configuration for Payment model."""

    list_display = [
        'transaction_id', 'order', 'payment_method', 'amount',
        'status', 'created_at', 'completed_at'
    ]
    list_filter = ['payment_method', 'status', 'created_at', 'completed_at']
    search_fields = ['transaction_id', 'external_id', 'order__order_number']
    ordering = ['-created_at']

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('order', 'payment_method', 'amount', 'currency')
        }),
        (_('Status'), {
            'fields': ('status', 'completed_at', 'expires_at')
        }),
        (_('External Info'), {
            'fields': ('transaction_id', 'external_id', 'qr_code_url', 'payment_url')
        }),
        (_('Gateway Response'), {
            'fields': ('gateway_response',),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['created_at', 'updated_at']

    actions = ['mark_as_completed', 'mark_as_failed']

    def mark_as_completed(self, request, queryset):
        """Mark selected payments as completed."""
        count = 0
        for payment in queryset.filter(status='pending'):
            payment.complete()
            count += 1
        self.message_user(request, f"Marked {count} payments as completed.")
    mark_as_completed.short_description = _("Mark as completed")

    def mark_as_failed(self, request, queryset):
        """Mark selected payments as failed."""
        count = 0
        for payment in queryset.filter(status='pending'):
            payment.fail("Marked as failed by admin")
            count += 1
        self.message_user(request, f"Marked {count} payments as failed.")
    mark_as_failed.short_description = _("Mark as failed")
