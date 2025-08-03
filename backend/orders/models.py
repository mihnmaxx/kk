"""
Shopping Cart and Order models for Kaydence & Kaiser project.
"""

import uuid
from decimal import Decimal
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class Cart(models.Model):
    """
    Unified shopping cart for regular products, gift boxes, and outfits
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='carts')

    # Session for guest users
    session_key = models.CharField(_('Session key'), max_length=40, blank=True)

    # Cart metadata
    currency = models.CharField(_('Currency'), max_length=3, default='VND')

    # Totals (calculated fields)
    subtotal = models.DecimalField(_('Subtotal'), max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(_('Discount amount'), max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_('Tax amount'), max_digits=12, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(_('Shipping amount'), max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(_('Total amount'), max_digits=12, decimal_places=2, default=0)

    # Status
    status = models.CharField(
        _('Status'),
        max_length=20,
        choices=[
            ('active', _('Active')),
            ('abandoned', _('Abandoned')),
            ('converted', _('Converted to Order')),
            ('expired', _('Expired')),
        ],
        default='active'
    )

    # Timestamps
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    expires_at = models.DateTimeField(_('Expires at'), null=True, blank=True)

    class Meta:
        verbose_name = _('Cart')
        verbose_name_plural = _('Carts')
        db_table = 'carts'
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['session_key']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        if self.user:
            return f"Cart for {self.user.email}"
        return f"Guest Cart ({self.session_key[:8]})"

    @property
    def item_count(self):
        """Get total number of items in cart"""
        return sum(item.quantity for item in self.items.all())

    @property
    def is_empty(self):
        """Check if cart is empty"""
        return self.item_count == 0

    def calculate_totals(self):
        """Calculate and update cart totals"""
        items = self.items.all()

        # Calculate subtotal
        self.subtotal = sum(item.total_price for item in items)

        # Calculate tax (if applicable)
        self.tax_amount = Decimal('0.00')  # Vietnam doesn't have VAT on children's clothing

        # Calculate shipping (free shipping over certain amount)
        if self.subtotal >= Decimal('500000'):  # Free shipping over 500k VND
            self.shipping_amount = Decimal('0.00')
        else:
            self.shipping_amount = Decimal('30000')  # 30k VND shipping fee

        # Calculate total
        self.total_amount = self.subtotal - self.discount_amount + self.tax_amount + self.shipping_amount

        self.save(update_fields=['subtotal', 'discount_amount', 'tax_amount', 'shipping_amount', 'total_amount'])
        return self.total_amount

    def clear(self):
        """Clear all items from cart"""
        self.items.all().delete()
        self.calculate_totals()

    def merge_with(self, other_cart):
        """Merge another cart into this one"""
        for item in other_cart.items.all():
            existing_item = self.items.filter(
                product=item.product,
                variant=item.variant,
                gift_box=item.gift_box,
                outfit=item.outfit
            ).first()

            if existing_item:
                existing_item.quantity += item.quantity
                existing_item.save()
            else:
                item.cart = self
                item.save()

        other_cart.delete()
        self.calculate_totals()


class CartItem(models.Model):
    """
    Items in shopping cart - supports products, gift boxes, and outfits
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')

    # Item types (only one should be filled)
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, null=True, blank=True)
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.CASCADE, null=True, blank=True)
    gift_box = models.ForeignKey('giftboxes.GiftBox', on_delete=models.CASCADE, null=True, blank=True)
    outfit = models.ForeignKey('outfits.Outfit', on_delete=models.CASCADE, null=True, blank=True)

    # Item details
    quantity = models.IntegerField(_('Quantity'), default=1, validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(
        _('Unit price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Price per unit at time of adding to cart')
    )

    # Customization
    custom_message = models.TextField(_('Custom message'), blank=True)
    gift_wrap = models.BooleanField(_('Gift wrap'), default=False)

    # Timestamps
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Cart Item')
        verbose_name_plural = _('Cart Items')
        db_table = 'cart_items'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['cart']),
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
            models.Index(fields=['gift_box']),
            models.Index(fields=['outfit']),
        ]

    def __str__(self):
        item_name = self.get_item_name()
        return f"{self.cart} - {item_name} x{self.quantity}"

    def save(self, *args, **kwargs):
        # Set unit price if not provided
        if not self.unit_price:
            self.unit_price = self.get_current_price()
        super().save(*args, **kwargs)

        # Update cart totals
        self.cart.calculate_totals()

    def delete(self, *args, **kwargs):
        cart = self.cart
        super().delete(*args, **kwargs)
        # Update cart totals after deletion
        cart.calculate_totals()

    def get_item_name(self):
        """Get display name for the item"""
        if self.gift_box:
            return self.gift_box.name
        elif self.outfit:
            return self.outfit.name
        elif self.variant:
            return f"{self.product.name_vi} - {self.variant.name}"
        elif self.product:
            return self.product.name_vi
        return "Unknown Item"

    def get_item_type(self):
        """Get item type for display"""
        if self.gift_box:
            return "gift_box"
        elif self.outfit:
            return "outfit"
        elif self.variant:
            return "variant"
        elif self.product:
            return "product"
        return "unknown"

    def get_current_price(self):
        """Get current price of the item"""
        if self.gift_box:
            return self.gift_box.total_price
        elif self.outfit:
            return self.outfit.total_price
        elif self.variant:
            return self.variant.current_price
        elif self.product:
            return self.product.current_price
        return Decimal('0.00')

    @property
    def total_price(self):
        """Calculate total price for this item"""
        return self.unit_price * self.quantity

    @property
    def item_type(self):
        """Get the type of item"""
        if self.gift_box:
            return 'gift_box'
        elif self.outfit:
            return 'outfit'
        elif self.variant:
            return 'variant'
        elif self.product:
            return 'product'
        return 'unknown'

    def can_increase_quantity(self):
        """Check if quantity can be increased (stock availability)"""
        if self.gift_box or self.outfit:
            return True  # No stock limit for gift boxes and outfits

        if self.variant:
            return self.variant.available_quantity >= (self.quantity + 1)
        elif self.product and self.product.track_inventory:
            return self.product.stock_quantity >= (self.quantity + 1)

        return True  # No stock tracking

    def increase_quantity(self, amount=1):
        """Increase item quantity"""
        if self.can_increase_quantity():
            self.quantity += amount
            self.save()
            return True
        return False

    def decrease_quantity(self, amount=1):
        """Decrease item quantity"""
        if self.quantity > amount:
            self.quantity -= amount
            self.save()
            return True
        elif self.quantity == amount:
            self.delete()
            return True
        return False


