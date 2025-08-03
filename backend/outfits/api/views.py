"""
API views for outfits app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly, AllowAny
from django.shortcuts import get_object_or_404
from django.db.models import Q, Count
from django.utils import translation

from ..models import Outfit, OutfitSlot, OutfitLike, OutfitView
from ..serializers import (
    OutfitSerializer, OutfitSlotSerializer, CreateOutfitSerializer,
    OutfitCategorySerializer, SharedOutfitSerializer, OutfitLikeSerializer
)
from products.models import Product, Category


class OutfitViewSet(ModelViewSet):
    """
    ViewSet for managing outfits
    """
    serializer_class = OutfitSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Get outfits based on user authentication
        """
        if self.request.user.is_authenticated:
            return Outfit.objects.filter(user=self.request.user).prefetch_related('slots__product', 'slots__variant')
        else:
            # For guest users, filter by session
            session_key = self.request.session.session_key
            if session_key:
                return Outfit.objects.filter(session_key=session_key).prefetch_related('slots__product', 'slots__variant')
            return Outfit.objects.none()

    def get_serializer_class(self):
        """
        Return appropriate serializer based on action
        """
        if self.action == 'create':
            return CreateOutfitSerializer
        return OutfitSerializer

    def perform_create(self, serializer):
        """
        Create outfit with user or session context
        """
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            # Ensure session exists for guest users
            if not self.request.session.session_key:
                self.request.session.create()
            serializer.save(session_key=self.request.session.session_key)

    @action(detail=True, methods=['post'])
    def like(self, request, pk=None):
        """
        Like an outfit
        """
        outfit = self.get_object()
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to like outfits'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        like, created = OutfitLike.objects.get_or_create(
            user=request.user,
            outfit=outfit
        )

        if created:
            outfit.increment_like_count()
            return Response({'message': 'Outfit liked successfully'})
        else:
            return Response({'message': 'Outfit already liked'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['delete'])
    def unlike(self, request, pk=None):
        """
        Unlike an outfit
        """
        outfit = self.get_object()
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        try:
            like = OutfitLike.objects.get(user=request.user, outfit=outfit)
            like.delete()
            outfit.like_count = max(0, outfit.like_count - 1)
            outfit.save(update_fields=['like_count'])
            return Response({'message': 'Outfit unliked successfully'})
        except OutfitLike.DoesNotExist:
            return Response({'message': 'Outfit not liked'}, status=status.HTTP_400_BAD_REQUEST)


class OutfitSlotViewSet(ModelViewSet):
    """
    ViewSet for managing outfit slots
    """
    serializer_class = OutfitSlotSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        """
        Get slots based on user authentication and outfit ownership
        """
        outfit_id = self.request.query_params.get('outfit_id')
        if not outfit_id:
            return OutfitSlot.objects.none()

        # Check outfit ownership
        if self.request.user.is_authenticated:
            outfit_filter = Q(outfit__user=self.request.user)
        else:
            session_key = self.request.session.session_key
            if session_key:
                outfit_filter = Q(outfit__session_key=session_key)
            else:
                return OutfitSlot.objects.none()

        return OutfitSlot.objects.filter(
            outfit_filter & Q(outfit__id=outfit_id)
        ).select_related('product', 'variant')


class OutfitCategoriesView(APIView):
    """
    Get categories for outfit builder by age group
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """
        Get categories grouped by age group for outfit builder
        """
        age_group = request.query_params.get('age_group')

        # Base queryset for active categories with products
        queryset = Category.objects.filter(
            is_active=True,
            products__is_active=True
        ).annotate(
            product_count=Count('products', filter=Q(products__is_active=True))
        ).filter(product_count__gt=0).distinct()

        # Filter by age group if provided
        if age_group and age_group in ['baby', 'girls', 'boys']:
            queryset = queryset.filter(age_group=age_group)

        # Group categories by age group
        categories_by_age = {}

        for category in queryset:
            age = category.age_group or 'unisex'
            if age not in categories_by_age:
                categories_by_age[age] = []
            categories_by_age[age].append(category)

        # Serialize categories
        result = {}
        for age, categories in categories_by_age.items():
            serializer = OutfitCategorySerializer(categories, many=True, context={'request': request})
            result[age] = serializer.data

        return Response({
            'success': True,
            'data': result,
            'message': 'Categories retrieved successfully'
        })

class CategoryProductsView(APIView):
    """
    Get products by category for outfit builder
    """
    permission_classes = [AllowAny]

    def get(self, request, category):
        """
        Get products for a specific category, filtered by age group and slot type
        """
        age_group = request.query_params.get('age_group')
        slot_type = request.query_params.get('slot_type')

        # Get category
        try:
            if category.isdigit():
                category_obj = Category.objects.get(id=category, is_active=True)
            else:
                category_obj = Category.objects.get(slug=category, is_active=True)
        except Category.DoesNotExist:
            return Response(
                {'error': 'Category not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Base queryset for active products
        queryset = Product.objects.filter(
            category=category_obj,
            is_active=True
        ).select_related('category').prefetch_related('images', 'variants')

        # Filter by age group if provided
        if age_group and age_group in ['baby', 'girls', 'boys']:
            queryset = queryset.filter(age_group=age_group)

        # Filter by slot type if provided (based on product tags or category)
        if slot_type:
            if slot_type == 'head':
                # Filter for head accessories (hats, headbands, etc.)
                queryset = queryset.filter(
                    Q(tags__icontains='head') |
                    Q(tags__icontains='hat') |
                    Q(tags__icontains='headband') |
                    Q(category__name_vi__icontains='mũ') |
                    Q(category__name_vi__icontains='băng đầu')
                )
            elif slot_type == 'main':
                # Filter for main clothing (shirts, dresses, pants, etc.)
                queryset = queryset.filter(
                    Q(tags__icontains='clothing') |
                    Q(tags__icontains='shirt') |
                    Q(tags__icontains='dress') |
                    Q(tags__icontains='pants') |
                    Q(category__name_vi__icontains='áo') |
                    Q(category__name_vi__icontains='váy') |
                    Q(category__name_vi__icontains='quần')
                )
            elif slot_type == 'accessories':
                # Filter for other accessories (shoes, bags, jewelry, etc.)
                queryset = queryset.filter(
                    Q(tags__icontains='accessories') |
                    Q(tags__icontains='shoes') |
                    Q(tags__icontains='bag') |
                    Q(tags__icontains='jewelry') |
                    Q(category__name_vi__icontains='giày') |
                    Q(category__name_vi__icontains='túi') |
                    Q(category__name_vi__icontains='phụ kiện')
                )

        # Pagination
        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        paginator.page_size = 20
        paginated_products = paginator.paginate_queryset(queryset, request)

        # Serialize products
        from ..serializers import OutfitProductSerializer
        serializer = OutfitProductSerializer(
            paginated_products,
            many=True,
            context={'request': request}
        )

        return paginator.get_paginated_response({
            'success': True,
            'data': serializer.data,
            'category': {
                'id': category_obj.id,
                'name': category_obj.name,
                'slug': category_obj.slug,
                'age_group': category_obj.age_group
            },
            'filters': {
                'age_group': age_group,
                'slot_type': slot_type
            },
            'message': 'Products retrieved successfully'
        })

class CreateOutfitView(APIView):
    """
    Create a new outfit with empty slots
    """
    permission_classes = [AllowAny]  # Allow both authenticated and guest users

    def post(self, request):
        """
        Create a new outfit
        """
        serializer = CreateOutfitSerializer(data=request.data, context={'request': request})

        if serializer.is_valid():
            outfit = serializer.save()

            # Return created outfit with slots
            outfit_serializer = OutfitSerializer(outfit, context={'request': request})
            return Response({
                'success': True,
                'data': outfit_serializer.data,
                'message': 'Outfit created successfully'
            }, status=status.HTTP_201_CREATED)

        return Response({
            'success': False,
            'errors': serializer.errors,
            'message': 'Failed to create outfit'
        }, status=status.HTTP_400_BAD_REQUEST)


class OutfitSlotsView(APIView):
    """
    Get slots for a specific outfit
    """
    permission_classes = [AllowAny]

    def get(self, request, outfit_id):
        """
        Get all slots for an outfit
        """
        # Check outfit ownership
        try:
            if request.user.is_authenticated:
                outfit = Outfit.objects.get(id=outfit_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    # Create session if it doesn't exist
                    request.session.create()
                    session_key = request.session.session_key
                outfit = Outfit.objects.get(id=outfit_id, session_key=session_key)
        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Outfit not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get slots
        slots = outfit.slots.all().select_related('product', 'variant').order_by('slot_number')
        serializer = OutfitSlotSerializer(slots, many=True, context={'request': request})

        return Response({
            'success': True,
            'data': serializer.data,
            'outfit': {
                'id': outfit.id,
                'name': outfit.name,
                'category': outfit.category,
                'is_complete': outfit.is_complete,
                'total_price': float(outfit.total_price)
            },
            'message': 'Slots retrieved successfully'
        })

class UpdateOutfitSlotView(APIView):
    """
    Update a specific slot in an outfit
    """
    permission_classes = [AllowAny]

    def put(self, request, outfit_id):
        """
        Update a slot with product and variant
        """
        slot_number = request.data.get('slot_number')
        product_id = request.data.get('product_id')
        variant_id = request.data.get('variant_id')

        if not slot_number:
            return Response(
                {'error': 'slot_number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check outfit ownership
        try:
            if request.user.is_authenticated:
                outfit = Outfit.objects.get(id=outfit_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    # Create session if it doesn't exist
                    request.session.create()
                    session_key = request.session.session_key
                outfit = Outfit.objects.get(id=outfit_id, session_key=session_key)
        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Outfit not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get the slot
        try:
            slot = outfit.slots.get(slot_number=slot_number)
        except OutfitSlot.DoesNotExist:
            return Response(
                {'error': 'Slot not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Validate and get product
        product = None
        variant = None

        if product_id:
            try:
                product = Product.objects.get(id=product_id, is_active=True)
            except Product.DoesNotExist:
                return Response(
                    {'error': 'Product not found'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Validate variant if provided
            if variant_id:
                try:
                    variant = product.variants.get(id=variant_id)
                except:
                    return Response(
                        {'error': 'Variant not found or does not belong to product'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

        # Update slot
        slot.product = product
        slot.variant = variant

        # Update position and styling if provided
        if 'position_x' in request.data:
            slot.position_x = request.data['position_x']
        if 'position_y' in request.data:
            slot.position_y = request.data['position_y']
        if 'scale' in request.data:
            slot.scale = request.data['scale']
        if 'rotation' in request.data:
            slot.rotation = request.data['rotation']
        if 'notes' in request.data:
            slot.notes = request.data['notes']

        slot.save()

        # Serialize updated slot
        serializer = OutfitSlotSerializer(slot, context={'request': request})

        return Response({
            'success': True,
            'data': serializer.data,
            'outfit': {
                'id': outfit.id,
                'is_complete': outfit.is_complete,
                'total_price': float(outfit.total_price),
                'slot_count': outfit.slot_count
            },
            'message': 'Slot updated successfully'
        })


class ClearOutfitSlotView(APIView):
    """
    Clear a specific slot in an outfit
    """
    permission_classes = [AllowAny]

    def delete(self, request, outfit_id):
        """
        Clear a slot by removing product and variant
        """
        slot_number = request.query_params.get('slot_number')

        if not slot_number:
            return Response(
                {'error': 'slot_number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Check outfit ownership
        try:
            if request.user.is_authenticated:
                outfit = Outfit.objects.get(id=outfit_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    # Create session if it doesn't exist
                    request.session.create()
                    session_key = request.session.session_key
                outfit = Outfit.objects.get(id=outfit_id, session_key=session_key)
        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Outfit not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Get and clear the slot
        try:
            slot = outfit.slots.get(slot_number=slot_number)
            slot.clear_slot()

            # Serialize cleared slot
            serializer = OutfitSlotSerializer(slot, context={'request': request})

            return Response({
                'success': True,
                'data': serializer.data,
                'outfit': {
                    'id': outfit.id,
                    'is_complete': outfit.is_complete,
                    'total_price': float(outfit.total_price),
                    'slot_count': outfit.slot_count
                },
                'message': 'Slot cleared successfully'
            })
        except OutfitSlot.DoesNotExist:
            return Response(
                {'error': 'Slot not found'},
                status=status.HTTP_404_NOT_FOUND
            )

class GenerateOutfitImageView(APIView):
    """
    Generate outfit image from 3 slots
    """
    permission_classes = [AllowAny]

    def post(self, request, outfit_id):
        """
        Generate and save outfit image
        """
        # Check outfit ownership
        try:
            if request.user.is_authenticated:
                outfit = Outfit.objects.get(id=outfit_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    # Create session if it doesn't exist
                    request.session.create()
                    session_key = request.session.session_key
                outfit = Outfit.objects.get(id=outfit_id, session_key=session_key)
        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Outfit not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Generate image
        from ..services import outfit_image_generator

        try:
            image_url = outfit_image_generator.generate_outfit_image(outfit)

            if image_url:
                # Build absolute URL
                if request:
                    image_url = request.build_absolute_uri(image_url)

                return Response({
                    'success': True,
                    'data': {
                        'outfit_id': outfit.id,
                        'image_url': image_url,
                        'generated_at': outfit.updated_at.isoformat()
                    },
                    'message': 'Outfit image generated successfully'
                })
            else:
                return Response({
                    'success': False,
                    'error': 'Failed to generate outfit image',
                    'message': 'Image generation failed'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        except Exception as e:
            return Response({
                'success': False,
                'error': str(e),
                'message': 'Error generating outfit image'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class SharedOutfitView(APIView):
    """
    Public view for shared outfits (no authentication required)
    """
    permission_classes = [AllowAny]

    def get(self, request, share_token):
        """
        Get shared outfit by share token
        """
        try:
            outfit = Outfit.objects.prefetch_related('slots__product', 'slots__variant').get(
                share_token=share_token,
                is_public=True
            )

            # Increment view count
            outfit.increment_view_count()

            # Serialize outfit
            from ..serializers import SharedOutfitSerializer
            serializer = SharedOutfitSerializer(outfit, context={'request': request})

            return Response({
                'success': True,
                'data': serializer.data,
                'meta': {
                    'share_token': share_token,
                    'share_url': request.build_absolute_uri(),
                    'view_count': outfit.view_count,
                    'like_count': outfit.like_count
                },
                'message': 'Shared outfit retrieved successfully'
            })

        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Shared outfit not found or not public'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response({
                'error': f'Internal server error: {str(e)}',
                'message': 'Failed to retrieve shared outfit'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        return ip


class ShareOutfitView(APIView):
    """
    Manage outfit sharing settings
    """
    permission_classes = [AllowAny]

    def post(self, request, outfit_id):
        """
        Update outfit sharing settings
        """
        # Check outfit ownership
        try:
            if request.user.is_authenticated:
                outfit = Outfit.objects.get(id=outfit_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    # Create session if it doesn't exist
                    request.session.create()
                    session_key = request.session.session_key
                outfit = Outfit.objects.get(id=outfit_id, session_key=session_key)
        except Outfit.DoesNotExist:
            return Response(
                {'error': 'Outfit not found or access denied'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Update sharing settings
        is_public = request.data.get('is_public', False)
        outfit.is_public = is_public

        # Generate image if not exists and outfit is being made public
        if is_public and not outfit.generated_image:
            from ..services import outfit_image_generator
            outfit_image_generator.generate_outfit_image(outfit)

        outfit.save(update_fields=['is_public', 'generated_image'])

        # Build share URL
        share_url = request.build_absolute_uri(outfit.get_share_url()) if is_public else None

        return Response({
            'success': True,
            'data': {
                'outfit_id': outfit.id,
                'share_token': outfit.share_token,
                'is_public': outfit.is_public,
                'share_url': share_url,
                'generated_image': request.build_absolute_uri(outfit.generated_image.url) if outfit.generated_image else None
            },
            'message': f'Outfit sharing {"enabled" if is_public else "disabled"} successfully'
        })

class LikeOutfitView(APIView):
    def post(self, request, outfit_id):
        return Response({'message': 'Like outfit - will be implemented in Phase 5'}, status=status.HTTP_501_NOT_IMPLEMENTED)

class UnlikeOutfitView(APIView):
    def delete(self, request, outfit_id):
        return Response({'message': 'Unlike outfit - will be implemented in Phase 5'}, status=status.HTTP_501_NOT_IMPLEMENTED)

class FeaturedOutfitsView(APIView):
    def get(self, request):
        return Response({'message': 'Featured outfits - will be implemented in Phase 5'}, status=status.HTTP_501_NOT_IMPLEMENTED)

class TrendingOutfitsView(APIView):
    def get(self, request):
        return Response({'message': 'Trending outfits - will be implemented in Phase 5'}, status=status.HTTP_501_NOT_IMPLEMENTED)

class AddOutfitToCartView(APIView):
    def post(self, request, outfit_id):
        return Response({'message': 'Add outfit to cart - will be implemented in Phase 5'}, status=status.HTTP_501_NOT_IMPLEMENTED)
