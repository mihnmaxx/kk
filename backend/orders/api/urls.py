"""
API URLs for orders app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'carts', views.CartViewSet, basename='cart')
router.register(r'orders', views.OrderViewSet, basename='order')
router.register(r'payments', views.PaymentViewSet, basename='payment')

urlpatterns = [
    # Cart management
    path('cart/current/', views.CurrentCartView.as_view(), name='current-cart'),
    path('cart/add/', views.AddToCartView.as_view(), name='add-to-cart'),
    path('cart/items/<uuid:item_id>/update/', views.UpdateCartItemView.as_view(), name='update-cart-item'),
    path('cart/items/<uuid:item_id>/remove/', views.RemoveFromCartView.as_view(), name='remove-from-cart'),
    path('cart/merge/', views.MergeCartView.as_view(), name='merge-cart'),
    
    # Cart conversions
    path('cart/convert-to-giftbox/', views.ConvertToGiftBoxView.as_view(), name='convert-to-giftbox'),
    
    # Order management
    path('orders/create/', views.CreateOrderView.as_view(), name='create-order'),
    path('orders/<uuid:order_id>/cancel/', views.CancelOrderView.as_view(), name='cancel-order'),
    path('orders/<str:order_number>/track/', views.TrackOrderView.as_view(), name='track-order'),
    
    # Guest order tracking
    path('guest/orders/<str:order_number>/', views.GuestOrderView.as_view(), name='guest-order'),
    
    # Payment processing
    path('payments/create/', views.CreatePaymentView.as_view(), name='create-payment'),
    path('payments/webhook/', views.PaymentWebhookView.as_view(), name='payment-webhook'),
    path('payments/<uuid:payment_id>/verify/', views.VerifyPaymentView.as_view(), name='verify-payment'),
    
    # ViewSet routes
    path('', include(router.urls)),
]
