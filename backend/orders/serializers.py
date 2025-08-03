"""
Serializers for orders app.
"""

from rest_framework import serializers
from django.utils import translation
from django.contrib.auth import get_user_model
from decimal import Decimal

from .models import Cart, CartItem, Order, OrderItem, Payment
from products.models import Product, ProductVariant
from giftboxes.models import GiftBox
from outfits.models import Outfit

User = get_user_model()


class CartItemProductSerializer(serializers.ModelSerializer):
    """
    Simplified product serializer for cart items
    """
    name = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    current_price = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'sku', 'image_url', 'current_price']
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_image_url(self, obj):
        first_image = obj.images.first()
        if first_image and first_image.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url
        return None
    
    def get_current_price(self, obj):
        return float(obj.current_price)


class CartItemVariantSerializer(serializers.ModelSerializer):
    """
    Simplified variant serializer for cart items
    """
    current_price = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductVariant
        fields = ['id', 'name', 'sku', 'current_price']
    
    def get_current_price(self, obj):
        return float(obj.current_price)


class CartItemGiftBoxSerializer(serializers.ModelSerializer):
    """
    Simplified gift box serializer for cart items
    """
    total_price = serializers.SerializerMethodField()
    
    class Meta:
        model = GiftBox
        fields = ['id', 'name', 'total_price']
    
    def get_total_price(self, obj):
        return float(obj.total_price)


class CartItemOutfitSerializer(serializers.ModelSerializer):
    """
    Simplified outfit serializer for cart items
    """
    total_price = serializers.SerializerMethodField()
    
    class Meta:
        model = Outfit
        fields = ['id', 'name', 'total_price']
    
    def get_total_price(self, obj):
        return float(obj.total_price)


