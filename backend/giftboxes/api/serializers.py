"""
Gift Box API serializers for Kaydence & Kaiser project.
"""

from rest_framework import serializers
from django.utils import translation
from django.db.models import Count, Avg
from ..models import (
    GiftBoxTemplate,
    GiftBoxVariant,
    GiftBox,
    GiftBoxItem,
    GiftBoxSelectedVariant,
    DiscountCode,
    PricingRule,
    ProductBundle,
    PreviewTheme,
    GiftBoxShare,
    ShareAnalytics
)
from products.api.serializers import ProductListSerializer, ProductVariantSerializer


class GiftBoxVariantSerializer(serializers.ModelSerializer):
    """Serializer for GiftBoxVariant model."""
    
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    
    class Meta:
        model = GiftBoxVariant
        fields = [
            'id', 'name', 'description', 'variant_type', 'price',
            'color', 'material', 'size', 'image', 'sort_order',
            'is_active', 'is_default'
        ]
    
    def get_name(self, obj):
        """Get name based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_description(self, obj):
        """Get description based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.description_en:
            return obj.description_en
        return obj.description_vi


class GiftBoxTemplateListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for template listing."""
    
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    seo_title = serializers.SerializerMethodField()
    seo_description = serializers.SerializerMethodField()
    
    # Statistics
    total_gift_boxes = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = GiftBoxTemplate
        fields = [
            'id', 'name', 'slug', 'description', 'template_type', 'age_group',
            'base_price', 'min_items', 'max_items', 'image', 'sort_order',
            'is_active', 'is_featured', 'seo_title', 'seo_description',
            'total_gift_boxes', 'average_rating'
        ]
    
    def get_name(self, obj):
        """Get name based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_description(self, obj):
        """Get description based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.description_en:
            return obj.description_en
        return obj.description_vi
    
    def get_seo_title(self, obj):
        """Get SEO title based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.seo_title_en:
            return obj.seo_title_en
        return obj.seo_title_vi or obj.name
    
    def get_seo_description(self, obj):
        """Get SEO description based on current language."""
        lang = translation.get_language()
        if lang == 'en' and obj.seo_description_en:
            return obj.seo_description_en
        return obj.seo_description_vi or obj.description
    
    def get_total_gift_boxes(self, obj):
        """Get total number of gift boxes created from this template."""
        return obj.gift_boxes.filter(status__in=['completed', 'ordered']).count()
    
    def get_average_rating(self, obj):
        """Get average rating for this template (placeholder for future rating system)."""
        # TODO: Implement when rating system is added
        return 4.5


class GiftBoxTemplateDetailSerializer(GiftBoxTemplateListSerializer):
    """Detailed serializer for template detail view."""
    
    variants = GiftBoxVariantSerializer(many=True, read_only=True)
    suggested_products = serializers.SerializerMethodField()
    variants_by_type = serializers.SerializerMethodField()
    
    class Meta(GiftBoxTemplateListSerializer.Meta):
        fields = GiftBoxTemplateListSerializer.Meta.fields + [
            'variants', 'suggested_products', 'variants_by_type',
            'created_at', 'updated_at'
        ]
    
    def get_suggested_products(self, obj):
        """Get suggested products for this template."""
        from products.models import Product
        
        if not obj.suggested_items:
            return []
        
        products = Product.objects.filter(
            id__in=obj.suggested_items,
            is_active=True
        ).select_related('category')
        
        return ProductListSerializer(products, many=True, context=self.context).data
    
    def get_variants_by_type(self, obj):
        """Group variants by type for easier frontend handling."""
        variants_by_type = {}
        for variant in obj.variants.filter(is_active=True).order_by('sort_order'):
            variant_type = variant.variant_type
            if variant_type not in variants_by_type:
                variants_by_type[variant_type] = []
            variants_by_type[variant_type].append(
                GiftBoxVariantSerializer(variant, context=self.context).data
            )
        return variants_by_type


class GiftBoxItemSerializer(serializers.ModelSerializer):
    """Serializer for GiftBoxItem model."""
    
    product = ProductListSerializer(read_only=True)
    variant = ProductVariantSerializer(read_only=True)
    total_price = serializers.ReadOnlyField()
    savings = serializers.ReadOnlyField()
    is_free_gift = serializers.ReadOnlyField()
    
    class Meta:
        model = GiftBoxItem
        fields = [
            'id', 'product', 'variant', 'quantity', 'price', 'gift_box_price',
            'custom_message', 'gift_wrap', 'total_price', 'savings', 'is_free_gift',
            'created_at'
        ]


