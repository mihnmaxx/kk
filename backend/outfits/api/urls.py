"""
API URLs for outfits app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'outfits', views.OutfitViewSet, basename='outfit')
router.register(r'slots', views.OutfitSlotViewSet, basename='outfitslot')

urlpatterns = [
    # Outfit categories and products
    path('categories/', views.OutfitCategoriesView.as_view(), name='outfit-categories'),
    path('categories/<str:category>/products/', views.CategoryProductsView.as_view(), name='category-products'),
    
    # Outfit creation and management
    path('create/', views.CreateOutfitView.as_view(), name='create-outfit'),
    path('outfits/<uuid:outfit_id>/slots/', views.OutfitSlotsView.as_view(), name='outfit-slots'),
    path('outfits/<uuid:outfit_id>/update-slot/', views.UpdateOutfitSlotView.as_view(), name='update-outfit-slot'),
    path('outfits/<uuid:outfit_id>/clear-slot/', views.ClearOutfitSlotView.as_view(), name='clear-outfit-slot'),
    
    # Image generation
    path('outfits/<uuid:outfit_id>/generate-image/', views.GenerateOutfitImageView.as_view(), name='generate-outfit-image'),
    
    # Sharing and social features
    path('shared/<str:share_token>/', views.SharedOutfitView.as_view(), name='shared-outfit'),
    path('outfits/<uuid:outfit_id>/share/', views.ShareOutfitView.as_view(), name='share-outfit'),
    path('outfits/<uuid:outfit_id>/like/', views.LikeOutfitView.as_view(), name='like-outfit'),
    path('outfits/<uuid:outfit_id>/unlike/', views.UnlikeOutfitView.as_view(), name='unlike-outfit'),
    
    # Featured and recommendations
    path('featured/', views.FeaturedOutfitsView.as_view(), name='featured-outfits'),
    path('trending/', views.TrendingOutfitsView.as_view(), name='trending-outfits'),
    
    # Add to cart
    path('outfits/<uuid:outfit_id>/add-to-cart/', views.AddOutfitToCartView.as_view(), name='add-outfit-to-cart'),
    
    # ViewSet routes
    path('', include(router.urls)),
]