class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for cart items
    """
    product = CartItemProductSerializer(read_only=True)
    variant = CartItemVariantSerializer(read_only=True)
    gift_box = CartItemGiftBoxSerializer(read_only=True)
    outfit = CartItemOutfitSerializer(read_only=True)
    
    item_name = serializers.ReadOnlyField(source='get_item_name')
    item_type = serializers.ReadOnlyField(source='get_item_type')
    current_price = serializers.ReadOnlyField(source='get_current_price')
    total_price = serializers.ReadOnlyField()
    
    # Write fields for adding/updating items
    product_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    variant_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    gift_box_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    outfit_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'variant', 'gift_box', 'outfit',
            'quantity', 'unit_price', 'custom_message', 'gift_wrap',
            'item_name', 'item_type', 'current_price', 'total_price',
            'product_id', 'variant_id', 'gift_box_id', 'outfit_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'unit_price', 'created_at', 'updated_at']
    
    def validate(self, data):
        """
        Validate that exactly one item type is provided
        """
        item_fields = ['product_id', 'variant_id', 'gift_box_id', 'outfit_id']
        provided_items = [field for field in item_fields if data.get(field)]
        
        if len(provided_items) != 1:
            raise serializers.ValidationError(
                "Exactly one item type must be provided (product, variant, gift_box, or outfit)"
            )
        
        # Validate that variant belongs to product if both provided
        if data.get('variant_id') and data.get('product_id'):
            try:
                variant = ProductVariant.objects.get(id=data['variant_id'])
                product = Product.objects.get(id=data['product_id'])
                if variant.product != product:
                    raise serializers.ValidationError("Variant does not belong to the specified product")
            except (Product.DoesNotExist, ProductVariant.DoesNotExist):
                raise serializers.ValidationError("Invalid product or variant ID")
        
        return data


class CartSerializer(serializers.ModelSerializer):
    """
    Serializer for shopping cart
    """
    items = CartItemSerializer(many=True, read_only=True)
    item_count = serializers.ReadOnlyField()
    is_empty = serializers.ReadOnlyField()
    
    # Formatted totals
    subtotal_formatted = serializers.SerializerMethodField()
    total_amount_formatted = serializers.SerializerMethodField()
    shipping_amount_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = Cart
        fields = [
            'id', 'currency', 'subtotal', 'discount_amount', 'tax_amount',
            'shipping_amount', 'total_amount', 'status', 'items',
            'item_count', 'is_empty', 'subtotal_formatted', 
            'total_amount_formatted', 'shipping_amount_formatted',
            'created_at', 'updated_at', 'expires_at'
        ]
        read_only_fields = [
            'id', 'subtotal', 'tax_amount', 'shipping_amount', 'total_amount',
            'created_at', 'updated_at'
        ]
    
    def get_subtotal_formatted(self, obj):
        return f"{obj.subtotal:,.0f}đ"
    
    def get_total_amount_formatted(self, obj):
        return f"{obj.total_amount:,.0f}đ"
    
    def get_shipping_amount_formatted(self, obj):
        if obj.shipping_amount == 0:
            return "Miễn phí"
        return f"{obj.shipping_amount:,.0f}đ"


class AddToCartSerializer(serializers.Serializer):
    """
    Serializer for adding items to cart
    """
    # Item type (exactly one must be provided)
    product_id = serializers.UUIDField(required=False, allow_null=True)
    variant_id = serializers.UUIDField(required=False, allow_null=True)
    gift_box_id = serializers.UUIDField(required=False, allow_null=True)
    outfit_id = serializers.UUIDField(required=False, allow_null=True)
    
    # Item details
    quantity = serializers.IntegerField(min_value=1, default=1)
    custom_message = serializers.CharField(max_length=500, required=False, allow_blank=True)
    gift_wrap = serializers.BooleanField(default=False)
    
    def validate(self, data):
        """
        Validate that exactly one item type is provided
        """
        item_fields = ['product_id', 'variant_id', 'gift_box_id', 'outfit_id']
        provided_items = [field for field in item_fields if data.get(field)]
        
        if len(provided_items) != 1:
            raise serializers.ValidationError(
                "Exactly one item type must be provided (product, variant, gift_box, or outfit)"
            )
        
        return data


class UpdateCartItemSerializer(serializers.Serializer):
    """
    Serializer for updating cart item quantity
    """
    quantity = serializers.IntegerField(min_value=1)
    custom_message = serializers.CharField(max_length=500, required=False, allow_blank=True)
    gift_wrap = serializers.BooleanField(required=False)


class ConvertToGiftBoxSerializer(serializers.Serializer):
    """
    Serializer for converting cart items to gift box
    """
    item_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1,
        help_text="List of cart item IDs to convert to gift box"
    )
    gift_box_template_id = serializers.UUIDField(
        help_text="Gift box template to use"
    )
    gift_box_name = serializers.CharField(
        max_length=255,
        required=False,
        help_text="Custom name for the gift box"
    )
    selected_variants = serializers.ListField(
        child=serializers.UUIDField(),
        required=False,
        help_text="Selected gift box variants (seal, box, card)"
    )


class CartSummarySerializer(serializers.Serializer):
    """
    Serializer for cart summary (lightweight version)
    """
    item_count = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_amount_formatted = serializers.CharField()
    currency = serializers.CharField()

    def to_representation(self, cart):
        return {
            'item_count': cart.item_count,
            'total_amount': cart.total_amount,
            'total_amount_formatted': f"{cart.total_amount:,.0f}đ",
            'currency': cart.currency
        }


# Order Serializers

class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for order items
    """
    product = CartItemProductSerializer(read_only=True)
    variant = CartItemVariantSerializer(read_only=True)
    gift_box = CartItemGiftBoxSerializer(read_only=True)
    outfit = CartItemOutfitSerializer(read_only=True)

    item_name = serializers.ReadOnlyField(source='get_item_name')
    item_type = serializers.ReadOnlyField(source='get_item_type')
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'variant', 'gift_box', 'outfit',
            'quantity', 'unit_price', 'custom_message', 'gift_wrap',
            'item_name', 'item_type', 'total_price',
            'created_at'
        ]


