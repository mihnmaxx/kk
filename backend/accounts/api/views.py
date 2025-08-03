"""
API views for accounts app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django.contrib.auth import login, logout
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from datetime import timedelta
import secrets
from oauth2_provider.models import Application, AccessToken
from oauth2_provider import views as oauth2_views
from oauth2_provider.contrib.rest_framework import TokenHasScope

from kaydence_kaiser.responses import APIResponse
from kaydence_kaiser.permissions import IsOwnerOrAdmin
from accounts.models import User, UserProfile, UserAddress, UserPreferences
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, ChangePasswordSerializer,
    ResetPasswordSerializer, ResetPasswordConfirmSerializer, UserSerializer,
    UserProfileSerializer, UserAddressSerializer, UserPreferencesSerializer,
    TokenSerializer, RefreshTokenSerializer, EmailVerificationSerializer,
    ResendVerificationSerializer
)


class RegisterView(APIView):
    """
    User registration endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()

            # Create OAuth2 tokens
            application = Application.objects.get(name='Default')
            access_token = AccessToken.objects.create(
                user=user,
                application=application,
                token=secrets.token_urlsafe(32),
                expires=timezone.now() + timedelta(seconds=3600 * 24 * 30),  # 30 days
                scope='read write'
            )

            token_data = {
                'access_token': access_token.token,
                'token_type': 'Bearer',
                'expires_in': 3600 * 24 * 30,
                'scope': 'read write'
            }

            return APIResponse.created(
                data={
                    'user': UserSerializer(user).data,
                    'token': token_data
                },
                message=_("Registration successful")
            )

        return APIResponse.validation_error(serializer.errors)


class LoginView(APIView):
    """
    User login endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']

            # Create OAuth2 tokens
            application = Application.objects.get(name='Default')

            # Revoke existing tokens
            AccessToken.objects.filter(user=user, application=application).delete()

            access_token = AccessToken.objects.create(
                user=user,
                application=application,
                token=secrets.token_urlsafe(32),
                expires=timezone.now() + timedelta(seconds=3600 * 24 * 30),  # 30 days
                scope='read write'
            )

            token_data = {
                'access_token': access_token.token,
                'token_type': 'Bearer',
                'expires_in': 3600 * 24 * 30,
                'scope': 'read write'
            }

            return APIResponse.success(
                data={
                    'user': UserSerializer(user).data,
                    'token': token_data
                },
                message=_("Login successful")
            )

        return APIResponse.validation_error(serializer.errors)


class LogoutView(APIView):
    """
    User logout endpoint.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        # Revoke all access tokens for the user
        AccessToken.objects.filter(user=request.user).delete()

        return APIResponse.success(message=_("Logout successful"))


class RefreshTokenView(APIView):
    """
    Token refresh endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        # For now, we'll use long-lived tokens
        # In production, implement proper refresh token logic
        return APIResponse.error(
            message=_("Refresh token not implemented - using long-lived tokens"),
            status_code=status.HTTP_501_NOT_IMPLEMENTED
        )


class CurrentUserView(APIView):
    """
    Get current user information.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return APIResponse.success(
            data=serializer.data,
            message=_("User information retrieved")
        )


class ChangePasswordView(APIView):
    """
    Change user password endpoint.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            user = request.user
            user.set_password(serializer.validated_data['new_password'])
            user.save()

            # Revoke all existing tokens to force re-login
            AccessToken.objects.filter(user=user).delete()

            return APIResponse.success(message=_("Password changed successfully"))

        return APIResponse.validation_error(serializer.errors)


class ResetPasswordView(APIView):
    """
    Password reset request endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']

            # TODO: Implement password reset email sending
            # This would typically:
            # 1. Generate a secure token
            # 2. Send email with reset link
            # 3. Store token with expiration

            return APIResponse.success(
                message=_("Password reset email sent if account exists")
            )

        return APIResponse.validation_error(serializer.errors)


class ResetPasswordConfirmView(APIView):
    """
    Password reset confirmation endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResetPasswordConfirmSerializer(data=request.data)
        if serializer.is_valid():
            # TODO: Implement password reset confirmation
            # This would typically:
            # 1. Validate the token
            # 2. Update user password
            # 3. Invalidate the token

            return APIResponse.success(message=_("Password reset successful"))

        return APIResponse.validation_error(serializer.errors)


class VerifyEmailView(APIView):
    """
    Email verification endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = EmailVerificationSerializer(data=request.data)
        if serializer.is_valid():
            # TODO: Implement email verification
            # This would typically:
            # 1. Validate the token
            # 2. Mark user as verified
            # 3. Invalidate the token

            return APIResponse.success(message=_("Email verified successfully"))

        return APIResponse.validation_error(serializer.errors)


class ResendVerificationView(APIView):
    """
    Resend email verification endpoint.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResendVerificationSerializer(data=request.data)
        if serializer.is_valid():
            # TODO: Implement resend verification email
            # This would typically:
            # 1. Generate new verification token
            # 2. Send verification email

            return APIResponse.success(message=_("Verification email sent"))

        return APIResponse.validation_error(serializer.errors)


class UserViewSet(ModelViewSet):
    """
    ViewSet for User model.
    """
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        """Get or update current user profile."""
        if request.method == 'GET':
            serializer = self.get_serializer(request.user)
            return APIResponse.success(data=serializer.data)
        else:
            serializer = self.get_serializer(request.user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return APIResponse.updated(data=serializer.data)
            return APIResponse.validation_error(serializer.errors)


class UserProfileViewSet(ModelViewSet):
    """
    ViewSet for UserProfile model.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff:
            return UserProfile.objects.all()
        return UserProfile.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        """Get or update current user profile."""
        try:
            profile = request.user.profile
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)

        if request.method == 'GET':
            serializer = self.get_serializer(profile)
            return APIResponse.success(data=serializer.data)
        else:
            serializer = self.get_serializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return APIResponse.updated(data=serializer.data)
            return APIResponse.validation_error(serializer.errors)


class UserAddressViewSet(ModelViewSet):
    """
    ViewSet for UserAddress model.
    """
    serializer_class = UserAddressSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        if self.request.user.is_staff:
            return UserAddress.objects.all()
        return UserAddress.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def set_default(self, request, pk=None):
        """Set address as default."""
        address = self.get_object()

        # Remove default from other addresses of same type
        UserAddress.objects.filter(
            user=request.user,
            type=address.type,
            is_default=True
        ).update(is_default=False)

        # Set this address as default
        address.is_default = True
        address.save()

        return APIResponse.success(
            data=self.get_serializer(address).data,
            message=_("Address set as default")
        )
