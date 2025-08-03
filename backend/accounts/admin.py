"""
Admin configuration for accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User, UserProfile, UserAddress, UserPreferences


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = _('Profile')


class UserAddressInline(admin.TabularInline):
    model = UserAddress
    extra = 0
    verbose_name_plural = _('Addresses')


class UserPreferencesInline(admin.StackedInline):
    model = UserPreferences
    can_delete = False
    verbose_name_plural = _('Preferences')


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model."""

    inlines = [UserProfileInline, UserAddressInline, UserPreferencesInline]

    list_display = [
        'email', 'username', 'first_name', 'last_name',
        'is_verified', 'is_staff', 'is_active', 'created_at'
    ]
    list_filter = [
        'is_staff', 'is_superuser', 'is_active', 'is_verified',
        'gender', 'language', 'marketing_consent', 'created_at'
    ]
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone']
    ordering = ['-created_at']

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'birth_date', 'gender')
        }),
        (_('Preferences'), {
            'fields': ('language', 'marketing_consent')
        }),
        (_('Permissions'), {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_verified', 'groups', 'user_permissions'),
        }),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )

    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin configuration for UserProfile model."""

    list_display = ['user', 'location', 'newsletter_subscription', 'created_at']
    list_filter = ['newsletter_subscription', 'sms_notifications', 'email_notifications', 'created_at']
    search_fields = ['user__email', 'user__username', 'location']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    """Admin configuration for UserAddress model."""

    list_display = ['user', 'type', 'name', 'city', 'is_default', 'created_at']
    list_filter = ['type', 'country', 'is_default', 'created_at']
    search_fields = ['user__email', 'name', 'city', 'address_line_1']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    """Admin configuration for UserPreferences model."""

    list_display = ['user', 'budget_range', 'theme', 'created_at']
    list_filter = ['budget_range', 'theme', 'created_at']
    search_fields = ['user__email', 'user__username']
    readonly_fields = ['created_at', 'updated_at']
