"""
Product models for Kaydence & Kaiser project.
"""

import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    """
    Product categories with hierarchical structure and multilingual support.
    """
    id = models.AutoField(primary_key=True)
    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True, max_length=255)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)

    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_('Parent category')
    )

    # Category specific fields
    age_group = models.CharField(
        _('Age group'),
        max_length=20,
        choices=[
            ('baby', _('Baby (0-3 tuổi)')),
            ('girls', _('Girls (2-10 tuổi)')),
            ('boys', _('Boys (2-10 tuổi)')),
            ('unisex', _('Unisex')),
        ],
        blank=True
    )

    # Display and ordering
    image = models.ImageField(_('Category image'), upload_to='categories/', blank=True, null=True)
    icon = models.CharField(_('Icon class'), max_length=100, blank=True)
    sort_order = models.IntegerField(_('Sort order'), default=0)
    is_active = models.BooleanField(_('Active'), default=True)
    is_featured = models.BooleanField(_('Featured'), default=False)

    # SEO fields
    seo_title_vi = models.CharField(_('SEO Title (Tiếng Việt)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (English)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (Tiếng Việt)'), blank=True)
    seo_description_en = models.TextField(_('SEO Description (English)'), blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        db_table = 'categories'
        ordering = ['sort_order', 'name_vi']

    def __str__(self):
        return self.name_vi

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name_vi)
        super().save(*args, **kwargs)

    @property
    def name(self):
        """Get name based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi

    @property
    def description(self):
        """Get description based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.description_en:
            return self.description_en
        return self.description_vi

    def get_absolute_url(self):
        """Get category URL."""
        return f"/products/category/{self.slug}/"


class Product(models.Model):
    """
    Product model with multilingual support and SEO optimization.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name_vi = models.CharField(_('Tên sản phẩm (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Product Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True, max_length=255)
    sku = models.CharField(_('SKU'), max_length=100, unique=True)

    # Product content
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'))
    description_en = models.TextField(_('Description (English)'), blank=True)
    short_description_vi = models.TextField(_('Mô tả ngắn (Tiếng Việt)'), blank=True)
    short_description_en = models.TextField(_('Short Description (English)'), blank=True)

    # Pricing
    price = models.DecimalField(_('Price'), max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    sale_price = models.DecimalField(_('Sale price'), max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    cost_price = models.DecimalField(_('Cost price'), max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])

    # Categorization
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name=_('Category'))
    age_group = models.CharField(
        _('Age group'),
        max_length=20,
        choices=[
            ('baby', _('Baby (0-3 tuổi)')),
            ('girls', _('Girls (2-10 tuổi)')),
            ('boys', _('Boys (2-10 tuổi)')),
            ('unisex', _('Unisex')),
        ]
    )
    gender = models.CharField(
        _('Gender'),
        max_length=20,
        choices=[
            ('male', _('Male')),
            ('female', _('Female')),
            ('unisex', _('Unisex')),
        ]
    )

    # Product details
    material = models.CharField(_('Material'), max_length=255, blank=True)
    care_instructions = models.TextField(_('Care instructions'), blank=True)
    weight = models.DecimalField(_('Weight (kg)'), max_digits=8, decimal_places=2, null=True, blank=True)
    dimensions = models.JSONField(_('Dimensions'), default=dict, blank=True)

    # Tags and collections
    tags = models.JSONField(_('Tags'), default=list, blank=True)
    collections = models.JSONField(_('Collections'), default=list, blank=True)

    # Status and visibility
    is_active = models.BooleanField(_('Active'), default=True)
    is_featured = models.BooleanField(_('Featured'), default=False)
    is_digital = models.BooleanField(_('Digital product'), default=False)

    # Inventory
    track_inventory = models.BooleanField(_('Track inventory'), default=True)
    stock_quantity = models.IntegerField(_('Stock quantity'), default=0, validators=[MinValueValidator(0)])
    low_stock_threshold = models.IntegerField(_('Low stock threshold'), default=5, validators=[MinValueValidator(0)])

    # Display
    sort_order = models.IntegerField(_('Sort order'), default=0)

    # SEO fields
    seo_title_vi = models.CharField(_('SEO Title (Tiếng Việt)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (English)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (Tiếng Việt)'), blank=True)
    seo_description_en = models.TextField(_('SEO Description (English)'), blank=True)

    # Integration
    kiotviet_id = models.CharField(_('KiotViet ID'), max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        db_table = 'products'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category']),
            models.Index(fields=['sku']),
            models.Index(fields=['age_group']),
            models.Index(fields=['gender']),
            models.Index(fields=['is_active']),
            models.Index(fields=['is_featured']),
            models.Index(fields=['kiotviet_id']),
        ]

    def __str__(self):
        return self.name_vi

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name_vi)
        super().save(*args, **kwargs)

    @property
    def name(self):
        """Get name based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi

    @property
    def description(self):
        """Get description based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.description_en:
            return self.description_en
        return self.description_vi

    @property
    def short_description(self):
        """Get short description based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.short_description_en:
            return self.short_description_en
        return self.short_description_vi

    @property
    def current_price(self):
        """Get current selling price (sale price if available, otherwise regular price)."""
        return self.sale_price if self.sale_price else self.price

    @property
    def is_on_sale(self):
        """Check if product is on sale."""
        return self.sale_price is not None and self.sale_price < self.price

    @property
    def discount_percentage(self):
        """Calculate discount percentage."""
        if self.is_on_sale:
            return round(((self.price - self.sale_price) / self.price) * 100, 2)
        return 0

    @property
    def is_in_stock(self):
        """Check if product is in stock."""
        if not self.track_inventory:
            return True
        return self.stock_quantity > 0

    @property
    def is_low_stock(self):
        """Check if product is low in stock."""
        if not self.track_inventory:
            return False
        return self.stock_quantity <= self.low_stock_threshold

    def get_absolute_url(self):
        """Get product URL."""
        return f"/products/{self.slug}/"


