"""
Serializers for products API.
"""

from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from django.utils import translation

from products.models import Category, Product, ProductVariant, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category model with multilingual support.
    """
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    seo_title = serializers.SerializerMethodField()
    seo_description = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()
    parent_name = serializers.SerializerMethodField()
    product_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'slug', 'description', 'parent', 'parent_name',
            'image', 'icon', 'sort_order', 'is_active', 'is_featured',
            'age_group', 'seo_title', 'seo_description',
            'children', 'product_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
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
    
    def get_seo_title(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_title_en:
            return obj.seo_title_en
        return obj.seo_title_vi or obj.name
    
    def get_seo_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_description_en:
            return obj.seo_description_en
        return obj.seo_description_vi or obj.description
    
    def get_parent_name(self, obj):
        if obj.parent:
            lang = translation.get_language()
            if lang == 'en' and obj.parent.name_en:
                return obj.parent.name_en
            return obj.parent.name_vi
        return None
    
    def get_children(self, obj):
        if hasattr(obj, 'children'):
            children = obj.children.filter(is_active=True).order_by('sort_order')
            return CategorySerializer(children, many=True, context=self.context).data
        return []
    
    def get_product_count(self, obj):
        return obj.products.filter(is_active=True).count()


class CategoryTreeSerializer(serializers.ModelSerializer):
    """
    Serializer for Category tree structure.
    """
    name = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'image', 'icon', 'children']
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_children(self, obj):
        children = obj.children.filter(is_active=True).order_by('sort_order')
        return CategoryTreeSerializer(children, many=True, context=self.context).data


class ProductImageSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductImage model.
    """
    
    class Meta:
        model = ProductImage
        fields = [
            'id', 'image', 'alt_text', 'title', 'image_type', 'sort_order', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProductVariantSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductVariant model.
    """
    images = ProductImageSerializer(many=True, read_only=True)
    is_in_stock = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductVariant
        fields = [
            'id', 'name', 'sku', 'price', 'sale_price', 'cost_price',
            'stock_quantity', 'low_stock_threshold', 'weight', 'dimensions',
            'color', 'size', 'material', 'is_active', 'is_default',
            'images', 'is_in_stock', 'stock_status', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_is_in_stock(self, obj):
        return obj.stock_quantity > 0
    
    def get_stock_status(self, obj):
        if obj.stock_quantity <= 0:
            return 'out_of_stock'
        elif obj.stock_quantity <= obj.low_stock_threshold:
            return 'low_stock'
        return 'in_stock'


class ProductListSerializer(serializers.ModelSerializer):
    """
    Serializer for Product list view (lightweight).
    """
    name = serializers.SerializerMethodField()
    short_description = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    price_range = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'short_description', 'category',
            'category_name', 'primary_image', 'price', 'sale_price',
            'price_range', 'is_featured', 'is_in_stock', 'created_at'
        ]
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_short_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.short_description_en:
            return obj.short_description_en
        return obj.short_description_vi
    
    def get_category_name(self, obj):
        if obj.category:
            lang = translation.get_language()
            if lang == 'en' and obj.category.name_en:
                return obj.category.name_en
            return obj.category.name_vi
        return None
    
    def get_primary_image(self, obj):
        primary_image = obj.images.filter(image_type='main').first()
        if primary_image:
            return ProductImageSerializer(primary_image, context=self.context).data
        # Fallback to first image
        first_image = obj.images.first()
        if first_image:
            return ProductImageSerializer(first_image, context=self.context).data
        return None
    
    def get_price_range(self, obj):
        variants = obj.variants.filter(is_active=True)
        if not variants.exists():
            return {
                'min_price': obj.price,
                'max_price': obj.price,
                'has_sale': bool(obj.sale_price)
            }
        
        prices = [v.sale_price or v.price for v in variants]
        return {
            'min_price': min(prices),
            'max_price': max(prices),
            'has_sale': any(v.sale_price for v in variants)
        }
    
    def get_is_in_stock(self, obj):
        # Check if product has variants
        if obj.variants.exists():
            return obj.variants.filter(is_active=True, stock_quantity__gt=0).exists()
        return obj.stock_quantity > 0


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for Product detail view (full data).
    """
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    short_description = serializers.SerializerMethodField()
    seo_title = serializers.SerializerMethodField()
    seo_description = serializers.SerializerMethodField()
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    related_products = serializers.SerializerMethodField()
    is_in_stock = serializers.SerializerMethodField()
    stock_status = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'category', 'sku', 'price', 'sale_price', 'cost_price',
            'stock_quantity', 'low_stock_threshold', 'weight', 'dimensions',
            'age_group', 'gender', 'brand', 'material', 'care_instructions',
            'is_active', 'is_featured', 'is_digital', 'requires_shipping',
            'seo_title', 'seo_description', 'images', 'variants',
            'related_products', 'is_in_stock', 'stock_status',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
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
    
    def get_short_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.short_description_en:
            return obj.short_description_en
        return obj.short_description_vi
    
    def get_seo_title(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_title_en:
            return obj.seo_title_en
        return obj.seo_title_vi or obj.name
    
    def get_seo_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_description_en:
            return obj.seo_description_en
        return obj.seo_description_vi or obj.short_description
    
    def get_related_products(self, obj):
        # Get related products from same category
        related = Product.objects.filter(
            category=obj.category,
            is_active=True
        ).exclude(id=obj.id)[:4]
        
        return ProductListSerializer(related, many=True, context=self.context).data
    
    def get_is_in_stock(self, obj):
        if obj.variants.exists():
            return obj.variants.filter(is_active=True, stock_quantity__gt=0).exists()
        return obj.stock_quantity > 0
    
    def get_stock_status(self, obj):
        if obj.variants.exists():
            total_stock = sum(v.stock_quantity for v in obj.variants.filter(is_active=True))
            if total_stock <= 0:
                return 'out_of_stock'
            elif total_stock <= obj.low_stock_threshold:
                return 'low_stock'
            return 'in_stock'
        else:
            if obj.stock_quantity <= 0:
                return 'out_of_stock'
            elif obj.stock_quantity <= obj.low_stock_threshold:
                return 'low_stock'
            return 'in_stock'


class ProductSearchSerializer(serializers.ModelSerializer):
    """
    Serializer for Product search results.
    """
    name = serializers.SerializerMethodField()
    short_description = serializers.SerializerMethodField()
    category_name = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    highlight = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'short_description', 'category_name',
            'primary_image', 'price', 'sale_price', 'is_featured',
            'highlight'
        ]

    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi

    def get_short_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.short_description_en:
            return obj.short_description_en
        return obj.short_description_vi

    def get_category_name(self, obj):
        if obj.category:
            lang = translation.get_language()
            if lang == 'en' and obj.category.name_en:
                return obj.category.name_en
            return obj.category.name_vi
        return None

    def get_primary_image(self, obj):
        primary_image = obj.images.filter(image_type='main').first()
        if primary_image:
            return {
                'id': primary_image.id,
                'image': primary_image.image.url if primary_image.image else None,
                'alt_text': primary_image.alt_text
            }
        return None

    def get_highlight(self, obj):
        # This would be populated by search engine highlighting
        # For now, return empty dict
        return {}


class ProductFilterSerializer(serializers.Serializer):
    """
    Serializer for product filtering parameters.
    """
    category = serializers.IntegerField(required=False)
    min_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    max_price = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    age_group = serializers.ChoiceField(
        choices=[
            ('baby', 'Baby (0-3 tuổi)'),
            ('girls', 'Girls (2-10 tuổi)'),
            ('boys', 'Boys (2-10 tuổi)'),
        ],
        required=False
    )
    gender = serializers.ChoiceField(
        choices=[
            ('unisex', 'Unisex'),
            ('boy', 'Boy'),
            ('girl', 'Girl'),
        ],
        required=False
    )
    brand = serializers.CharField(max_length=100, required=False)
    material = serializers.CharField(max_length=100, required=False)
    is_featured = serializers.BooleanField(required=False)
    in_stock = serializers.BooleanField(required=False)
    search = serializers.CharField(max_length=255, required=False)
    ordering = serializers.ChoiceField(
        choices=[
            'name', '-name', 'price', '-price', 'created_at', '-created_at',
            'featured', 'popularity'
        ],
        required=False,
        default='-created_at'
    )


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating products.
    """

    class Meta:
        model = Product
        fields = [
            'name_vi', 'name_en', 'slug', 'description_vi', 'description_en',
            'short_description_vi', 'short_description_en', 'category',
            'sku', 'price', 'sale_price', 'cost_price', 'stock_quantity',
            'low_stock_threshold', 'weight', 'dimensions', 'age_group',
            'gender', 'brand', 'material', 'care_instructions', 'is_active',
            'is_featured', 'is_digital', 'requires_shipping', 'seo_title_vi',
            'seo_title_en', 'seo_description_vi', 'seo_description_en'
        ]

    def validate_slug(self, value):
        # Check if slug is unique (excluding current instance if updating)
        queryset = Product.objects.filter(slug=value)
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise serializers.ValidationError(_("Product with this slug already exists"))

        return value

    def validate_sku(self, value):
        # Check if SKU is unique (excluding current instance if updating)
        queryset = Product.objects.filter(sku=value)
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise serializers.ValidationError(_("Product with this SKU already exists"))

        return value

    def validate(self, attrs):
        # Validate price relationships
        price = attrs.get('price', self.instance.price if self.instance else None)
        sale_price = attrs.get('sale_price', self.instance.sale_price if self.instance else None)
        cost_price = attrs.get('cost_price', self.instance.cost_price if self.instance else None)

        if sale_price and price and sale_price >= price:
            raise serializers.ValidationError({
                'sale_price': _("Sale price must be less than regular price")
            })

        if cost_price and price and cost_price >= price:
            raise serializers.ValidationError({
                'cost_price': _("Cost price should be less than regular price")
            })

        return attrs


class CategoryCreateUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating/updating categories.
    """

    class Meta:
        model = Category
        fields = [
            'name_vi', 'name_en', 'slug', 'description_vi', 'description_en',
            'parent', 'image', 'icon', 'sort_order', 'is_active', 'is_featured',
            'age_group', 'seo_title_vi', 'seo_title_en',
            'seo_description_vi', 'seo_description_en'
        ]

    def validate_slug(self, value):
        # Check if slug is unique (excluding current instance if updating)
        queryset = Category.objects.filter(slug=value)
        if self.instance:
            queryset = queryset.exclude(id=self.instance.id)

        if queryset.exists():
            raise serializers.ValidationError(_("Category with this slug already exists"))

        return value

    def validate_parent(self, value):
        # Prevent circular references
        if self.instance and value:
            if value == self.instance:
                raise serializers.ValidationError(_("Category cannot be its own parent"))

            # Check if the parent is a descendant of this category
            current = value
            while current.parent:
                if current.parent == self.instance:
                    raise serializers.ValidationError(_("Cannot create circular reference"))
                current = current.parent

        return value
