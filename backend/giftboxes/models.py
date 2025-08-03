"""
Gift Box models for Kaydence & Kaiser project.
"""

import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class GiftBoxTemplate(models.Model):
    """
    Predefined gift box templates (Birthday, Newborn, Seasonal, etc.)
    """
    id = models.AutoField(primary_key=True)
    name_vi = models.CharField(_('Tên template (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Template Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True, max_length=255)

    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'))
    description_en = models.TextField(_('Description (English)'), blank=True)

    # Template categorization
    template_type = models.CharField(
        _('Template type'),
        max_length=20,
        choices=[
            ('birthday', _('Birthday')),
            ('newborn', _('Newborn')),
            ('seasonal', _('Seasonal')),
            ('holiday', _('Holiday')),
            ('custom', _('Custom')),
        ]
    )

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

    # Pricing
    base_price = models.DecimalField(
        _('Base price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Base price for empty gift box')
    )

    # Template settings
    min_items = models.IntegerField(_('Minimum items'), default=1, validators=[MinValueValidator(1)])
    max_items = models.IntegerField(_('Maximum items'), default=10, validators=[MinValueValidator(1)])
    suggested_items = models.JSONField(_('Suggested product IDs'), default=list, blank=True)

    # Display
    image = models.ImageField(_('Template image'), upload_to='giftbox_templates/', blank=True, null=True)
    sort_order = models.IntegerField(_('Sort order'), default=0)
    is_active = models.BooleanField(_('Active'), default=True)
    is_featured = models.BooleanField(_('Featured'), default=False)

    # SEO
    seo_title_vi = models.CharField(_('SEO Title (Tiếng Việt)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (English)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (Tiếng Việt)'), blank=True)
    seo_description_en = models.TextField(_('SEO Description (English)'), blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Gift Box Template')
        verbose_name_plural = _('Gift Box Templates')
        db_table = 'gift_box_templates'
        ordering = ['sort_order', 'name_vi']

    def __str__(self):
        return self.name_vi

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
        """Get template URL."""
        return f"/gift-boxes/templates/{self.slug}/"


class GiftBoxVariant(models.Model):
    """
    Gift box variants (Seal, Box type, Card, etc.) with additional pricing
    """
    id = models.AutoField(primary_key=True)
    template = models.ForeignKey(GiftBoxTemplate, on_delete=models.CASCADE, related_name='variants')

    name_vi = models.CharField(_('Tên variant (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Variant Name (English)'), max_length=255, blank=True)

    # Variant type and details
    variant_type = models.CharField(
        _('Variant type'),
        max_length=20,
        choices=[
            ('seal', _('Seal/Sticker')),
            ('box', _('Box Type')),
            ('card', _('Greeting Card')),
            ('ribbon', _('Ribbon')),
            ('wrapping', _('Wrapping Paper')),
            ('accessory', _('Accessory')),
        ]
    )

    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)

    # Pricing
    price = models.DecimalField(
        _('Additional price'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Additional cost for this variant')
    )

    # Variant attributes
    color = models.CharField(_('Color'), max_length=50, blank=True)
    material = models.CharField(_('Material'), max_length=100, blank=True)
    size = models.CharField(_('Size'), max_length=50, blank=True)

    # Display
    image = models.ImageField(_('Variant image'), upload_to='giftbox_variants/', blank=True, null=True)
    sort_order = models.IntegerField(_('Sort order'), default=0)
    is_active = models.BooleanField(_('Active'), default=True)
    is_default = models.BooleanField(_('Default selection'), default=False)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Gift Box Variant')
        verbose_name_plural = _('Gift Box Variants')
        db_table = 'gift_box_variants'
        ordering = ['template', 'variant_type', 'sort_order']
        constraints = [
            models.UniqueConstraint(
                fields=['template', 'variant_type'],
                condition=models.Q(is_default=True),
                name='unique_default_variant_per_type'
            )
        ]

    def __str__(self):
        return f"{self.template.name_vi} - {self.name_vi}"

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

    def save(self, *args, **kwargs):
        # Ensure only one default variant per type per template
        if self.is_default:
            GiftBoxVariant.objects.filter(
                template=self.template,
                variant_type=self.variant_type,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class GiftBox(models.Model):
    """
    Customer's gift box with selected template, variants, and products
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='gift_boxes')
    template = models.ForeignKey(GiftBoxTemplate, on_delete=models.CASCADE, related_name='gift_boxes')

    # Gift box details
    name = models.CharField(_('Gift box name'), max_length=255, blank=True)
    custom_message = models.TextField(_('Custom message'), blank=True)
    recipient_name = models.CharField(_('Recipient name'), max_length=255, blank=True)
    recipient_age = models.IntegerField(_('Recipient age'), null=True, blank=True, validators=[MinValueValidator(0)])

    # Pricing calculation
    base_price = models.DecimalField(_('Base price'), max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    variant_price = models.DecimalField(_('Variant price'), max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    items_price = models.DecimalField(_('Items price'), max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    discount_amount = models.DecimalField(_('Discount amount'), max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    total_price = models.DecimalField(_('Total price'), max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    # Status
    status = models.CharField(
        _('Status'),
        max_length=20,
        choices=[
            ('draft', _('Draft')),
            ('completed', _('Completed')),
            ('ordered', _('Ordered')),
            ('cancelled', _('Cancelled')),
        ],
        default='draft'
    )

    # Sharing
    share_token = models.CharField(_('Share token'), max_length=100, unique=True, blank=True)
    is_public = models.BooleanField(_('Public sharing'), default=False)

    # Session for guest users
    session_key = models.CharField(_('Session key'), max_length=40, blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Gift Box')
        verbose_name_plural = _('Gift Boxes')
        db_table = 'gift_boxes'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['template']),
            models.Index(fields=['status']),
            models.Index(fields=['share_token']),
            models.Index(fields=['session_key']),
        ]

    def __str__(self):
        if self.name:
            return self.name
        return f"{self.template.name_vi} - {self.created_at.strftime('%Y-%m-%d')}"

    def save(self, *args, **kwargs):
        # Generate share token if not exists
        if not self.share_token:
            import secrets
            self.share_token = secrets.token_urlsafe(16)

        # Auto-generate name if not provided
        if not self.name:
            if self.recipient_name:
                self.name = f"Gift box for {self.recipient_name}"
            else:
                self.name = f"{self.template.name_vi} Gift Box"

        # Calculate pricing before saving
        if self.template_id:
            self.calculate_total_price(save=False)

        super().save(*args, **kwargs)

    def calculate_total_price(self, save=True):
        """Calculate and update total price"""
        # Base price from template
        if self.template:
            self.base_price = self.template.base_price
        else:
            self.base_price = 0

        # Variant prices
        variant_total = sum(
            variant.variant.price for variant in self.selected_variants.all()
        )
        self.variant_price = variant_total

        # Items prices
        items_total = sum(
            item.price * item.quantity for item in self.items.all()
        )
        self.items_price = items_total

        # Calculate total
        self.total_price = self.base_price + self.variant_price + self.items_price - self.discount_amount

        # Only save if requested and object exists in DB
        if save and self.pk:
            self.save(update_fields=['base_price', 'variant_price', 'items_price', 'total_price'])

        return self.total_price

    @property
    def item_count(self):
        """Get total number of items in gift box"""
        return sum(item.quantity for item in self.items.all())

    @property
    def is_complete(self):
        """Check if gift box meets minimum requirements"""
        return (
            self.item_count >= self.template.min_items and
            self.item_count <= self.template.max_items
        )

    def get_share_url(self):
        """Get public sharing URL"""
        return f"/gift-boxes/shared/{self.share_token}/"

    def get_absolute_url(self):
        """Get gift box URL"""
        return f"/gift-boxes/{self.id}/"


class GiftBoxSelectedVariant(models.Model):
    """
    Selected variants for a specific gift box
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gift_box = models.ForeignKey(GiftBox, on_delete=models.CASCADE, related_name='selected_variants')
    variant = models.ForeignKey(GiftBoxVariant, on_delete=models.CASCADE)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Gift Box Selected Variant')
        verbose_name_plural = _('Gift Box Selected Variants')
        db_table = 'gift_box_selected_variants'
        unique_together = ['gift_box', 'variant']
        indexes = [
            models.Index(fields=['gift_box']),
            models.Index(fields=['variant']),
        ]

    def __str__(self):
        return f"{self.gift_box} - {self.variant.name_vi}"


class GiftBoxItem(models.Model):
    """
    Products included in a gift box
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gift_box = models.ForeignKey(GiftBox, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.CASCADE, null=True, blank=True)

    quantity = models.IntegerField(_('Quantity'), default=1, validators=[MinValueValidator(1)])
    price = models.DecimalField(
        _('Price per item'),
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Price at the time of adding to gift box')
    )

    # Special pricing for gift box (usually 0 for gift items)
    gift_box_price = models.DecimalField(
        _('Gift box price'),
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Special price when included in gift box (0 for free gifts)')
    )

    # Item customization
    custom_message = models.TextField(_('Custom message for item'), blank=True)
    gift_wrap = models.BooleanField(_('Individual gift wrap'), default=False)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Gift Box Item')
        verbose_name_plural = _('Gift Box Items')
        db_table = 'gift_box_items'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['gift_box']),
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
        ]

    def __str__(self):
        product_name = self.variant.name if self.variant else self.product.name_vi
        return f"{self.gift_box} - {product_name} x{self.quantity}"

    def save(self, *args, **kwargs):
        # Set price from product/variant if not provided
        if not self.price:
            if self.variant:
                self.price = self.variant.current_price
            else:
                self.price = self.product.current_price
        super().save(*args, **kwargs)

    @property
    def total_price(self):
        """Calculate total price for this item"""
        effective_price = self.gift_box_price if self.gift_box_price > 0 else self.price
        return effective_price * self.quantity

    @property
    def savings(self):
        """Calculate savings when included in gift box"""
        if self.gift_box_price < self.price:
            return (self.price - self.gift_box_price) * self.quantity
        return 0

    @property
    def is_free_gift(self):
        """Check if this is a free gift in the box"""
        return self.gift_box_price == 0


class DiscountCode(models.Model):
    """Discount code model for gift boxes."""

    DISCOUNT_TYPES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
        ('free_shipping', 'Free Shipping'),
    ]

    code = models.CharField(_('Mã giảm giá'), max_length=50, unique=True)
    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)

    discount_type = models.CharField(_('Loại giảm giá'), max_length=20, choices=DISCOUNT_TYPES)
    discount_value = models.DecimalField(_('Giá trị giảm'), max_digits=10, decimal_places=2)

    # Conditions
    min_order_amount = models.DecimalField(_('Giá trị đơn hàng tối thiểu'), max_digits=10, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(_('Giảm tối đa'), max_digits=10, decimal_places=2, null=True, blank=True)

    # Usage limits
    usage_limit = models.PositiveIntegerField(_('Giới hạn sử dụng'), null=True, blank=True)
    usage_count = models.PositiveIntegerField(_('Số lần đã sử dụng'), default=0)
    usage_limit_per_user = models.PositiveIntegerField(_('Giới hạn mỗi người'), null=True, blank=True)

    # Validity
    valid_from = models.DateTimeField(_('Có hiệu lực từ'))
    valid_until = models.DateTimeField(_('Có hiệu lực đến'))

    # Applicable to
    applicable_templates = models.ManyToManyField(
        GiftBoxTemplate,
        blank=True,
        verbose_name=_('Áp dụng cho templates')
    )

    is_active = models.BooleanField(_('Kích hoạt'), default=True)
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Mã giảm giá')
        verbose_name_plural = _('Mã giảm giá')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.code} - {self.name_vi}"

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

    def is_valid(self):
        """Check if discount code is valid."""
        from django.utils import timezone
        now = timezone.now()

        if not self.is_active:
            return False, "Mã giảm giá không còn hiệu lực"

        if now < self.valid_from:
            return False, "Mã giảm giá chưa có hiệu lực"

        if now > self.valid_until:
            return False, "Mã giảm giá đã hết hạn"

        if self.usage_limit and self.usage_count >= self.usage_limit:
            return False, "Mã giảm giá đã hết lượt sử dụng"

        return True, "Mã giảm giá hợp lệ"

    def can_apply_to_template(self, template):
        """Check if discount can be applied to template."""
        if not self.applicable_templates.exists():
            return True  # Apply to all templates if none specified
        return self.applicable_templates.filter(id=template.id).exists()

    def calculate_discount(self, order_amount):
        """Calculate discount amount."""
        if order_amount < self.min_order_amount:
            return 0

        if self.discount_type == 'percentage':
            discount = order_amount * (self.discount_value / 100)
            if self.max_discount_amount:
                discount = min(discount, self.max_discount_amount)
            return discount
        elif self.discount_type == 'fixed':
            return min(self.discount_value, order_amount)
        elif self.discount_type == 'free_shipping':
            return 0  # Shipping discount handled separately

        return 0


class PricingRule(models.Model):
    """Dynamic pricing rules for gift boxes."""

    RULE_TYPES = [
        ('bulk_discount', 'Bulk Discount'),
        ('combo_discount', 'Combo Discount'),
        ('seasonal_discount', 'Seasonal Discount'),
        ('loyalty_discount', 'Loyalty Discount'),
    ]

    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    rule_type = models.CharField(_('Loại quy tắc'), max_length=20, choices=RULE_TYPES)

    # Conditions (JSON field for flexibility)
    conditions = models.JSONField(_('Điều kiện'), default=dict, help_text=_('JSON conditions for rule application'))

    # Discount settings
    discount_type = models.CharField(_('Loại giảm giá'), max_length=20, choices=DiscountCode.DISCOUNT_TYPES)
    discount_value = models.DecimalField(_('Giá trị giảm'), max_digits=10, decimal_places=2)
    max_discount_amount = models.DecimalField(_('Giảm tối đa'), max_digits=10, decimal_places=2, null=True, blank=True)

    # Priority and validity
    priority = models.PositiveIntegerField(_('Độ ưu tiên'), default=0, help_text=_('Higher number = higher priority'))
    is_active = models.BooleanField(_('Kích hoạt'), default=True)
    valid_from = models.DateTimeField(_('Có hiệu lực từ'))
    valid_until = models.DateTimeField(_('Có hiệu lực đến'))

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Quy tắc giá')
        verbose_name_plural = _('Quy tắc giá')
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"{self.name_vi} ({self.rule_type})"

    @property
    def name(self):
        """Get name based on current language."""
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi

    def is_valid(self):
        """Check if pricing rule is valid."""
        from django.utils import timezone
        now = timezone.now()

        if not self.is_active:
            return False

        if now < self.valid_from or now > self.valid_until:
            return False

        return True

    def applies_to(self, context):
        """Check if rule applies to given context."""
        if not self.is_valid():
            return False

        # Check conditions based on rule type
        if self.rule_type == 'bulk_discount':
            min_quantity = self.conditions.get('min_quantity', 1)
            total_quantity = context.get('total_quantity', 0)
            return total_quantity >= min_quantity

        elif self.rule_type == 'combo_discount':
            required_categories = self.conditions.get('required_categories', [])
            item_categories = context.get('item_categories', [])
            return all(cat in item_categories for cat in required_categories)

        elif self.rule_type == 'seasonal_discount':
            # Check if current date is in season
            import datetime
            now = datetime.datetime.now()
            season_start = self.conditions.get('season_start')
            season_end = self.conditions.get('season_end')
            if season_start and season_end:
                start_date = datetime.datetime.strptime(season_start, '%m-%d').replace(year=now.year)
                end_date = datetime.datetime.strptime(season_end, '%m-%d').replace(year=now.year)
                return start_date <= now <= end_date

        elif self.rule_type == 'loyalty_discount':
            user_tier = context.get('user_tier', 'bronze')
            required_tier = self.conditions.get('required_tier', 'bronze')
            tier_levels = {'bronze': 1, 'silver': 2, 'gold': 3, 'platinum': 4}
            return tier_levels.get(user_tier, 1) >= tier_levels.get(required_tier, 1)

        return False

    def calculate_discount(self, order_amount):
        """Calculate discount amount."""
        if self.discount_type == 'percentage':
            discount = order_amount * (self.discount_value / 100)
            if self.max_discount_amount:
                discount = min(discount, self.max_discount_amount)
            return discount
        elif self.discount_type == 'fixed':
            return min(self.discount_value, order_amount)

        return 0


class UserPreference(models.Model):
    """User preferences for personalized recommendations."""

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

    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='gift_preferences'
    )

    # Preferred demographics
    preferred_age_groups = models.JSONField(_('Nhóm tuổi ưa thích'), default=list)
    preferred_occasions = models.JSONField(_('Dịp ưa thích'), default=list)

    # Budget preferences
    min_budget = models.DecimalField(_('Ngân sách tối thiểu'), max_digits=10, decimal_places=2, null=True, blank=True)
    max_budget = models.DecimalField(_('Ngân sách tối đa'), max_digits=10, decimal_places=2, null=True, blank=True)

    # Style preferences
    preferred_colors = models.JSONField(_('Màu sắc ưa thích'), default=list)
    preferred_materials = models.JSONField(_('Chất liệu ưa thích'), default=list)

    # Behavioral data
    total_orders = models.PositiveIntegerField(_('Tổng số đơn hàng'), default=0)
    total_spent = models.DecimalField(_('Tổng chi tiêu'), max_digits=12, decimal_places=2, default=0)
    last_purchase_date = models.DateTimeField(_('Lần mua cuối'), null=True, blank=True)

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Sở thích người dùng')
        verbose_name_plural = _('Sở thích người dùng')

    def __str__(self):
        return f"Preferences for {self.user.email}"

    def update_from_order(self, order):
        """Update preferences based on order data."""
        self.total_orders += 1
        self.total_spent += order.total_amount
        self.last_purchase_date = order.created_at
        self.save()


class ProductView(models.Model):
    """Track product/template views for recommendations."""

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='product_views'
    )
    session_key = models.CharField(_('Session Key'), max_length=40, null=True, blank=True)

    # What was viewed
    template = models.ForeignKey(
        GiftBoxTemplate,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='views'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='gift_box_views'
    )

    # View metadata
    view_duration = models.PositiveIntegerField(_('Thời gian xem (giây)'), default=0)
    viewed_at = models.DateTimeField(_('Thời gian xem'), auto_now_add=True)
    ip_address = models.GenericIPAddressField(_('Địa chỉ IP'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)

    class Meta:
        verbose_name = _('Lượt xem sản phẩm')
        verbose_name_plural = _('Lượt xem sản phẩm')
        indexes = [
            models.Index(fields=['user', 'viewed_at']),
            models.Index(fields=['session_key', 'viewed_at']),
            models.Index(fields=['template', 'viewed_at']),
        ]

    def __str__(self):
        if self.template:
            return f"View: {self.template.name_vi}"
        elif self.product:
            return f"View: {self.product.name_vi}"
        return f"View at {self.viewed_at}"


class RecommendationLog(models.Model):
    """Log recommendations shown to users for analysis."""

    RECOMMENDATION_TYPES = [
        ('popular', 'Popular'),
        ('similar', 'Similar'),
        ('personalized', 'Personalized'),
        ('collaborative', 'Collaborative'),
        ('content_based', 'Content Based'),
        ('hybrid', 'Hybrid'),
        ('bundle', 'Bundle'),
    ]

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='recommendation_logs'
    )
    session_key = models.CharField(_('Session Key'), max_length=40, null=True, blank=True)

    recommendation_type = models.CharField(_('Loại gợi ý'), max_length=20, choices=RECOMMENDATION_TYPES)
    algorithm_version = models.CharField(_('Phiên bản thuật toán'), max_length=10, default='1.0')

    # Context
    context_data = models.JSONField(_('Dữ liệu ngữ cảnh'), default=dict)

    # Recommendations shown
    recommended_templates = models.JSONField(_('Templates được gợi ý'), default=list)
    recommended_products = models.JSONField(_('Sản phẩm được gợi ý'), default=list)

    # User interaction
    clicked_items = models.JSONField(_('Items được click'), default=list)
    conversion_achieved = models.BooleanField(_('Có chuyển đổi'), default=False)

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)

    class Meta:
        verbose_name = _('Log gợi ý')
        verbose_name_plural = _('Log gợi ý')
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['recommendation_type', 'created_at']),
        ]

    def __str__(self):
        return f"{self.recommendation_type} recommendation at {self.created_at}"


class TemplateSimilarity(models.Model):
    """Pre-computed similarity scores between templates."""

    template_a = models.ForeignKey(
        GiftBoxTemplate,
        on_delete=models.CASCADE,
        related_name='similarity_as_a'
    )
    template_b = models.ForeignKey(
        GiftBoxTemplate,
        on_delete=models.CASCADE,
        related_name='similarity_as_b'
    )

    similarity_score = models.FloatField(_('Điểm tương đồng'), help_text=_('0.0 to 1.0'))

    # Similarity factors
    age_group_match = models.BooleanField(_('Cùng nhóm tuổi'), default=False)
    occasion_match = models.BooleanField(_('Cùng dịp'), default=False)
    price_similarity = models.FloatField(_('Tương đồng giá'), default=0.0)

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Độ tương đồng template')
        verbose_name_plural = _('Độ tương đồng template')
        unique_together = ['template_a', 'template_b']
        indexes = [
            models.Index(fields=['template_a', 'similarity_score']),
            models.Index(fields=['similarity_score']),
        ]

    def __str__(self):
        return f"{self.template_a.name_vi} ~ {self.template_b.name_vi} ({self.similarity_score:.2f})"


class ProductBundle(models.Model):
    """Predefined product bundles for recommendations."""

    BUNDLE_TYPES = [
        ('outfit', 'Complete Outfit'),
        ('accessories', 'Accessories Set'),
        ('seasonal', 'Seasonal Bundle'),
        ('age_specific', 'Age Specific'),
        ('occasion', 'Occasion Bundle'),
    ]

    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)

    bundle_type = models.CharField(_('Loại bundle'), max_length=20, choices=BUNDLE_TYPES)

    # Bundle metadata
    age_group = models.CharField(_('Nhóm tuổi'), max_length=20, choices=UserPreference.AGE_GROUP_CHOICES)
    occasion = models.CharField(_('Dịp'), max_length=20, choices=UserPreference.OCCASION_CHOICES, blank=True)

    # Pricing
    original_price = models.DecimalField(_('Giá gốc'), max_digits=10, decimal_places=2)
    bundle_price = models.DecimalField(_('Giá bundle'), max_digits=10, decimal_places=2)
    discount_percentage = models.FloatField(_('Phần trăm giảm giá'), default=0.0)

    # Products in bundle
    products = models.ManyToManyField(
        'products.Product',
        through='BundleProduct',
        related_name='bundles'
    )

    # Popularity metrics
    view_count = models.PositiveIntegerField(_('Lượt xem'), default=0)
    purchase_count = models.PositiveIntegerField(_('Lượt mua'), default=0)

    is_active = models.BooleanField(_('Kích hoạt'), default=True)
    is_featured = models.BooleanField(_('Nổi bật'), default=False)

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Bundle sản phẩm')
        verbose_name_plural = _('Bundle sản phẩm')
        ordering = ['-is_featured', '-purchase_count', '-view_count']

    def __str__(self):
        return self.name_vi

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
    def savings_amount(self):
        """Calculate savings amount."""
        return self.original_price - self.bundle_price

    def calculate_prices(self):
        """Calculate original and bundle prices."""
        bundle_products = self.bundle_products.all()
        self.original_price = sum(bp.product.price * bp.quantity for bp in bundle_products)

        if self.discount_percentage > 0:
            self.bundle_price = self.original_price * (1 - self.discount_percentage / 100)

        self.save(update_fields=['original_price', 'bundle_price'])


class BundleProduct(models.Model):
    """Through model for ProductBundle and Product relationship."""

    bundle = models.ForeignKey(ProductBundle, on_delete=models.CASCADE, related_name='bundle_products')
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(_('Số lượng'), default=1)
    is_primary = models.BooleanField(_('Sản phẩm chính'), default=False)

    class Meta:
        verbose_name = _('Sản phẩm trong bundle')
        verbose_name_plural = _('Sản phẩm trong bundle')
        unique_together = ['bundle', 'product']

    def __str__(self):
        return f"{self.bundle.name_vi} - {self.product.name_vi} (x{self.quantity})"


class GiftBoxShare(models.Model):
    """Sharing model for gift boxes."""

    SHARE_TYPES = [
        ('public', 'Public'),
        ('private', 'Private'),
        ('password', 'Password Protected'),
    ]

    gift_box = models.ForeignKey(
        GiftBox,
        on_delete=models.CASCADE,
        related_name='shares'
    )

    # Share settings
    share_token = models.CharField(_('Share Token'), max_length=64, unique=True, db_index=True)
    share_type = models.CharField(_('Loại chia sẻ'), max_length=20, choices=SHARE_TYPES, default='public')
    password = models.CharField(_('Mật khẩu'), max_length=128, blank=True)

    # Metadata
    title = models.CharField(_('Tiêu đề'), max_length=255, blank=True)
    message = models.TextField(_('Tin nhắn'), blank=True)
    custom_background = models.CharField(_('Background tùy chỉnh'), max_length=50, blank=True)

    # Access control
    expires_at = models.DateTimeField(_('Hết hạn'), null=True, blank=True)
    max_views = models.PositiveIntegerField(_('Số lượt xem tối đa'), null=True, blank=True)
    view_count = models.PositiveIntegerField(_('Số lượt xem'), default=0)

    # Creator info
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='gift_box_shares'
    )
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    # Analytics
    last_viewed_at = models.DateTimeField(_('Xem lần cuối'), null=True, blank=True)
    is_active = models.BooleanField(_('Kích hoạt'), default=True)

    class Meta:
        verbose_name = _('Chia sẻ hộp quà')
        verbose_name_plural = _('Chia sẻ hộp quà')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['share_token']),
            models.Index(fields=['created_at']),
            models.Index(fields=['expires_at']),
        ]

    def __str__(self):
        return f"Share: {self.gift_box.name} ({self.share_token[:8]}...)"

    def save(self, *args, **kwargs):
        if not self.share_token:
            import uuid
            self.share_token = uuid.uuid4().hex

        if not self.title:
            self.title = f"Check out my {self.gift_box.name}!"

        super().save(*args, **kwargs)

    def is_accessible(self):
        """Check if share is accessible."""
        if not self.is_active:
            return False, "Share is not active"

        if self.expires_at:
            from django.utils import timezone
            if timezone.now() > self.expires_at:
                return False, "Share has expired"

        if self.max_views and self.view_count >= self.max_views:
            return False, "Maximum views reached"

        return True, "Share is accessible"

    def increment_view_count(self):
        """Increment view count and update last viewed."""
        from django.utils import timezone
        self.view_count += 1
        self.last_viewed_at = timezone.now()
        self.save(update_fields=['view_count', 'last_viewed_at'])

    def get_share_url(self, request=None):
        """Get full share URL."""
        if request:
            base_url = request.build_absolute_uri('/')[:-1]
        else:
            base_url = 'https://kaydencekaiser.com'  # Default domain

        return f"{base_url}/shared/{self.share_token}"

    def get_social_meta(self):
        """Get social media meta tags."""
        return {
            'title': self.title,
            'description': self.message or f"Beautiful gift box created with love",
            'image': f"/api/v1/giftboxes/{self.gift_box.id}/preview-image/",
            'url': f"/shared/{self.share_token}"
        }


class PreviewTheme(models.Model):
    """Preview themes for gift box visualization."""

    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)

    # Theme settings
    background_color = models.CharField(_('Màu nền'), max_length=7, default='#FFFFFF')
    background_image = models.URLField(_('Ảnh nền'), blank=True)
    text_color = models.CharField(_('Màu chữ'), max_length=7, default='#000000')
    accent_color = models.CharField(_('Màu nhấn'), max_length=7, default='#CCA590')

    # Layout settings
    layout_type = models.CharField(_('Kiểu layout'), max_length=20, default='grid')
    item_spacing = models.PositiveIntegerField(_('Khoảng cách items'), default=10)
    border_radius = models.PositiveIntegerField(_('Bo góc'), default=8)

    # Theme metadata
    is_premium = models.BooleanField(_('Theme cao cấp'), default=False)
    is_active = models.BooleanField(_('Kích hoạt'), default=True)
    sort_order = models.PositiveIntegerField(_('Thứ tự'), default=0)

    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)

    class Meta:
        verbose_name = _('Theme preview')
        verbose_name_plural = _('Theme preview')
        ordering = ['sort_order', 'name_vi']

    def __str__(self):
        return self.name_vi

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


class ShareAnalytics(models.Model):
    """Analytics for gift box shares."""

    EVENT_TYPES = [
        ('view', 'View'),
        ('click', 'Click'),
        ('share', 'Share'),
        ('download', 'Download'),
        ('purchase', 'Purchase'),
    ]

    PLATFORMS = [
        ('web', 'Web'),
        ('mobile', 'Mobile'),
        ('facebook', 'Facebook'),
        ('instagram', 'Instagram'),
        ('whatsapp', 'WhatsApp'),
        ('email', 'Email'),
        ('qr_code', 'QR Code'),
    ]

    share = models.ForeignKey(
        GiftBoxShare,
        on_delete=models.CASCADE,
        related_name='analytics'
    )

    # Event data
    event_type = models.CharField(_('Loại sự kiện'), max_length=20, choices=EVENT_TYPES)
    platform = models.CharField(_('Nền tảng'), max_length=20, choices=PLATFORMS, default='web')

    # User data
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='share_analytics'
    )
    session_key = models.CharField(_('Session Key'), max_length=40, blank=True)
    ip_address = models.GenericIPAddressField(_('Địa chỉ IP'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)

    # Location data (optional)
    country = models.CharField(_('Quốc gia'), max_length=2, blank=True)
    city = models.CharField(_('Thành phố'), max_length=100, blank=True)

    # Referrer data
    referrer_url = models.URLField(_('URL giới thiệu'), blank=True)
    utm_source = models.CharField(_('UTM Source'), max_length=100, blank=True)
    utm_medium = models.CharField(_('UTM Medium'), max_length=100, blank=True)
    utm_campaign = models.CharField(_('UTM Campaign'), max_length=100, blank=True)

    # Metadata
    metadata = models.JSONField(_('Metadata'), default=dict, blank=True)
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)

    class Meta:
        verbose_name = _('Analytics chia sẻ')
        verbose_name_plural = _('Analytics chia sẻ')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['share', 'event_type']),
            models.Index(fields=['created_at']),
            models.Index(fields=['platform']),
        ]

    def __str__(self):
        return f"{self.event_type} - {self.share.share_token[:8]}... ({self.created_at})"