class GiftBoxSelectedVariantSerializer(serializers.ModelSerializer):
    """Serializer for GiftBoxSelectedVariant model."""
    
    variant = GiftBoxVariantSerializer(read_only=True)
    
    class Meta:
        model = GiftBoxSelectedVariant
        fields = ['id', 'variant', 'created_at']


class GiftBoxListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for gift box listing."""
    
    template = GiftBoxTemplateListSerializer(read_only=True)
    item_count = serializers.ReadOnlyField()
    is_complete = serializers.ReadOnlyField()
    
    class Meta:
        model = GiftBox
        fields = [
            'id', 'template', 'name', 'recipient_name', 'recipient_age',
            'total_price', 'status', 'item_count', 'is_complete',
            'share_token', 'is_public', 'created_at', 'updated_at'
        ]


class GiftBoxDetailSerializer(GiftBoxListSerializer):
    """Detailed serializer for gift box detail view."""
    
    items = GiftBoxItemSerializer(many=True, read_only=True)
    selected_variants = GiftBoxSelectedVariantSerializer(many=True, read_only=True)
    
    class Meta(GiftBoxListSerializer.Meta):
        fields = GiftBoxListSerializer.Meta.fields + [
            'custom_message', 'base_price', 'variant_price', 'items_price',
            'discount_amount', 'items', 'selected_variants'
        ]


class CreateGiftBoxSerializer(serializers.ModelSerializer):
    """Serializer for creating a new gift box."""
    
    class Meta:
        model = GiftBox
        fields = [
            'template', 'name', 'custom_message', 'recipient_name', 'recipient_age'
        ]
    
    def create(self, validated_data):
        """Create a new gift box with initial pricing."""
        request = self.context.get('request')
        
        # Set user if authenticated
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        else:
            # Set session key for guest users
            validated_data['session_key'] = request.session.session_key
        
        gift_box = super().create(validated_data)
        
        # Calculate initial pricing
        gift_box.calculate_total_price()
        
        return gift_box


class UpdateGiftBoxSerializer(serializers.ModelSerializer):
    """Serializer for updating gift box details."""
    
    class Meta:
        model = GiftBox
        fields = [
            'name', 'custom_message', 'recipient_name', 'recipient_age', 'is_public'
        ]


class AddGiftBoxItemSerializer(serializers.Serializer):
    """Serializer for adding items to gift box."""
    
    product_id = serializers.IntegerField()
    variant_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(min_value=1, default=1)
    custom_message = serializers.CharField(max_length=500, required=False, allow_blank=True)
    gift_wrap = serializers.BooleanField(default=False)
    gift_box_price = serializers.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        required=False, 
        allow_null=True
    )
    
    def validate(self, data):
        """Validate product and variant existence."""
        from products.models import Product, ProductVariant
        
        try:
            product = Product.objects.get(id=data['product_id'], is_active=True)
            data['product'] = product
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product not found or inactive.")
        
        if data.get('variant_id'):
            try:
                variant = ProductVariant.objects.get(
                    id=data['variant_id'], 
                    product=product, 
                    is_active=True
                )
                data['variant'] = variant
            except ProductVariant.DoesNotExist:
                raise serializers.ValidationError("Product variant not found or inactive.")
        
        return data


class SelectGiftBoxVariantsSerializer(serializers.Serializer):
    """Serializer for selecting gift box variants."""
    
    variant_ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False
    )
    
    def validate_variant_ids(self, value):
        """Validate that all variants exist and belong to the same template."""
        variants = GiftBoxVariant.objects.filter(id__in=value, is_active=True)
        
        if len(variants) != len(value):
            raise serializers.ValidationError("Some variants not found or inactive.")
        
        # Check that variants belong to the same template
        templates = set(variant.template_id for variant in variants)
        if len(templates) > 1:
            raise serializers.ValidationError("All variants must belong to the same template.")
        
        # Check for duplicate variant types
        variant_types = [variant.variant_type for variant in variants]
        if len(variant_types) != len(set(variant_types)):
            raise serializers.ValidationError("Cannot select multiple variants of the same type.")
        
        return value


class GiftBoxPriceCalculationSerializer(serializers.Serializer):
    """Serializer for gift box price calculation."""
    
    template_id = serializers.IntegerField()
    variant_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )
    items = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list
    )
    discount_code = serializers.CharField(max_length=50, required=False, allow_blank=True)
    
    def validate_template_id(self, value):
        """Validate template exists."""
        try:
            template = GiftBoxTemplate.objects.get(id=value, is_active=True)
            return template
        except GiftBoxTemplate.DoesNotExist:
            raise serializers.ValidationError("Template not found or inactive.")
    
    def validate_variant_ids(self, value):
        """Validate variants exist."""
        if not value:
            return []
        
        variants = GiftBoxVariant.objects.filter(id__in=value, is_active=True)
        if len(variants) != len(value):
            raise serializers.ValidationError("Some variants not found or inactive.")
        
        return variants
    
    def validate_items(self, value):
        """Validate items format."""
        from products.models import Product, ProductVariant
        
        validated_items = []
        for item in value:
            if 'product_id' not in item or 'quantity' not in item:
                raise serializers.ValidationError("Each item must have product_id and quantity.")
            
            try:
                product = Product.objects.get(id=item['product_id'], is_active=True)
                item_data = {
                    'product': product,
                    'quantity': item['quantity'],
                    'variant': None
                }
                
                if 'variant_id' in item and item['variant_id']:
                    variant = ProductVariant.objects.get(
                        id=item['variant_id'], 
                        product=product, 
                        is_active=True
                    )
                    item_data['variant'] = variant
                
                validated_items.append(item_data)
            except (Product.DoesNotExist, ProductVariant.DoesNotExist):
                raise serializers.ValidationError(f"Product or variant not found for item {item}.")
        
        return validated_items


class DiscountCodeSerializer(serializers.ModelSerializer):
    """Serializer for DiscountCode model."""

    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    is_valid_now = serializers.SerializerMethodField()
    usage_percentage = serializers.SerializerMethodField()

    class Meta:
        model = DiscountCode
        fields = [
            'id', 'code', 'name', 'description', 'discount_type', 'discount_value',
            'min_order_amount', 'max_discount_amount', 'usage_limit', 'usage_count',
            'usage_limit_per_user', 'valid_from', 'valid_until', 'is_active',
            'is_valid_now', 'usage_percentage'
        ]

    def get_name(self, obj):
        """Get name based on current language."""
        return obj.name

    def get_description(self, obj):
        """Get description based on current language."""
        return obj.description

    def get_is_valid_now(self, obj):
        """Check if discount code is currently valid."""
        is_valid, message = obj.is_valid()
        return is_valid

    def get_usage_percentage(self, obj):
        """Get usage percentage."""
        if obj.usage_limit:
            return (obj.usage_count / obj.usage_limit) * 100
        return 0


class ValidateDiscountCodeSerializer(serializers.Serializer):
    """Serializer for validating discount codes."""

    code = serializers.CharField(max_length=50)
    template_id = serializers.IntegerField()
    order_amount = serializers.DecimalField(max_digits=10, decimal_places=2)

    def validate_code(self, value):
        """Validate discount code exists."""
        try:
            discount_code = DiscountCode.objects.get(code=value.upper())
            return discount_code
        except DiscountCode.DoesNotExist:
            raise serializers.ValidationError("Mã giảm giá không tồn tại")

    def validate_template_id(self, value):
        """Validate template exists."""
        try:
            template = GiftBoxTemplate.objects.get(id=value, is_active=True)
            return template
        except GiftBoxTemplate.DoesNotExist:
            raise serializers.ValidationError("Template không tồn tại")


class PricingRuleSerializer(serializers.ModelSerializer):
    """Serializer for PricingRule model."""

    name = serializers.SerializerMethodField()
    is_valid_now = serializers.SerializerMethodField()

    class Meta:
        model = PricingRule
        fields = [
            'id', 'name', 'rule_type', 'conditions', 'discount_type', 'discount_value',
            'max_discount_amount', 'priority', 'is_active', 'valid_from', 'valid_until',
            'is_valid_now'
        ]

    def get_name(self, obj):
        """Get name based on current language."""
        return obj.name

    def get_is_valid_now(self, obj):
        """Check if pricing rule is currently valid."""
        return obj.is_valid()


class AdvancedPriceCalculationSerializer(serializers.Serializer):
    """Advanced serializer for gift box price calculation with discounts and rules."""

    template_id = serializers.IntegerField()
    variant_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )
    items = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        default=list
    )
    discount_code = serializers.CharField(max_length=50, required=False, allow_blank=True)

    # User context for loyalty discounts
    user_tier = serializers.CharField(max_length=20, required=False, default='bronze')

    # Shipping information
    shipping_method = serializers.CharField(max_length=50, required=False, default='standard')
    shipping_address = serializers.DictField(required=False, default=dict)

    def validate_template_id(self, value):
        """Validate template exists."""
        try:
            template = GiftBoxTemplate.objects.get(id=value, is_active=True)
            return template
        except GiftBoxTemplate.DoesNotExist:
            raise serializers.ValidationError("Template not found or inactive.")

    def validate_variant_ids(self, value):
        """Validate variants exist."""
        if not value:
            return []

        variants = GiftBoxVariant.objects.filter(id__in=value, is_active=True)
        if len(variants) != len(value):
            raise serializers.ValidationError("Some variants not found or inactive.")

        return variants

    def validate_items(self, value):
        """Validate items format."""
        from products.models import Product, ProductVariant

        validated_items = []
        for item in value:
            if 'product_id' not in item or 'quantity' not in item:
                raise serializers.ValidationError("Each item must have product_id and quantity.")

            try:
                product = Product.objects.get(id=item['product_id'], is_active=True)
                item_data = {
                    'product': product,
                    'quantity': item['quantity'],
                    'variant': None
                }

                if 'variant_id' in item and item['variant_id']:
                    variant = ProductVariant.objects.get(
                        id=item['variant_id'],
                        product=product,
                        is_active=True
                    )
                    item_data['variant'] = variant

                validated_items.append(item_data)
            except (Product.DoesNotExist, ProductVariant.DoesNotExist):
                raise serializers.ValidationError(f"Product or variant not found for item {item}.")

        return validated_items

    def validate_discount_code(self, value):
        """Validate discount code if provided."""
        if not value:
            return None

        try:
            discount_code = DiscountCode.objects.get(code=value.upper(), is_active=True)
            is_valid, message = discount_code.is_valid()
            if not is_valid:
                raise serializers.ValidationError(message)
            return discount_code
        except DiscountCode.DoesNotExist:
            raise serializers.ValidationError("Mã giảm giá không tồn tại hoặc không còn hiệu lực")


class RecommendationRequestSerializer(serializers.Serializer):
    """Serializer for recommendation requests."""

    AGE_GROUP_CHOICES = [
        ('baby', 'Baby (0-3 years)'),
        ('girls', 'Girls (2-10 years)'),
        ('boys', 'Boys (2-10 years)'),
        ('unisex', 'Unisex'),
    ]

    OCCASION_CHOICES = [
        ('birthday', 'Birthday'),
        ('newborn', 'Newborn'),
        ('seasonal', 'Seasonal'),
        ('holiday', 'Holiday'),
        ('general', 'General'),
    ]

    age_group = serializers.ChoiceField(choices=AGE_GROUP_CHOICES, required=False)
    occasion = serializers.ChoiceField(choices=OCCASION_CHOICES, required=False)
    budget_min = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    budget_max = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    exclude_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )
    limit = serializers.IntegerField(min_value=1, max_value=20, default=6)


class TemplateRecommendationSerializer(serializers.ModelSerializer):
    """Serializer for template recommendations."""

    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    recommendation_reason = serializers.CharField(read_only=True)
    confidence_score = serializers.FloatField(read_only=True)

    class Meta:
        model = GiftBoxTemplate
        fields = [
            'id', 'name', 'description', 'age_group', 'template_type',
            'base_price', 'max_items', 'is_featured',
            'recommendation_reason', 'confidence_score'
        ]

    def get_name(self, obj):
        return obj.name

    def get_description(self, obj):
        return obj.description


class ProductRecommendationSerializer(serializers.Serializer):
    """Serializer for product recommendations."""

    product = serializers.SerializerMethodField()
    reason = serializers.CharField()
    confidence = serializers.FloatField()

    def get_product(self, obj):
        from products.api.serializers import ProductSerializer
        return ProductSerializer(obj['product']).data


class BundleRecommendationSerializer(serializers.ModelSerializer):
    """Serializer for bundle recommendations."""

    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    products = serializers.SerializerMethodField()
    savings_amount = serializers.SerializerMethodField()

    class Meta:
        model = ProductBundle
        fields = [
            'id', 'name', 'description', 'bundle_type', 'age_group', 'occasion',
            'original_price', 'bundle_price', 'discount_percentage', 'savings_amount',
            'products', 'view_count', 'purchase_count', 'is_featured'
        ]

    def get_name(self, obj):
        return obj.name

    def get_description(self, obj):
        return obj.description

    def get_products(self, obj):
        try:
            from products.api.serializers import ProductSerializer
            bundle_products = obj.bundle_products.select_related('product').all()
            return [
                {
                    'product': {
                        'id': bp.product.id,
                        'name': bp.product.name_vi,
                        'price': str(bp.product.price)
                    },
                    'quantity': bp.quantity,
                    'is_primary': bp.is_primary
                }
                for bp in bundle_products
            ]
        except ImportError:
            # Products app not available
            return []

    def get_savings_amount(self, obj):
        return str(obj.savings_amount)


class RecommendationResponseSerializer(serializers.Serializer):
    """Serializer for recommendation responses."""

    templates = TemplateRecommendationSerializer(many=True, required=False)
    products = ProductRecommendationSerializer(many=True, required=False)
    bundles = BundleRecommendationSerializer(many=True, required=False)

    recommendation_type = serializers.CharField()
    context = serializers.DictField()
    total_count = serializers.IntegerField()

    # Analytics
    user_preferences = serializers.DictField(required=False)
    personalization_score = serializers.FloatField(required=False)


class PreviewThemeSerializer(serializers.ModelSerializer):
    """Serializer for PreviewTheme model."""

    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = PreviewTheme
        fields = [
            'id', 'name', 'description', 'background_color', 'background_image',
            'text_color', 'accent_color', 'layout_type', 'item_spacing',
            'border_radius', 'is_premium', 'sort_order'
        ]

    def get_name(self, obj):
        return obj.name

    def get_description(self, obj):
        return obj.description


class GiftBoxShareSerializer(serializers.ModelSerializer):
    """Serializer for GiftBoxShare model."""

    gift_box_name = serializers.CharField(source='gift_box.name', read_only=True)
    creator_name = serializers.SerializerMethodField()
    share_url = serializers.SerializerMethodField()
    is_accessible = serializers.SerializerMethodField()
    social_urls = serializers.SerializerMethodField()

    class Meta:
        model = GiftBoxShare
        fields = [
            'id', 'share_token', 'share_type', 'title', 'message', 'custom_background',
            'expires_at', 'max_views', 'view_count', 'gift_box_name', 'creator_name',
            'share_url', 'is_accessible', 'social_urls', 'created_at', 'last_viewed_at'
        ]
        read_only_fields = ['share_token', 'view_count', 'created_at', 'last_viewed_at']

    def get_creator_name(self, obj):
        if obj.created_by:
            return obj.created_by.get_full_name() or obj.created_by.email
        return 'Anonymous'

    def get_share_url(self, obj):
        request = self.context.get('request')
        return obj.get_share_url(request)

    def get_is_accessible(self, obj):
        is_accessible, message = obj.is_accessible()
        return {'accessible': is_accessible, 'message': message}

    def get_social_urls(self, obj):
        from ..services.sharing_service import SharingService
        service = SharingService()
        return service.generate_social_share_urls(obj)


class CreateShareSerializer(serializers.Serializer):
    """Serializer for creating gift box shares."""

    SHARE_TYPE_CHOICES = [
        ('public', 'Public'),
        ('private', 'Private'),
        ('password', 'Password Protected'),
    ]

    share_type = serializers.ChoiceField(choices=SHARE_TYPE_CHOICES, default='public')
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    message = serializers.CharField(required=False, allow_blank=True)
    custom_background = serializers.CharField(max_length=50, required=False, allow_blank=True)
    password = serializers.CharField(max_length=128, required=False, allow_blank=True)
    expires_in_days = serializers.IntegerField(min_value=1, max_value=365, required=False)
    max_views = serializers.IntegerField(min_value=1, required=False)

    def validate(self, data):
        if data.get('share_type') == 'password' and not data.get('password'):
            raise serializers.ValidationError("Password is required for password-protected shares")
        return data


class AccessShareSerializer(serializers.Serializer):
    """Serializer for accessing shared gift boxes."""

    password = serializers.CharField(max_length=128, required=False, allow_blank=True)


class ShareEmailSerializer(serializers.Serializer):
    """Serializer for sharing via email."""

    recipient_email = serializers.EmailField()
    sender_name = serializers.CharField(max_length=100, required=False)
    custom_message = serializers.CharField(max_length=500, required=False, allow_blank=True)


class PreviewRequestSerializer(serializers.Serializer):
    """Serializer for preview generation requests."""

    theme_id = serializers.IntegerField(required=False)
    width = serializers.IntegerField(min_value=200, max_value=1200, default=800)
    height = serializers.IntegerField(min_value=200, max_value=1200, default=600)
    format = serializers.ChoiceField(choices=['png', 'jpg'], default='png')


class ShareAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for ShareAnalytics model."""

    class Meta:
        model = ShareAnalytics
        fields = [
            'id', 'event_type', 'platform', 'ip_address', 'country', 'city',
            'referrer_url', 'utm_source', 'utm_medium', 'utm_campaign',
            'created_at'
        ]