class ProductVariant(models.Model):
    """
    Product variants (size, color, etc.) with individual pricing and inventory.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    name = models.CharField(_('Variant name'), max_length=255)
    sku = models.CharField(_('SKU'), max_length=100, unique=True)

    # Variant attributes
    size = models.CharField(_('Size'), max_length=50, blank=True)
    color = models.CharField(_('Color'), max_length=50, blank=True)
    color_code = models.CharField(_('Color code'), max_length=7, blank=True)  # Hex color
    material = models.CharField(_('Material'), max_length=255, blank=True)

    # Pricing (can override product pricing)
    price = models.DecimalField(_('Price'), max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    sale_price = models.DecimalField(_('Sale price'), max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    cost_price = models.DecimalField(_('Cost price'), max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])

    # Inventory
    stock_quantity = models.IntegerField(_('Stock quantity'), default=0, validators=[MinValueValidator(0)])
    reserved_quantity = models.IntegerField(_('Reserved quantity'), default=0, validators=[MinValueValidator(0)])

    # Physical attributes
    weight = models.DecimalField(_('Weight (kg)'), max_digits=8, decimal_places=2, null=True, blank=True)
    dimensions = models.JSONField(_('Dimensions'), default=dict, blank=True)

    # Status
    is_active = models.BooleanField(_('Active'), default=True)
    sort_order = models.IntegerField(_('Sort order'), default=0)

    # Integration
    kiotviet_id = models.CharField(_('KiotViet ID'), max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product Variant')
        verbose_name_plural = _('Product Variants')
        db_table = 'product_variants'
        ordering = ['sort_order', 'name']
        unique_together = ['product', 'size', 'color']
        indexes = [
            models.Index(fields=['product']),
            models.Index(fields=['sku']),
            models.Index(fields=['size']),
            models.Index(fields=['color']),
            models.Index(fields=['is_active']),
            models.Index(fields=['kiotviet_id']),
        ]

    def __str__(self):
        return f"{self.product.name_vi} - {self.name}"

    @property
    def current_price(self):
        """Get current selling price (variant price or product price)."""
        if self.sale_price:
            return self.sale_price
        elif self.price:
            return self.price
        else:
            return self.product.current_price

    @property
    def is_on_sale(self):
        """Check if variant is on sale."""
        base_price = self.price if self.price else self.product.price
        current_price = self.current_price
        return current_price < base_price

    @property
    def available_quantity(self):
        """Get available quantity (stock - reserved)."""
        return max(0, self.stock_quantity - self.reserved_quantity)

    @property
    def is_in_stock(self):
        """Check if variant is in stock."""
        return self.available_quantity > 0

    def reserve_quantity(self, quantity):
        """Reserve quantity for orders."""
        if self.available_quantity >= quantity:
            self.reserved_quantity += quantity
            self.save(update_fields=['reserved_quantity'])
            return True
        return False

    def release_quantity(self, quantity):
        """Release reserved quantity."""
        self.reserved_quantity = max(0, self.reserved_quantity - quantity)
        self.save(update_fields=['reserved_quantity'])


class ProductImage(models.Model):
    """
    Product images with support for multiple images per product.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE, null=True, blank=True, related_name='images')

    image = models.ImageField(_('Image'), upload_to='products/')
    alt_text = models.CharField(_('Alt text'), max_length=255, blank=True)
    title = models.CharField(_('Title'), max_length=255, blank=True)

    # Image types
    image_type = models.CharField(
        _('Image type'),
        max_length=20,
        choices=[
            ('main', _('Main image')),
            ('gallery', _('Gallery image')),
            ('thumbnail', _('Thumbnail')),
            ('zoom', _('Zoom image')),
        ],
        default='gallery'
    )

    sort_order = models.IntegerField(_('Sort order'), default=0)
    is_active = models.BooleanField(_('Active'), default=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
        db_table = 'product_images'
        ordering = ['sort_order', 'created_at']
        indexes = [
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
            models.Index(fields=['image_type']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"{self.product.name_vi} - {self.get_image_type_display()}"

    def save(self, *args, **kwargs):
        # Auto-generate alt text if not provided
        if not self.alt_text:
            self.alt_text = f"{self.product.name_vi} - {self.get_image_type_display()}"
        super().save(*args, **kwargs)