class Order(models.Model):
    """
    Customer orders created from carts
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(_('Order number'), max_length=20, unique=True, blank=True)

    # Customer info
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='orders')
    guest_email = models.EmailField(_('Guest email'), blank=True)

    # Billing & Shipping addresses
    billing_address = models.JSONField(_('Billing address'), default=dict)
    shipping_address = models.JSONField(_('Shipping address'), default=dict)

    # Order totals
    currency = models.CharField(_('Currency'), max_length=3, default='VND')
    subtotal = models.DecimalField(_('Subtotal'), max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    discount_amount = models.DecimalField(_('Discount amount'), max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_('Tax amount'), max_digits=12, decimal_places=2, default=0)
    shipping_amount = models.DecimalField(_('Shipping amount'), max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(_('Total amount'), max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    # Order status
    status = models.CharField(
        _('Order status'),
        max_length=20,
        choices=[
            ('pending', _('Pending Payment')),
            ('paid', _('Paid')),
            ('processing', _('Processing')),
            ('shipped', _('Shipped')),
            ('delivered', _('Delivered')),
            ('cancelled', _('Cancelled')),
            ('refunded', _('Refunded')),
        ],
        default='pending'
    )

    # Payment info
    payment_method = models.CharField(
        _('Payment method'),
        max_length=20,
        choices=[
            ('payos', _('PayOS QR')),
            ('momo', _('MoMo')),
            ('bank_transfer', _('Bank Transfer')),
            ('cod', _('Cash on Delivery')),
        ],
        blank=True
    )
    payment_status = models.CharField(
        _('Payment status'),
        max_length=20,
        choices=[
            ('pending', _('Pending')),
            ('paid', _('Paid')),
            ('failed', _('Failed')),
            ('refunded', _('Refunded')),
            ('partial_refund', _('Partial Refund')),
        ],
        default='pending'
    )

    # Shipping info
    shipping_method = models.CharField(_('Shipping method'), max_length=50, blank=True)
    tracking_number = models.CharField(_('Tracking number'), max_length=100, blank=True)

    # Notes
    customer_notes = models.TextField(_('Customer notes'), blank=True)
    admin_notes = models.TextField(_('Admin notes'), blank=True)

    # Integration
    kiotviet_id = models.CharField(_('KiotViet ID'), max_length=100, blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    shipped_at = models.DateTimeField(_('Shipped at'), null=True, blank=True)
    delivered_at = models.DateTimeField(_('Delivered at'), null=True, blank=True)

    class Meta:
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        db_table = 'orders'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['order_number']),
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['guest_email']),
            models.Index(fields=['kiotviet_id']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Order {self.order_number}"

    def save(self, *args, **kwargs):
        # Generate order number if not exists
        if not self.order_number:
            from django.utils import timezone
            now = timezone.now()
            self.order_number = f"KK{now.strftime('%Y%m%d')}{str(self.id)[:8].upper()}"
        super().save(*args, **kwargs)

    @property
    def customer_email(self):
        """Get customer email (user or guest)"""
        return self.user.email if self.user else self.guest_email

    @property
    def customer_name(self):
        """Get customer name"""
        if self.user:
            return self.user.full_name or self.user.username
        elif self.billing_address.get('name'):
            return self.billing_address['name']
        return "Guest Customer"

    @property
    def item_count(self):
        """Get total number of items in order"""
        return sum(item.quantity for item in self.items.all())

    @property
    def is_paid(self):
        """Check if order is paid"""
        return self.payment_status == 'paid'

    @property
    def can_cancel(self):
        """Check if order can be cancelled"""
        return self.status in ['pending', 'paid'] and self.payment_status != 'refunded'

    @property
    def can_refund(self):
        """Check if order can be refunded"""
        return self.payment_status == 'paid' and self.status not in ['refunded', 'cancelled']

    def get_absolute_url(self):
        """Get order URL"""
        return f"/orders/{self.order_number}/"

    def cancel(self, reason=""):
        """Cancel the order"""
        if self.can_cancel:
            self.status = 'cancelled'
            if reason:
                self.admin_notes = f"{self.admin_notes}\nCancelled: {reason}".strip()
            self.save()
            return True
        return False


class OrderItem(models.Model):
    """
    Items in an order
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')

    # Item types (only one should be filled)
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, null=True, blank=True)
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.CASCADE, null=True, blank=True)
    gift_box = models.ForeignKey('giftboxes.GiftBox', on_delete=models.CASCADE, null=True, blank=True)
    outfit = models.ForeignKey('outfits.Outfit', on_delete=models.CASCADE, null=True, blank=True)

    # Item details (snapshot at time of order)
    item_name = models.CharField(_('Item name'), max_length=255)
    item_sku = models.CharField(_('Item SKU'), max_length=100, blank=True)
    quantity = models.IntegerField(_('Quantity'), validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(_('Unit price'), max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    total_price = models.DecimalField(_('Total price'), max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    # Item metadata (snapshot)
    item_data = models.JSONField(_('Item data'), default=dict, blank=True)

    # Customization
    custom_message = models.TextField(_('Custom message'), blank=True)
    gift_wrap = models.BooleanField(_('Gift wrap'), default=False)

    # Fulfillment
    is_fulfilled = models.BooleanField(_('Fulfilled'), default=False)
    fulfilled_at = models.DateTimeField(_('Fulfilled at'), null=True, blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Order Item')
        verbose_name_plural = _('Order Items')
        db_table = 'order_items'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['order']),
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
            models.Index(fields=['gift_box']),
            models.Index(fields=['outfit']),
            models.Index(fields=['is_fulfilled']),
        ]

    def __str__(self):
        return f"{self.order.order_number} - {self.item_name} x{self.quantity}"

    def save(self, *args, **kwargs):
        # Calculate total price
        self.total_price = self.unit_price * self.quantity
        super().save(*args, **kwargs)

    @property
    def item_type(self):
        """Get the type of item"""
        if self.gift_box:
            return 'gift_box'
        elif self.outfit:
            return 'outfit'
        elif self.variant:
            return 'variant'
        elif self.product:
            return 'product'
        return 'unknown'

    def fulfill(self):
        """Mark item as fulfilled"""
        from django.utils import timezone
        self.is_fulfilled = True
        self.fulfilled_at = timezone.now()
        self.save()


class Payment(models.Model):
    """
    Payment records for orders
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')

    # Payment details
    payment_method = models.CharField(
        _('Payment method'),
        max_length=20,
        choices=[
            ('payos', _('PayOS QR')),
            ('momo', _('MoMo')),
            ('bank_transfer', _('Bank Transfer')),
            ('cod', _('Cash on Delivery')),
        ]
    )

    amount = models.DecimalField(_('Amount'), max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    currency = models.CharField(_('Currency'), max_length=3, default='VND')

    # Payment status
    status = models.CharField(
        _('Payment status'),
        max_length=20,
        choices=[
            ('pending', _('Pending')),
            ('processing', _('Processing')),
            ('completed', _('Completed')),
            ('failed', _('Failed')),
            ('cancelled', _('Cancelled')),
            ('refunded', _('Refunded')),
        ],
        default='pending'
    )

    # External payment info
    transaction_id = models.CharField(_('Transaction ID'), max_length=255, blank=True)
    external_id = models.CharField(_('External ID'), max_length=255, blank=True)
    gateway_response = models.JSONField(_('Gateway response'), default=dict, blank=True)

    # QR Code for PayOS/MoMo
    qr_code_url = models.URLField(_('QR Code URL'), blank=True)
    payment_url = models.URLField(_('Payment URL'), blank=True)

    # Timestamps
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)
    completed_at = models.DateTimeField(_('Completed at'), null=True, blank=True)
    expires_at = models.DateTimeField(_('Expires at'), null=True, blank=True)

    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        db_table = 'payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order']),
            models.Index(fields=['status']),
            models.Index(fields=['transaction_id']),
            models.Index(fields=['external_id']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Payment {self.transaction_id} for {self.order.order_number}"

    @property
    def is_completed(self):
        """Check if payment is completed"""
        return self.status == 'completed'

    @property
    def is_pending(self):
        """Check if payment is pending"""
        return self.status in ['pending', 'processing']

    @property
    def is_failed(self):
        """Check if payment failed"""
        return self.status in ['failed', 'cancelled']

    def complete(self, transaction_id=None, gateway_response=None):
        """Mark payment as completed"""
        from django.utils import timezone
        self.status = 'completed'
        self.completed_at = timezone.now()

        if transaction_id:
            self.transaction_id = transaction_id
        if gateway_response:
            self.gateway_response = gateway_response

        self.save()

        # Update order payment status
        self.order.payment_status = 'paid'
        if self.order.status == 'pending':
            self.order.status = 'paid'
        self.order.save()

    def fail(self, reason="", gateway_response=None):
        """Mark payment as failed"""
        self.status = 'failed'
        if gateway_response:
            self.gateway_response = gateway_response
        if reason:
            self.gateway_response['failure_reason'] = reason
        self.save()

        # Update order payment status
        self.order.payment_status = 'failed'
        self.order.save()