class OrderSerializer(serializers.ModelSerializer):
    """
    Serializer for orders
    """
    items = OrderItemSerializer(many=True, read_only=True)
    customer_email = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)

    # Formatted amounts
    subtotal_formatted = serializers.SerializerMethodField()
    total_amount_formatted = serializers.SerializerMethodField()
    shipping_amount_formatted = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer_email', 'billing_address', 'shipping_address',
            'currency', 'subtotal', 'discount_amount', 'tax_amount', 'shipping_amount', 'total_amount',
            'status', 'status_display', 'payment_method', 'payment_status', 'payment_status_display',
            'shipping_method', 'tracking_number', 'customer_notes', 'admin_notes',
            'items', 'subtotal_formatted', 'total_amount_formatted', 'shipping_amount_formatted',
            'created_at', 'updated_at', 'shipped_at', 'delivered_at'
        ]
        read_only_fields = [
            'id', 'order_number', 'subtotal', 'tax_amount', 'shipping_amount', 'total_amount',
            'created_at', 'updated_at'
        ]

    def get_customer_email(self, obj):
        if obj.user:
            return obj.user.email
        return obj.guest_email

    def get_subtotal_formatted(self, obj):
        return f"{obj.subtotal:,.0f}đ"

    def get_total_amount_formatted(self, obj):
        return f"{obj.total_amount:,.0f}đ"

    def get_shipping_amount_formatted(self, obj):
        if obj.shipping_amount == 0:
            return "Miễn phí"
        return f"{obj.shipping_amount:,.0f}đ"


class CreateOrderSerializer(serializers.Serializer):
    """
    Serializer for creating orders from cart
    """
    # Customer info (for guest orders)
    guest_email = serializers.EmailField(required=False)

    # Addresses
    billing_address = serializers.JSONField()
    shipping_address = serializers.JSONField(required=False)
    use_billing_for_shipping = serializers.BooleanField(default=True)

    # Payment & Shipping
    payment_method = serializers.ChoiceField(
        choices=['payos', 'momo', 'bank_transfer', 'cod'],
        default='payos'
    )
    shipping_method = serializers.CharField(max_length=50, default='standard')

    # Notes
    customer_notes = serializers.CharField(max_length=1000, required=False, allow_blank=True)

    def validate(self, data):
        """
        Validate order data
        """
        request = self.context.get('request')

        # For guest users, email is required
        if not request.user.is_authenticated and not data.get('guest_email'):
            raise serializers.ValidationError("Email is required for guest orders")

        # Validate billing address
        billing_address = data.get('billing_address', {})
        required_fields = ['name', 'phone', 'address', 'city', 'district']
        for field in required_fields:
            if not billing_address.get(field):
                raise serializers.ValidationError(f"Billing address {field} is required")

        # Set shipping address if not provided
        if data.get('use_billing_for_shipping', True):
            data['shipping_address'] = billing_address
        elif not data.get('shipping_address'):
            raise serializers.ValidationError("Shipping address is required when use_billing_for_shipping is False")

        return data


class OrderSummarySerializer(serializers.ModelSerializer):
    """
    Lightweight order serializer for lists
    """
    customer_email = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    total_amount_formatted = serializers.SerializerMethodField()
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'customer_email', 'status', 'status_display',
            'total_amount', 'total_amount_formatted', 'item_count',
            'created_at', 'updated_at'
        ]

    def get_customer_email(self, obj):
        if obj.user:
            return obj.user.email
        return obj.guest_email

    def get_total_amount_formatted(self, obj):
        return f"{obj.total_amount:,.0f}đ"

    def get_item_count(self, obj):
        return obj.items.count()


class UpdateOrderStatusSerializer(serializers.Serializer):
    """
    Serializer for updating order status
    """
    status = serializers.ChoiceField(
        choices=['pending', 'paid', 'processing', 'shipped', 'delivered', 'cancelled', 'refunded']
    )
    admin_notes = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    tracking_number = serializers.CharField(max_length=100, required=False, allow_blank=True)
