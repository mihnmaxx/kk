"""
API URLs for accounts app.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from . import views

# Create router for ViewSets
router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')
router.register(r'profiles', views.UserProfileViewSet, basename='userprofile')
router.register(r'addresses', views.UserAddressViewSet, basename='useraddress')

urlpatterns = [
    # Authentication endpoints
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('refresh/', views.RefreshTokenView.as_view(), name='refresh'),
    path('me/', views.CurrentUserView.as_view(), name='current-user'),
    
    # Password management
    path('password/change/', views.ChangePasswordView.as_view(), name='change-password'),
    path('password/reset/', views.ResetPasswordView.as_view(), name='reset-password'),
    path('password/reset/confirm/', views.ResetPasswordConfirmView.as_view(), name='reset-password-confirm'),
    
    # Email verification
    path('verify-email/', views.VerifyEmailView.as_view(), name='verify-email'),
    path('resend-verification/', views.ResendVerificationView.as_view(), name='resend-verification'),
    
    # Social authentication
    path('social/', include('allauth.socialaccount.urls')),
    
    # ViewSet routes
    path('', include(router.urls)),
]
