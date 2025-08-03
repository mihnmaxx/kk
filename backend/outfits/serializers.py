"""
Serializers for outfit app.
"""

from rest_framework import serializers
from django.utils import translation
from django.contrib.auth import get_user_model

from .models import Outfit, OutfitSlot, OutfitLike, OutfitView
from products.models import Product, ProductVariant, Category

User = get_user_model()


class OutfitProductSerializer(serializers.ModelSerializer):
    """
    Simplified product serializer for outfit display
    """
    name = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    current_price = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku', 'image_url', 
            'current_price', 'age_group', 'gender'
        ]
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_image_url(self, obj):
        # Get first product image
        first_image = obj.images.first()
        if first_image and first_image.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(first_image.image.url)
            return first_image.image.url
        return None
    
    def get_current_price(self, obj):
        return float(obj.current_price)


class OutfitVariantSerializer(serializers.ModelSerializer):
    """
    Simplified variant serializer for outfit display
    """
    name = serializers.CharField()
    current_price = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductVariant
        fields = ['id', 'name', 'sku', 'current_price']
    
    def get_current_price(self, obj):
        return float(obj.current_price)


class OutfitSlotSerializer(serializers.ModelSerializer):
    """
    Serializer for outfit slots
    """
    product = OutfitProductSerializer(read_only=True)
    variant = OutfitVariantSerializer(read_only=True)
    display_name = serializers.ReadOnlyField()
    price = serializers.ReadOnlyField()
    is_filled = serializers.ReadOnlyField()
    
    # Write fields for updating slots
    product_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    variant_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    
    class Meta:
        model = OutfitSlot
        fields = [
            'id', 'slot_number', 'slot_type', 'product', 'variant',
            'position_x', 'position_y', 'scale', 'rotation', 'notes',
            'display_name', 'price', 'is_filled',
            'product_id', 'variant_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """
        Validate slot data
        """
        product_id = data.get('product_id')
        variant_id = data.get('variant_id')
        
        # If variant is provided, product must also be provided
        if variant_id and not product_id:
            raise serializers.ValidationError("Product ID is required when variant ID is provided")
        
        # Validate that variant belongs to product
        if product_id and variant_id:
            try:
                product = Product.objects.get(id=product_id)
                variant = ProductVariant.objects.get(id=variant_id)
                if variant.product != product:
                    raise serializers.ValidationError("Variant does not belong to the specified product")
            except (Product.DoesNotExist, ProductVariant.DoesNotExist):
                raise serializers.ValidationError("Invalid product or variant ID")
        
        return data


class OutfitSerializer(serializers.ModelSerializer):
    """
    Serializer for outfits
    """
    slots = OutfitSlotSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    is_complete = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()
    slot_count = serializers.ReadOnlyField()
    share_url = serializers.SerializerMethodField()
    absolute_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Outfit
        fields = [
            'id', 'name', 'description', 'category', 'occasion', 'season',
            'share_token', 'is_public', 'is_featured', 'generated_image',
            'view_count', 'like_count', 'slots', 'user_email',
            'is_complete', 'total_price', 'slot_count', 'share_url', 'absolute_url',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'share_token', 'view_count', 'like_count', 
            'created_at', 'updated_at'
        ]
    
    def get_share_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.get_share_url())
        return obj.get_share_url()
    
    def get_absolute_url(self, obj):
        request = self.context.get('request')
        if request:
            return request.build_absolute_uri(obj.get_absolute_url())
        return obj.get_absolute_url()


class CreateOutfitSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new outfits
    """
    class Meta:
        model = Outfit
        fields = ['name', 'description', 'category', 'occasion', 'season']
    
    def create(self, validated_data):
        """
        Create outfit with user from request context
        """
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        else:
            # For guest users, ensure session exists and store session key
            if request:
                if not request.session.session_key:
                    request.session.create()
                validated_data['session_key'] = request.session.session_key
        
        outfit = Outfit.objects.create(**validated_data)
        
        # Create 3 empty slots
        slot_types = [
            (1, 'head'),
            (2, 'main'), 
            (3, 'accessories')
        ]
        
        for slot_number, slot_type in slot_types:
            OutfitSlot.objects.create(
                outfit=outfit,
                slot_number=slot_number,
                slot_type=slot_type
            )
        
        return outfit


class OutfitCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for categories used in outfit builder
    """
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'age_group', 
            'image', 'icon', 'product_count'
        ]
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.description_en:
            return obj.description_en
        return obj.description_vi
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class SharedOutfitSerializer(serializers.ModelSerializer):
    """
    Serializer for shared outfits (public view)
    """
    slots = OutfitSlotSerializer(many=True, read_only=True)
    is_complete = serializers.ReadOnlyField()
    total_price = serializers.ReadOnlyField()
    slot_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Outfit
        fields = [
            'id', 'name', 'description', 'category', 'occasion', 'season',
            'generated_image', 'view_count', 'like_count', 'slots',
            'is_complete', 'total_price', 'slot_count', 'created_at'
        ]


class OutfitLikeSerializer(serializers.ModelSerializer):
    """
    Serializer for outfit likes
    """
    class Meta:
        model = OutfitLike
        fields = ['id', 'outfit', 'created_at']
        read_only_fields = ['id', 'created_at']
