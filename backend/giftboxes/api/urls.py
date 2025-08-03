"""
API URLs for giftboxes app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'templates', views.GiftBoxTemplateViewSet, basename='giftboxtemplate')
router.register(r'variants', views.GiftBoxVariantViewSet, basename='giftboxvariant')
router.register(r'giftboxes', views.GiftBoxViewSet, basename='giftbox')

urlpatterns = [
    # Template management
    path('templates/featured/', views.FeaturedTemplatesView.as_view(), name='featured-templates'),
    path('templates/<int:template_id>/variants/', views.TemplateVariantsView.as_view(), name='template-variants'),
    
    # Gift box creation and management
    path('create/', views.CreateGiftBoxView.as_view(), name='create-giftbox'),
    path('giftboxes/<uuid:giftbox_id>/add-item/', views.AddGiftBoxItemView.as_view(), name='add-giftbox-item'),
    path('giftboxes/<uuid:giftbox_id>/remove-item/', views.RemoveGiftBoxItemView.as_view(), name='remove-giftbox-item'),
    path('giftboxes/<uuid:giftbox_id>/update-variants/', views.UpdateGiftBoxVariantsView.as_view(), name='update-giftbox-variants'),
    
    # Pricing and calculations
    path('calculate-price/', views.CalculateGiftBoxPriceView.as_view(), name='calculate-giftbox-price'),
    path('calculate-price-advanced/', views.AdvancedPriceCalculationView.as_view(), name='calculate-price-advanced'),

    # Recommendations
    path('recommendations/', views.RecommendationViewSet.as_view({'get': 'list'}), name='recommendations'),
    path('recommendations/personalized/', views.RecommendationViewSet.as_view({'get': 'personalized'}), name='recommendations-personalized'),
    path('recommendations/similar/<int:pk>/', views.RecommendationViewSet.as_view({'get': 'similar'}), name='recommendations-similar'),
    path('recommendations/bundles/', views.RecommendationViewSet.as_view({'get': 'bundles'}), name='recommendations-bundles'),
    path('<str:giftbox_id>/item-recommendations/', views.GiftBoxItemRecommendationView.as_view(), name='giftbox-item-recommendations'),
    path('track-view/', views.TrackViewView.as_view(), name='track-view'),

    # Preview and Sharing
    path('<str:giftbox_id>/preview/', views.GiftBoxPreviewView.as_view(), name='giftbox-preview'),
    path('<str:giftbox_id>/preview-image/', views.GiftBoxPreviewImageView.as_view(), name='giftbox-preview-image'),
    path('<str:giftbox_id>/share/', views.GiftBoxShareView.as_view(), name='giftbox-share'),
    path('<str:giftbox_id>/qr-code/', views.GiftBoxQRCodeView.as_view(), name='giftbox-qr-code'),
    path('<str:giftbox_id>/share-email/', views.ShareEmailView.as_view(), name='giftbox-share-email'),
    path('shared/<str:share_token>/', views.SharedGiftBoxView.as_view(), name='shared-giftbox'),
    path('preview-themes/', views.PreviewThemeListView.as_view(), name='preview-themes'),
    
    # ViewSet routes
    path('', include(router.urls)),
]
