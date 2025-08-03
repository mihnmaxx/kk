"""
User models for Kaydence & Kaiser project.
"""

import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """
    Custom User model with additional fields for Kaydence & Kaiser.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(_('Email address'), unique=True)
    phone = models.CharField(_('Phone number'), max_length=20, blank=True)
    birth_date = models.DateField(_('Birth date'), null=True, blank=True)
    gender = models.CharField(
        _('Gender'),
        max_length=10,
        choices=[
            ('male', _('Male')),
            ('female', _('Female')),
            ('other', _('Other')),
        ],
        blank=True
    )
    language = models.CharField(
        _('Preferred language'),
        max_length=5,
        choices=[
            ('vi', _('Tiếng Việt')),
            ('en', _('English')),
        ],
        default='vi'
    )
    is_verified = models.BooleanField(_('Email verified'), default=False)
    marketing_consent = models.BooleanField(_('Marketing consent'), default=False)
    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        db_table = 'users'

    def __str__(self):
        return self.email

    @property
    def full_name(self):
        """Return the full name of the user."""
        return f"{self.first_name} {self.last_name}".strip() or self.username


class UserProfile(models.Model):
    """
    Extended user profile information.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(_('Avatar'), upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(_('Bio'), max_length=500, blank=True)
    website = models.URLField(_('Website'), blank=True)
    location = models.CharField(_('Location'), max_length=100, blank=True)
    timezone = models.CharField(_('Timezone'), max_length=50, default='Asia/Ho_Chi_Minh')

    # Preferences
    newsletter_subscription = models.BooleanField(_('Newsletter subscription'), default=True)
    sms_notifications = models.BooleanField(_('SMS notifications'), default=True)
    email_notifications = models.BooleanField(_('Email notifications'), default=True)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')
        db_table = 'user_profiles'

    def __str__(self):
        return f"{self.user.email} Profile"


class UserAddress(models.Model):
    """
    User shipping/billing addresses.
    """
    ADDRESS_TYPES = [
        ('shipping', _('Shipping')),
        ('billing', _('Billing')),
        ('both', _('Both')),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    type = models.CharField(_('Address type'), max_length=10, choices=ADDRESS_TYPES)
    name = models.CharField(_('Recipient name'), max_length=100)
    phone = models.CharField(_('Phone number'), max_length=20)
    address_line_1 = models.CharField(_('Address line 1'), max_length=255)
    address_line_2 = models.CharField(_('Address line 2'), max_length=255, blank=True)
    city = models.CharField(_('City'), max_length=100)
    district = models.CharField(_('District'), max_length=100, blank=True)
    ward = models.CharField(_('Ward'), max_length=100, blank=True)
    postal_code = models.CharField(_('Postal code'), max_length=20, blank=True)
    country = models.CharField(_('Country'), max_length=2, default='VN')
    is_default = models.BooleanField(_('Default address'), default=False)

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('User Address')
        verbose_name_plural = _('User Addresses')
        db_table = 'user_addresses'
        unique_together = ['user', 'type', 'is_default']

    def __str__(self):
        return f"{self.user.email} - {self.get_type_display()} - {self.city}"

    def save(self, *args, **kwargs):
        # Ensure only one default address per type per user
        if self.is_default:
            UserAddress.objects.filter(
                user=self.user,
                type=self.type,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class UserPreferences(models.Model):
    """
    User shopping and app preferences.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')

    # Shopping preferences
    preferred_size = models.CharField(_('Preferred size'), max_length=10, blank=True)
    preferred_colors = models.JSONField(_('Preferred colors'), default=list, blank=True)
    preferred_brands = models.JSONField(_('Preferred brands'), default=list, blank=True)
    budget_range = models.CharField(
        _('Budget range'),
        max_length=20,
        choices=[
            ('under_500k', _('Under 500,000đ')),
            ('500k_1m', _('500,000đ - 1,000,000đ')),
            ('1m_2m', _('1,000,000đ - 2,000,000đ')),
            ('over_2m', _('Over 2,000,000đ')),
        ],
        blank=True
    )

    # Child information for better recommendations
    children_ages = models.JSONField(_('Children ages'), default=list, blank=True)
    children_genders = models.JSONField(_('Children genders'), default=list, blank=True)

    # App preferences
    theme = models.CharField(
        _('Theme'),
        max_length=10,
        choices=[
            ('light', _('Light')),
            ('dark', _('Dark')),
            ('auto', _('Auto')),
        ],
        default='light'
    )

    created_at = models.DateTimeField(_('Created at'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Updated at'), auto_now=True)

    class Meta:
        verbose_name = _('User Preferences')
        verbose_name_plural = _('User Preferences')
        db_table = 'user_preferences'

    def __str__(self):
        return f"{self.user.email} Preferences"
