"""
URL configuration for kaydence_kaiser project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

from .api_views import APIRootView, HealthCheckView, APIVersionView, APIStatsView

# API v1 URLs
api_v1_patterns = [
    # API Root
    path('', APIRootView.as_view(), name='api-root'),

    # Core API modules
    # path('auth/', include('accounts.api.urls')),  # Temporarily disabled for Phase 4 testing
    path('products/', include('products.api.urls')),
    path('orders/', include('orders.api.urls')),
    path('giftboxes/', include('giftboxes.api.urls')),
    path('outfits/', include('outfits.api.urls')),
    path('blog/', include('blog.api.urls')),
]

# API utility endpoints
api_utils_patterns = [
    path('health/', HealthCheckView.as_view(), name='health-check'),
    path('version/', APIVersionView.as_view(), name='api-version'),
    path('stats/', APIStatsView.as_view(), name='api-stats'),
]

urlpatterns = [
    # Root redirect to API docs
    path('', RedirectView.as_view(url='/api/docs/', permanent=False), name='root-redirect'),

    # Admin
    path('admin/', admin.site.urls),

    # API Documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # API Utilities
    path('api/', include(api_utils_patterns)),

    # API v1
    path('api/v1/', include(api_v1_patterns)),

    # OAuth2 - Temporarily disabled for Phase 4 testing
    # path('o/', include('oauth2_provider.urls', namespace='oauth2_provider')),

    # Allauth (Social Authentication) - Temporarily disabled for Phase 4 testing
    # path('accounts/', include('allauth.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
