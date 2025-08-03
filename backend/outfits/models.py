"""
Outfit Builder models for Kaydence & Kaiser project.
"""

import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model

User = get_user_model()


class Outfit(models.Model):
    """
    Customer's outfit created with the 3-slot system
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='outfits')

    # Outfit details
    name = models.CharField(_('Outfit name'), max_length=255, blank=True)
    description = models.TextField(_('Description'), blank=True)

    # Categorization
    category = models.CharField(
        _('Category'),
        max_length=20,
        choices=[
            ('baby', _('Baby (0-3 tuổi)')),
            ('girls', _('Girls (2-10 tuổi)')),
            ('boys', _('Boys (2-10 tuổi)')),
        ]
    )

    # Occasion/Theme
    occasion = models.CharField(
        _('Occasion'),
        max_length=50,
        choices=[
            ('casual', _('Casual')),
            ('formal', _('Formal')),
            ('party', _('Party')),
            ('school', _('School')),
            ('outdoor', _('Outdoor')),
            ('sleepwear', _('Sleepwear')),
            ('special', _('Special Occasion')),
        ],
        blank=True
    )

    # Season
    season = models.CharField(
        _('Season'),
        max_length=20,
        choices=[
            ('spring', _('Spring')),
            ('summer', _('Summer')),
            ('autumn', _('Autumn')),
            ('winter', _('Winter')),
            ('all_season', _('All Season')),
        ],
        blank=True
    )

    # Sharing and visibility
    share_token = models.CharField(_('Share token'), max_length=100, unique=True, blank=True)
    is_public = models.BooleanField(_('Public sharing'), default=False)
    is_featured = models.BooleanField(_('Featured outfit'), default=False)

    # Generated image
    generated_image = models.ImageField(_('Generated outfit image'), upload_to='outfit_images/', blank=True, null=True)

    # Session for guest users
    session_key = models.CharField(_('Session key'), max_length=40, blank=True)

    # Stats
    view_count = models.IntegerField(_('View count'), default=0, validators=[MinValueValidator(0)])
    like_count = models.IntegerField(_('Like count'), default=0, validators=[MinValueValidator(0)])

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Outfit')
        verbose_name_plural = _('Outfits')
        db_table = 'outfits'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['category']),
            models.Index(fields=['occasion']),
            models.Index(fields=['season']),
            models.Index(fields=['share_token']),
            models.Index(fields=['session_key']),
            models.Index(fields=['is_public']),
            models.Index(fields=['is_featured']),
        ]

    def __str__(self):
        if self.name:
            return self.name
        return f"{self.get_category_display()} Outfit - {self.created_at.strftime('%Y-%m-%d')}"

    def save(self, *args, **kwargs):
        # Generate share token if not exists
        if not self.share_token:
            import secrets
            self.share_token = secrets.token_urlsafe(16)

        # Auto-generate name if not provided
        if not self.name:
            self.name = f"{self.get_category_display()} Outfit"

        super().save(*args, **kwargs)

    @property
    def is_complete(self):
        """Check if outfit has all required slots filled"""
        slots = self.slots.all()
        return len(slots) >= 1  # At least one item required

    @property
    def total_price(self):
        """Calculate total price of all items in outfit"""
        return sum(
            slot.product.current_price for slot in self.slots.all()
            if slot.product
        )

    @property
    def slot_count(self):
        """Get number of filled slots"""
        return self.slots.filter(product__isnull=False).count()

    def get_share_url(self):
        """Get public sharing URL"""
        return f"/outfits/shared/{self.share_token}/"

    def get_absolute_url(self):
        """Get outfit URL"""
        return f"/outfits/{self.id}/"

    def increment_view_count(self):
        """Increment view count"""
        self.view_count += 1
        self.save(update_fields=['view_count'])

    def increment_like_count(self):
        """Increment like count"""
        self.like_count += 1
        self.save(update_fields=['like_count'])


class OutfitSlot(models.Model):
    """
    Individual slots in the 3-slot outfit system
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name='slots')

    # Slot configuration
    slot_number = models.IntegerField(
        _('Slot number'),
        validators=[MinValueValidator(1), MaxValueValidator(3)],
        help_text=_('1: Head accessories, 2: Main clothing, 3: Other accessories')
    )

    slot_type = models.CharField(
        _('Slot type'),
        max_length=20,
        choices=[
            ('head', _('Head Accessories')),
            ('main', _('Main Clothing')),
            ('accessories', _('Other Accessories')),
        ]
    )

    # Product assignment
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='outfit_slots'
    )
    variant = models.ForeignKey(
        'products.ProductVariant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='outfit_slots'
    )

    # Slot customization
    position_x = models.IntegerField(_('X Position'), default=0, help_text=_('Position in outfit preview'))
    position_y = models.IntegerField(_('Y Position'), default=0, help_text=_('Position in outfit preview'))
    scale = models.FloatField(_('Scale'), default=1.0, validators=[MinValueValidator(0.1), MaxValueValidator(3.0)])
    rotation = models.IntegerField(_('Rotation'), default=0, validators=[MinValueValidator(-360), MaxValueValidator(360)])

    # Metadata
    notes = models.TextField(_('Notes'), blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('Outfit Slot')
        verbose_name_plural = _('Outfit Slots')
        db_table = 'outfit_slots'
        ordering = ['slot_number']
        unique_together = ['outfit', 'slot_number']
        indexes = [
            models.Index(fields=['outfit']),
            models.Index(fields=['slot_number']),
            models.Index(fields=['slot_type']),
            models.Index(fields=['product']),
            models.Index(fields=['variant']),
        ]

    def __str__(self):
        product_name = "Empty"
        if self.product:
            product_name = self.variant.name if self.variant else self.product.name_vi
        return f"{self.outfit} - Slot {self.slot_number}: {product_name}"

    @property
    def is_filled(self):
        """Check if slot has a product assigned"""
        return self.product is not None

    @property
    def display_name(self):
        """Get display name for the slot"""
        if self.product:
            return self.variant.name if self.variant else self.product.name_vi
        return f"Empty {self.get_slot_type_display()}"

    @property
    def price(self):
        """Get price of the item in this slot"""
        if not self.product:
            return 0
        if self.variant:
            return self.variant.current_price
        return self.product.current_price

    def clear_slot(self):
        """Clear the slot by removing product and variant"""
        self.product = None
        self.variant = None
        self.save(update_fields=['product', 'variant'])

    def assign_product(self, product, variant=None):
        """Assign a product (and optionally variant) to this slot"""
        self.product = product
        self.variant = variant
        self.save(update_fields=['product', 'variant'])


class OutfitLike(models.Model):
    """
    User likes for outfits
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='outfit_likes')
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name='likes')

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Outfit Like')
        verbose_name_plural = _('Outfit Likes')
        db_table = 'outfit_likes'
        unique_together = ['user', 'outfit']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['outfit']),
        ]

    def __str__(self):
        return f"{self.user.email} likes {self.outfit}"


class OutfitView(models.Model):
    """
    Track outfit views for analytics
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    outfit = models.ForeignKey(Outfit, on_delete=models.CASCADE, related_name='views')
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='outfit_views')

    # Tracking info
    ip_address = models.GenericIPAddressField(_('IP Address'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)
    referrer = models.URLField(_('Referrer'), blank=True)

    # Session for guest users
    session_key = models.CharField(_('Session key'), max_length=40, blank=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)

    class Meta:
        verbose_name = _('Outfit View')
        verbose_name_plural = _('Outfit Views')
        db_table = 'outfit_views'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['outfit']),
            models.Index(fields=['user']),
            models.Index(fields=['session_key']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        viewer = self.user.email if self.user else f"Guest ({self.session_key[:8]})"
        return f"{viewer} viewed {self.outfit}"
