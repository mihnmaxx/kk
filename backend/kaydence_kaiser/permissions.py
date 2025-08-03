"""
Custom permissions for Kaydence & Kaiser API.
"""

from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner of the object.
        return obj.user == request.user


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Custom permission to only allow owners or admin users to access an object.
    """

    def has_object_permission(self, request, view, obj):
        # Admin users have full access
        if request.user and request.user.is_staff:
            return True
            
        # Owners have full access
        return obj.user == request.user


class IsAuthenticatedOrReadOnly(permissions.BasePermission):
    """
    Custom permission to allow read-only access to anonymous users,
    but require authentication for write operations.
    """

    def has_permission(self, request, view):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to authenticated users.
        return request.user and request.user.is_authenticated


class IsGuestOrAuthenticated(permissions.BasePermission):
    """
    Allow access to both authenticated users and guests with session.
    """

    def has_permission(self, request, view):
        # Allow authenticated users
        if request.user and request.user.is_authenticated:
            return True
            
        # Allow guests with session
        return bool(request.session.session_key)


class CanManageCart(permissions.BasePermission):
    """
    Permission for cart management - user must own the cart or be guest with session.
    """

    def has_object_permission(self, request, view, obj):
        # If user is authenticated and owns the cart
        if request.user and request.user.is_authenticated and obj.user == request.user:
            return True
            
        # If guest user with matching session
        if not obj.user and obj.session_key == request.session.session_key:
            return True
            
        return False


class CanViewOrder(permissions.BasePermission):
    """
    Permission for viewing orders - user must own the order or be guest with email.
    """

    def has_object_permission(self, request, view, obj):
        # If user is authenticated and owns the order
        if request.user and request.user.is_authenticated and obj.user == request.user:
            return True
            
        # If guest order and email matches (for guest order tracking)
        if not obj.user and request.data.get('email') == obj.guest_email:
            return True
            
        # Admin users can view all orders
        if request.user and request.user.is_staff:
            return True
            
        return False


class CanManageGiftBox(permissions.BasePermission):
    """
    Permission for gift box management.
    """

    def has_object_permission(self, request, view, obj):
        # Public gift boxes can be viewed by anyone
        if request.method in permissions.SAFE_METHODS and obj.is_public:
            return True
            
        # If user is authenticated and owns the gift box
        if request.user and request.user.is_authenticated and obj.user == request.user:
            return True
            
        # If guest user with matching session
        if not obj.user and obj.session_key == request.session.session_key:
            return True
            
        return False


class CanManageOutfit(permissions.BasePermission):
    """
    Permission for outfit management.
    """

    def has_object_permission(self, request, view, obj):
        # Public outfits can be viewed by anyone
        if request.method in permissions.SAFE_METHODS and obj.is_public:
            return True
            
        # If user is authenticated and owns the outfit
        if request.user and request.user.is_authenticated and obj.user == request.user:
            return True
            
        # If guest user with matching session
        if not obj.user and obj.session_key == request.session.session_key:
            return True
            
        return False


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow admin users to edit objects.
    """

    def has_permission(self, request, view):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to admin users
        return request.user and request.user.is_staff


class IsVerifiedUser(permissions.BasePermission):
    """
    Permission that requires user to have verified email.
    """

    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.is_verified
        )


class HasValidSession(permissions.BasePermission):
    """
    Permission that requires a valid session (for guest users).
    """

    def has_permission(self, request, view):
        # Authenticated users always have permission
        if request.user and request.user.is_authenticated:
            return True
            
        # Check for valid session
        return bool(request.session.session_key)


class CanAccessSharedContent(permissions.BasePermission):
    """
    Permission for accessing shared content via share tokens.
    """

    def has_permission(self, request, view):
        # Always allow access to shared content
        return True

    def has_object_permission(self, request, view, obj):
        # If content is public, allow access
        if hasattr(obj, 'is_public') and obj.is_public:
            return True
            
        # If user owns the content
        if request.user and request.user.is_authenticated and obj.user == request.user:
            return True
            
        # If accessing via share token (handled in view)
        return True
