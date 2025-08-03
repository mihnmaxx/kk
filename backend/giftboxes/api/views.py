"""
API views for giftboxes app.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q, Count, Avg
from django.shortcuts import get_object_or_404

from ..models import GiftBoxTemplate, GiftBoxVariant, GiftBox, PreviewTheme, GiftBoxShare
from .serializers import (
    GiftBoxTemplateListSerializer,
    GiftBoxTemplateDetailSerializer,
    GiftBoxVariantSerializer,
    GiftBoxListSerializer,
    GiftBoxDetailSerializer,
    CreateGiftBoxSerializer,
    UpdateGiftBoxSerializer
)


class GiftBoxTemplateViewSet(ModelViewSet):
    """ViewSet for GiftBoxTemplate model."""

    queryset = GiftBoxTemplate.objects.filter(is_active=True)
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['template_type', 'age_group', 'is_featured']
    search_fields = ['name_vi', 'name_en', 'description_vi', 'description_en']
    ordering_fields = ['sort_order', 'base_price', 'created_at']
    ordering = ['sort_order', 'name_vi']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return GiftBoxTemplateDetailSerializer
        return GiftBoxTemplateListSerializer

    def get_queryset(self):
        """Filter queryset based on query parameters."""
        queryset = super().get_queryset()

        # Filter by price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')

        if min_price:
            queryset = queryset.filter(base_price__gte=min_price)
        if max_price:
            queryset = queryset.filter(base_price__lte=max_price)

        return queryset.select_related().prefetch_related('variants')

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured gift box templates."""
        featured_templates = self.get_queryset().filter(is_featured=True)
        serializer = self.get_serializer(featured_templates, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Featured templates retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def by_age_group(self, request):
        """Get templates grouped by age group."""
        age_group = request.query_params.get('age_group')
        if not age_group:
            return Response({
                'success': False,
                'message': 'age_group parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        templates = self.get_queryset().filter(age_group=age_group)
        serializer = self.get_serializer(templates, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': f'Templates for {age_group} retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get templates grouped by type."""
        template_type = request.query_params.get('template_type')
        if not template_type:
            return Response({
                'success': False,
                'message': 'template_type parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        templates = self.get_queryset().filter(template_type=template_type)
        serializer = self.get_serializer(templates, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': f'{template_type.title()} templates retrieved successfully'
        })

    @action(detail=True, methods=['get'])
    def variants(self, request, pk=None):
        """Get variants for a specific template."""
        template = self.get_object()
        variants = template.variants.filter(is_active=True).order_by('variant_type', 'sort_order')
        serializer = GiftBoxVariantSerializer(variants, many=True, context={'request': request})
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Template variants retrieved successfully'
        })


class GiftBoxVariantViewSet(ModelViewSet):
    """ViewSet for GiftBoxVariant model."""

    queryset = GiftBoxVariant.objects.filter(is_active=True)
    serializer_class = GiftBoxVariantSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['template', 'variant_type', 'is_default']
    ordering_fields = ['sort_order', 'price']
    ordering = ['template', 'variant_type', 'sort_order']

    def get_queryset(self):
        """Filter queryset based on template."""
        queryset = super().get_queryset()
        template_id = self.request.query_params.get('template_id')

        if template_id:
            queryset = queryset.filter(template_id=template_id)

        return queryset.select_related('template')

    @action(detail=False, methods=['get'])
    def by_template_and_type(self, request):
        """Get variants by template and type."""
        template_id = request.query_params.get('template_id')
        variant_type = request.query_params.get('variant_type')

        if not template_id:
            return Response({
                'success': False,
                'message': 'template_id parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        queryset = self.get_queryset().filter(template_id=template_id)

        if variant_type:
            queryset = queryset.filter(variant_type=variant_type)

        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Variants retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def default_variants(self, request):
        """Get default variants for a template."""
        template_id = request.query_params.get('template_id')

        if not template_id:
            return Response({
                'success': False,
                'message': 'template_id parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        variants = self.get_queryset().filter(
            template_id=template_id,
            is_default=True
        ).order_by('variant_type', 'sort_order')

        serializer = self.get_serializer(variants, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Default variants retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def pricing_summary(self, request):
        """Get pricing summary for variants."""
        template_id = request.query_params.get('template_id')
        variant_ids = request.query_params.getlist('variant_ids[]')

        if not template_id:
            return Response({
                'success': False,
                'message': 'template_id parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            template = GiftBoxTemplate.objects.get(id=template_id, is_active=True)
        except GiftBoxTemplate.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Template not found'
            }, status=status.HTTP_404_NOT_FOUND)

        # Get selected variants
        variants = []
        total_variant_price = 0

        if variant_ids:
            variants = self.get_queryset().filter(
                id__in=variant_ids,
                template=template
            )
            total_variant_price = sum(variant.price for variant in variants)

        # Calculate total with base price
        total_price = template.base_price + total_variant_price

        return Response({
            'success': True,
            'data': {
                'template': {
                    'id': template.id,
                    'name': template.name_vi,
                    'base_price': str(template.base_price)
                },
                'variants': [
                    {
                        'id': variant.id,
                        'name': variant.name_vi,
                        'type': variant.variant_type,
                        'price': str(variant.price)
                    } for variant in variants
                ],
                'pricing': {
                    'base_price': str(template.base_price),
                    'variants_price': str(total_variant_price),
                    'total_price': str(total_price)
                }
            },
            'message': 'Pricing summary calculated successfully'
        })


class GiftBoxViewSet(ModelViewSet):
    """ViewSet for GiftBox model."""

    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['template', 'status']
    ordering_fields = ['created_at', 'updated_at', 'total_price']
    ordering = ['-created_at']

    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'create':
            return CreateGiftBoxSerializer
        elif self.action in ['update', 'partial_update']:
            return UpdateGiftBoxSerializer
        elif self.action == 'retrieve':
            return GiftBoxDetailSerializer
        return GiftBoxListSerializer

    def get_queryset(self):
        """Filter queryset based on user or session."""
        if self.request.user.is_authenticated:
            return GiftBox.objects.filter(user=self.request.user)
        else:
            session_key = self.request.session.session_key
            if session_key:
                return GiftBox.objects.filter(session_key=session_key)
            return GiftBox.objects.none()

    def perform_create(self, serializer):
        """Set user or session when creating gift box."""
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            # Ensure session exists
            if not self.request.session.session_key:
                self.request.session.create()
            serializer.save(session_key=self.request.session.session_key)


# Additional API views for Gift Box functionality

class FeaturedTemplatesView(APIView):
    """Get featured gift box templates."""

    def get(self, request):
        """Return featured templates."""
        templates = GiftBoxTemplate.objects.filter(
            is_active=True,
            is_featured=True
        ).order_by('sort_order')

        serializer = GiftBoxTemplateListSerializer(
            templates,
            many=True,
            context={'request': request}
        )

        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Featured templates retrieved successfully'
        })


class TemplateVariantsView(APIView):
    """Get variants for a specific template."""

    def get(self, request, template_id):
        """Return variants for the specified template."""
        try:
            template = GiftBoxTemplate.objects.get(id=template_id, is_active=True)
        except GiftBoxTemplate.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Template not found'
            }, status=status.HTTP_404_NOT_FOUND)

        variants = template.variants.filter(is_active=True).order_by('variant_type', 'sort_order')
        serializer = GiftBoxVariantSerializer(variants, many=True, context={'request': request})

        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Template variants retrieved successfully'
        })


class SharedGiftBoxView(APIView):
    """View shared gift box by token."""

    def get(self, request, share_token):
        """Return shared gift box details."""
        try:
            gift_box = GiftBox.objects.get(
                share_token=share_token,
                is_public=True,
                status__in=['completed', 'ordered']
            )
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Shared gift box not found or not public'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = GiftBoxDetailSerializer(gift_box, context={'request': request})

        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Shared gift box retrieved successfully'
        })


# Gift Box Creation and Management APIs
class CreateGiftBoxView(APIView):
    """Create a new gift box."""

    permission_classes = []  # Allow anonymous access

    def post(self, request):
        """Create a new gift box."""
        from .serializers import CreateGiftBoxSerializer

        serializer = CreateGiftBoxSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        # Ensure session exists for guest users
        if not request.user.is_authenticated:
            if not request.session.session_key:
                request.session.create()
            # Force session save
            request.session.save()

        gift_box = serializer.save()

        # Return created gift box
        from .serializers import GiftBoxDetailSerializer
        detail_serializer = GiftBoxDetailSerializer(gift_box, context={'request': request})

        return Response({
            'success': True,
            'data': detail_serializer.data,
            'message': 'Gift box created successfully'
        }, status=status.HTTP_201_CREATED)

class AddGiftBoxItemView(APIView):
    """Add item to gift box."""

    permission_classes = []  # Allow anonymous access

    def post(self, request, giftbox_id):
        """Add item to gift box."""
        try:
            # Get gift box
            if request.user.is_authenticated:
                gift_box = GiftBox.objects.get(id=giftbox_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    return Response({
                        'success': False,
                        'message': 'Session required for guest users'
                    }, status=status.HTTP_400_BAD_REQUEST)
                gift_box = GiftBox.objects.get(id=giftbox_id, session_key=session_key)

        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        # Validate input
        from .serializers import AddGiftBoxItemSerializer
        serializer = AddGiftBoxItemSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        # Check item limits
        current_items = gift_box.items.count()
        if current_items >= gift_box.template.max_items:
            return Response({
                'success': False,
                'message': f'Maximum {gift_box.template.max_items} items allowed'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Create gift box item
        from ..models import GiftBoxItem
        validated_data = serializer.validated_data

        gift_box_item = GiftBoxItem.objects.create(
            gift_box=gift_box,
            product=validated_data['product'],
            variant=validated_data.get('variant'),
            quantity=validated_data['quantity'],
            custom_message=validated_data.get('custom_message', ''),
            gift_wrap=validated_data.get('gift_wrap', False),
            gift_box_price=validated_data.get('gift_box_price')
        )

        # Recalculate pricing
        gift_box.calculate_total_price()

        # Return updated gift box
        from .serializers import GiftBoxDetailSerializer
        detail_serializer = GiftBoxDetailSerializer(gift_box, context={'request': request})

        return Response({
            'success': True,
            'data': detail_serializer.data,
            'message': 'Item added to gift box successfully'
        })


class RemoveGiftBoxItemView(APIView):
    """Remove item from gift box."""

    permission_classes = []  # Allow anonymous access

    def delete(self, request, giftbox_id):
        """Remove item from gift box."""
        item_id = request.query_params.get('item_id')
        if not item_id:
            return Response({
                'success': False,
                'message': 'item_id parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # Get gift box
            if request.user.is_authenticated:
                gift_box = GiftBox.objects.get(id=giftbox_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    return Response({
                        'success': False,
                        'message': 'Session required for guest users'
                    }, status=status.HTTP_400_BAD_REQUEST)
                gift_box = GiftBox.objects.get(id=giftbox_id, session_key=session_key)

        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        # Get and delete item
        try:
            item = gift_box.items.get(id=item_id)
            item.delete()
        except:
            return Response({
                'success': False,
                'message': 'Item not found in gift box'
            }, status=status.HTTP_404_NOT_FOUND)

        # Check minimum items
        remaining_items = gift_box.items.count()
        if remaining_items < gift_box.template.min_items:
            return Response({
                'success': False,
                'message': f'Minimum {gift_box.template.min_items} items required',
                'warning': True
            }, status=status.HTTP_200_OK)

        # Recalculate pricing
        gift_box.calculate_total_price()

        # Return updated gift box
        from .serializers import GiftBoxDetailSerializer
        detail_serializer = GiftBoxDetailSerializer(gift_box, context={'request': request})

        return Response({
            'success': True,
            'data': detail_serializer.data,
            'message': 'Item removed from gift box successfully'
        })

class UpdateGiftBoxVariantsView(APIView):
    """Update selected variants for a gift box."""

    permission_classes = [IsAuthenticatedOrReadOnly]

    def put(self, request, giftbox_id):
        """Update gift box variants."""
        try:
            # Get gift box
            if request.user.is_authenticated:
                gift_box = GiftBox.objects.get(id=giftbox_id, user=request.user)
            else:
                session_key = request.session.session_key
                if not session_key:
                    return Response({
                        'success': False,
                        'message': 'Session required for guest users'
                    }, status=status.HTTP_400_BAD_REQUEST)
                gift_box = GiftBox.objects.get(id=giftbox_id, session_key=session_key)

        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'message': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        # Validate input
        from .serializers import SelectGiftBoxVariantsSerializer
        serializer = SelectGiftBoxVariantsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        variant_ids = serializer.validated_data['variant_ids']
        variants = GiftBoxVariant.objects.filter(id__in=variant_ids, is_active=True)

        # Validate variants belong to the same template as gift box
        if variants.filter(template=gift_box.template).count() != len(variants):
            return Response({
                'success': False,
                'message': 'All variants must belong to the gift box template'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Clear existing variants and add new ones
        gift_box.selected_variants.all().delete()

        from ..models import GiftBoxSelectedVariant
        for variant in variants:
            GiftBoxSelectedVariant.objects.create(
                gift_box=gift_box,
                variant=variant
            )

        # Recalculate pricing
        gift_box.calculate_total_price()

        # Return updated gift box
        from .serializers import GiftBoxDetailSerializer
        serializer = GiftBoxDetailSerializer(gift_box, context={'request': request})

        return Response({
            'success': True,
            'data': serializer.data,
            'message': 'Gift box variants updated successfully'
        })

class CalculateGiftBoxPriceView(APIView):
    """Calculate gift box price with variants and items."""

    permission_classes = []  # Allow anonymous access for price calculation

    def post(self, request):
        """Calculate total price for gift box configuration."""
        from .serializers import GiftBoxPriceCalculationSerializer

        serializer = GiftBoxPriceCalculationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        template = serializer.validated_data['template_id']
        variants = serializer.validated_data.get('variant_ids', [])
        items = serializer.validated_data.get('items', [])

        # Calculate base price
        base_price = template.base_price

        # Calculate variant price
        variant_price = sum(variant.price for variant in variants)

        # Calculate items price
        items_price = 0
        for item in items:
            product = item['product']
            variant = item.get('variant')
            quantity = item['quantity']

            if variant:
                price = variant.sale_price or variant.price
            else:
                price = product.sale_price or product.price

            items_price += price * quantity

        # Calculate discount (placeholder for future discount system)
        discount_amount = 0

        # Calculate total
        total_price = base_price + variant_price + items_price - discount_amount

        return Response({
            'success': True,
            'data': {
                'template': {
                    'id': template.id,
                    'name': template.name_vi,
                    'base_price': str(base_price)
                },
                'pricing': {
                    'base_price': str(base_price),
                    'variant_price': str(variant_price),
                    'items_price': str(items_price),
                    'discount_amount': str(discount_amount),
                    'total_price': str(total_price)
                },
                'variants': [
                    {
                        'id': variant.id,
                        'name': variant.name_vi,
                        'type': variant.variant_type,
                        'price': str(variant.price)
                    } for variant in variants
                ],
                'items_count': len(items),
                'estimated_savings': str(max(0, items_price * 0.1))  # 10% estimated savings
            },
            'message': 'Price calculated successfully'
        })


class AdvancedPriceCalculationView(APIView):
    """Advanced gift box price calculator with discounts and rules."""

    permission_classes = []  # Allow anonymous access

    def post(self, request):
        """Calculate total price for gift box configuration with advanced features."""
        from .serializers import AdvancedPriceCalculationSerializer
        from ..models import PricingRule

        serializer = AdvancedPriceCalculationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        template = serializer.validated_data['template_id']
        variants = serializer.validated_data.get('variant_ids', [])
        items = serializer.validated_data.get('items', [])
        discount_code = serializer.validated_data.get('discount_code')
        user_tier = serializer.validated_data.get('user_tier', 'bronze')

        # Calculate base price
        base_price = template.base_price

        # Calculate variant price
        variant_price = sum(variant.price for variant in variants)

        # Calculate items price
        items_price = 0
        total_quantity = 0
        item_categories = []

        for item in items:
            product = item['product']
            variant = item.get('variant')
            quantity = item['quantity']

            if variant:
                price = variant.sale_price or variant.price
            else:
                price = product.sale_price or product.price

            items_price += price * quantity
            total_quantity += quantity

            # Collect categories for combo discounts
            if hasattr(product, 'category') and product.category:
                item_categories.append(product.category.slug)

        # Subtotal before discounts
        subtotal = base_price + variant_price + items_price

        # Apply pricing rules
        context = {
            'total_quantity': total_quantity,
            'item_categories': list(set(item_categories)),
            'user_tier': user_tier,
            'template': template,
            'subtotal': subtotal
        }

        rule_discounts = []
        total_rule_discount = 0

        # Get applicable pricing rules
        pricing_rules = PricingRule.objects.filter(is_active=True).order_by('-priority')
        for rule in pricing_rules:
            if rule.applies_to(context):
                rule_discount = rule.calculate_discount(subtotal)
                if rule_discount > 0:
                    rule_discounts.append({
                        'rule_name': rule.name,
                        'rule_type': rule.rule_type,
                        'discount_amount': str(rule_discount)
                    })
                    total_rule_discount += rule_discount
                    # Apply only the first matching rule for now
                    break

        # Apply discount code
        discount_code_discount = 0
        discount_code_info = None

        if discount_code:
            # Check if discount code can be applied to template
            if discount_code.can_apply_to_template(template):
                discount_code_discount = discount_code.calculate_discount(subtotal)
                discount_code_info = {
                    'code': discount_code.code,
                    'name': discount_code.name,
                    'discount_type': discount_code.discount_type,
                    'discount_amount': str(discount_code_discount)
                }

        # Calculate total discount (don't stack rule and code discounts, take the better one)
        total_discount = max(total_rule_discount, discount_code_discount)
        applied_discount_type = 'rule' if total_rule_discount > discount_code_discount else 'code'

        # Calculate shipping (placeholder)
        shipping_cost = 30000  # 30,000đ standard shipping

        # Calculate final total
        total_price = subtotal - total_discount + shipping_cost

        return Response({
            'success': True,
            'data': {
                'template': {
                    'id': template.id,
                    'name': template.name_vi,
                    'base_price': str(base_price)
                },
                'pricing': {
                    'base_price': str(base_price),
                    'variant_price': str(variant_price),
                    'items_price': str(items_price),
                    'subtotal': str(subtotal),
                    'discount_amount': str(total_discount),
                    'shipping_cost': str(shipping_cost),
                    'total_price': str(total_price)
                },
                'discounts': {
                    'applied_discount_type': applied_discount_type,
                    'rule_discounts': rule_discounts,
                    'discount_code': discount_code_info,
                    'total_savings': str(total_discount)
                },
                'variants': [
                    {
                        'id': variant.id,
                        'name': variant.name_vi,
                        'type': variant.variant_type,
                        'price': str(variant.price)
                    } for variant in variants
                ],
                'items_summary': {
                    'items_count': len(items),
                    'total_quantity': total_quantity,
                    'categories': list(set(item_categories))
                },
                'context': {
                    'user_tier': user_tier,
                    'eligible_for_bulk_discount': total_quantity >= 5,
                    'estimated_delivery': '2-3 ngày làm việc'
                }
            },
            'message': 'Advanced price calculated successfully'
        })


class RecommendationViewSet(viewsets.ViewSet):
    """ViewSet for gift box recommendations."""

    permission_classes = []  # Allow anonymous access

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.recommendation_service = None

    def get_recommendation_service(self, request):
        """Get recommendation service instance."""
        if not self.recommendation_service:
            from ..services.recommendation_service import RecommendationService
            user = request.user if request.user.is_authenticated else None
            session_key = request.session.session_key
            self.recommendation_service = RecommendationService(user=user, session_key=session_key)
        return self.recommendation_service

    def list(self, request):
        """Get general template recommendations."""
        from .serializers import RecommendationRequestSerializer, TemplateRecommendationSerializer

        serializer = RecommendationRequestSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        service = self.get_recommendation_service(request)

        # Get popular templates with filters
        filters = {k: v for k, v in serializer.validated_data.items()
                  if k not in ['exclude_ids', 'limit']}

        templates = service.get_popular_templates(
            limit=serializer.validated_data['limit'],
            **filters
        )

        # Exclude specified IDs
        exclude_ids = serializer.validated_data.get('exclude_ids', [])
        if exclude_ids:
            templates = [t for t in templates if t.id not in exclude_ids]

        # Add recommendation metadata
        for template in templates:
            template.recommendation_reason = "Popular choice"
            template.confidence_score = 0.8

        # Log recommendation
        service.log_recommendation(
            recommendation_type='popular',
            context=serializer.validated_data,
            templates=templates
        )

        return Response({
            'success': True,
            'data': {
                'templates': TemplateRecommendationSerializer(templates, many=True).data,
                'recommendation_type': 'popular',
                'context': serializer.validated_data,
                'total_count': len(templates)
            },
            'message': 'Popular recommendations retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def personalized(self, request):
        """Get personalized recommendations."""
        from .serializers import RecommendationRequestSerializer, TemplateRecommendationSerializer

        serializer = RecommendationRequestSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        service = self.get_recommendation_service(request)

        templates = service.get_personalized_recommendations(
            limit=serializer.validated_data['limit']
        )

        # Add recommendation metadata
        for template in templates:
            template.recommendation_reason = "Personalized for you"
            template.confidence_score = 0.9

        # Log recommendation
        service.log_recommendation(
            recommendation_type='personalized',
            context=serializer.validated_data,
            templates=templates
        )

        return Response({
            'success': True,
            'data': {
                'templates': TemplateRecommendationSerializer(templates, many=True).data,
                'recommendation_type': 'personalized',
                'context': serializer.validated_data,
                'total_count': len(templates),
                'personalization_score': 0.9 if request.user.is_authenticated else 0.3
            },
            'message': 'Personalized recommendations retrieved successfully'
        })

    @action(detail=True, methods=['get'])
    def similar(self, request, pk=None):
        """Get templates similar to the specified template."""
        from .serializers import TemplateRecommendationSerializer

        try:
            template_id = int(pk)
        except (ValueError, TypeError):
            return Response({
                'success': False,
                'error': 'Invalid template ID'
            }, status=status.HTTP_400_BAD_REQUEST)

        service = self.get_recommendation_service(request)

        limit = int(request.query_params.get('limit', 6))
        templates = service.get_similar_templates(template_id, limit=limit)

        # Add recommendation metadata
        for template in templates:
            template.recommendation_reason = "Similar to your selection"
            template.confidence_score = 0.85

        # Log recommendation
        service.log_recommendation(
            recommendation_type='similar',
            context={'base_template_id': template_id, 'limit': limit},
            templates=templates
        )

        return Response({
            'success': True,
            'data': {
                'templates': TemplateRecommendationSerializer(templates, many=True).data,
                'recommendation_type': 'similar',
                'context': {'base_template_id': template_id},
                'total_count': len(templates)
            },
            'message': 'Similar templates retrieved successfully'
        })

    @action(detail=False, methods=['get'])
    def bundles(self, request):
        """Get product bundle recommendations."""
        from .serializers import BundleRecommendationSerializer

        age_group = request.query_params.get('age_group')
        occasion = request.query_params.get('occasion')
        limit = int(request.query_params.get('limit', 6))

        service = self.get_recommendation_service(request)
        bundles = service.get_bundle_recommendations(
            age_group=age_group,
            occasion=occasion,
            limit=limit
        )

        # Log recommendation
        service.log_recommendation(
            recommendation_type='bundle',
            context={'age_group': age_group, 'occasion': occasion, 'limit': limit},
            products=[p for bundle in bundles for p in bundle.products.all()]
        )

        return Response({
            'success': True,
            'data': {
                'bundles': BundleRecommendationSerializer(bundles, many=True).data,
                'recommendation_type': 'bundle',
                'context': {'age_group': age_group, 'occasion': occasion},
                'total_count': len(bundles)
            },
            'message': 'Bundle recommendations retrieved successfully'
        })


class GiftBoxItemRecommendationView(APIView):
    """Get item recommendations for a specific gift box."""

    permission_classes = []  # Allow anonymous access

    def get(self, request, giftbox_id):
        """Get product recommendations for adding to gift box."""
        from .serializers import ProductRecommendationSerializer
        from ..services.recommendation_service import RecommendationService

        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key
        service = RecommendationService(user=user, session_key=session_key)

        limit = int(request.query_params.get('limit', 8))
        recommendations = service.get_item_recommendations_for_giftbox(
            giftbox_id=giftbox_id,
            limit=limit
        )

        # Log recommendation
        service.log_recommendation(
            recommendation_type='item_recommendations',
            context={'giftbox_id': giftbox_id, 'limit': limit},
            products=[rec['product'] for rec in recommendations]
        )

        return Response({
            'success': True,
            'data': {
                'recommendations': ProductRecommendationSerializer(recommendations, many=True).data,
                'recommendation_type': 'item_recommendations',
                'context': {'giftbox_id': giftbox_id},
                'total_count': len(recommendations)
            },
            'message': 'Item recommendations retrieved successfully'
        })


class TrackViewView(APIView):
    """Track user views for recommendation system."""

    permission_classes = []  # Allow anonymous access

    def post(self, request):
        """Track a view event."""
        from ..services.recommendation_service import RecommendationService

        template_id = request.data.get('template_id')
        product_id = request.data.get('product_id')
        duration = request.data.get('duration', 0)

        if not template_id and not product_id:
            return Response({
                'success': False,
                'error': 'Either template_id or product_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        user = request.user if request.user.is_authenticated else None
        session_key = request.session.session_key
        service = RecommendationService(user=user, session_key=session_key)

        template = None
        product = None

        if template_id:
            try:
                template = GiftBoxTemplate.objects.get(id=template_id, is_active=True)
            except GiftBoxTemplate.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Template not found'
                }, status=status.HTTP_404_NOT_FOUND)

        if product_id:
            try:
                from products.models import Product
                product = Product.objects.get(id=product_id, is_active=True)
            except Product.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Product not found'
                }, status=status.HTTP_404_NOT_FOUND)

        service.track_view(
            template=template,
            product=product,
            duration=duration,
            request=request
        )

        return Response({
            'success': True,
            'message': 'View tracked successfully'
        })


class GiftBoxPreviewView(APIView):
    """Generate gift box preview."""

    permission_classes = []  # Allow anonymous access

    def get(self, request, giftbox_id):
        """Get gift box preview data."""
        from .serializers import PreviewRequestSerializer
        from ..services.preview_service import PreviewService

        try:
            gift_box = GiftBox.objects.select_related('template').prefetch_related(
                'items__product', 'selected_variants__variant'
            ).get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = PreviewRequestSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        theme = None
        if serializer.validated_data.get('theme_id'):
            try:
                theme = PreviewTheme.objects.get(
                    id=serializer.validated_data['theme_id'],
                    is_active=True
                )
            except PreviewTheme.DoesNotExist:
                pass

        service = PreviewService()
        preview_data = service.generate_preview_data(gift_box, theme)

        return Response({
            'success': True,
            'data': preview_data,
            'message': 'Preview generated successfully'
        })


class GiftBoxPreviewImageView(APIView):
    """Generate gift box preview image."""

    permission_classes = []  # Allow anonymous access

    def get(self, request, giftbox_id):
        """Generate and return preview image."""
        from .serializers import PreviewRequestSerializer
        from ..services.preview_service import PreviewService
        from django.http import HttpResponse

        try:
            gift_box = GiftBox.objects.select_related('template').prefetch_related(
                'items__product', 'selected_variants__variant'
            ).get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = PreviewRequestSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        theme = None
        if serializer.validated_data.get('theme_id'):
            try:
                theme = PreviewTheme.objects.get(
                    id=serializer.validated_data['theme_id'],
                    is_active=True
                )
            except PreviewTheme.DoesNotExist:
                pass

        service = PreviewService()
        image_data = service.generate_preview_image(
            gift_box,
            theme,
            width=serializer.validated_data['width'],
            height=serializer.validated_data['height']
        )

        content_type = 'image/png' if serializer.validated_data['format'] == 'png' else 'image/jpeg'

        response = HttpResponse(image_data, content_type=content_type)
        response['Content-Disposition'] = f'inline; filename="giftbox-{giftbox_id}-preview.{serializer.validated_data["format"]}"'
        return response


class GiftBoxShareView(APIView):
    """Create and manage gift box shares."""

    permission_classes = []  # Allow anonymous access

    def post(self, request, giftbox_id):
        """Create a new share for gift box."""
        from .serializers import CreateShareSerializer, GiftBoxShareSerializer
        from ..services.sharing_service import SharingService

        try:
            gift_box = GiftBox.objects.get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = CreateShareSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        service = SharingService()
        user = request.user if request.user.is_authenticated else None

        share = service.create_share(gift_box, user=user, **serializer.validated_data)

        response_serializer = GiftBoxShareSerializer(share, context={'request': request})

        return Response({
            'success': True,
            'data': response_serializer.data,
            'message': 'Share created successfully'
        }, status=status.HTTP_201_CREATED)


class SharedGiftBoxView(APIView):
    """Access shared gift boxes."""

    permission_classes = []  # Allow anonymous access

    def get(self, request, share_token):
        """Get shared gift box by token."""
        from ..services.sharing_service import SharingService

        service = SharingService()
        share = service.get_share_by_token(share_token)

        if not share:
            return Response({
                'success': False,
                'error': 'Share not found or expired'
            }, status=status.HTTP_404_NOT_FOUND)

        user = request.user if request.user.is_authenticated else None
        success, message, share_data = service.access_share(
            share,
            user=user,
            request=request
        )

        if not success:
            return Response({
                'success': False,
                'error': message
            }, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'success': True,
            'data': share_data,
            'message': message
        })

    def post(self, request, share_token):
        """Access password-protected share."""
        from .serializers import AccessShareSerializer
        from ..services.sharing_service import SharingService

        serializer = AccessShareSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        service = SharingService()
        share = service.get_share_by_token(share_token)

        if not share:
            return Response({
                'success': False,
                'error': 'Share not found or expired'
            }, status=status.HTTP_404_NOT_FOUND)

        user = request.user if request.user.is_authenticated else None
        password = serializer.validated_data.get('password')

        success, message, share_data = service.access_share(
            share,
            password=password,
            user=user,
            request=request
        )

        if not success:
            return Response({
                'success': False,
                'error': message
            }, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'success': True,
            'data': share_data,
            'message': message
        })


class GiftBoxQRCodeView(APIView):
    """Generate QR code for gift box sharing."""

    permission_classes = []  # Allow anonymous access

    def get(self, request, giftbox_id):
        """Generate QR code for gift box share URL."""
        from ..services.preview_service import PreviewService
        from django.http import HttpResponse

        try:
            gift_box = GiftBox.objects.get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        # Get or create a public share
        share = gift_box.shares.filter(share_type='public', is_active=True).first()
        if not share:
            from ..services.sharing_service import SharingService
            service = SharingService()
            user = request.user if request.user.is_authenticated else None
            share = service.create_share(gift_box, user=user, share_type='public')

        share_url = share.get_share_url(request)
        size = int(request.query_params.get('size', 200))

        service = PreviewService()
        qr_image_data = service.generate_qr_code(share_url, size=size)

        response = HttpResponse(qr_image_data, content_type='image/png')
        response['Content-Disposition'] = f'inline; filename="giftbox-{giftbox_id}-qr.png"'
        return response


class ShareEmailView(APIView):
    """Share gift box via email."""

    permission_classes = []  # Allow anonymous access

    def post(self, request, giftbox_id):
        """Send gift box share via email."""
        from .serializers import ShareEmailSerializer
        from ..services.sharing_service import SharingService

        try:
            gift_box = GiftBox.objects.get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Gift box not found'
            }, status=status.HTTP_404_NOT_FOUND)

        serializer = ShareEmailSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        # Get or create a public share
        share = gift_box.shares.filter(share_type='public', is_active=True).first()
        if not share:
            service = SharingService()
            user = request.user if request.user.is_authenticated else None
            share = service.create_share(gift_box, user=user, share_type='public')

        service = SharingService()
        success = service.send_share_email(
            share,
            recipient_email=serializer.validated_data['recipient_email'],
            sender_name=serializer.validated_data.get('sender_name'),
            custom_message=serializer.validated_data.get('custom_message')
        )

        if success:
            return Response({
                'success': True,
                'message': 'Email sent successfully'
            })
        else:
            return Response({
                'success': False,
                'error': 'Failed to send email'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PreviewThemeListView(APIView):
    """List available preview themes."""

    permission_classes = []  # Allow anonymous access

    def get(self, request):
        """Get list of available preview themes."""
        from .serializers import PreviewThemeSerializer

        themes = PreviewTheme.objects.filter(is_active=True).order_by('sort_order', 'name_vi')

        # Filter premium themes for non-premium users
        if not request.user.is_authenticated or not getattr(request.user, 'is_premium', False):
            themes = themes.filter(is_premium=False)

        serializer = PreviewThemeSerializer(themes, many=True)

        return Response({
            'success': True,
            'data': {
                'themes': serializer.data,
                'total_count': themes.count()
            },
            'message': 'Themes retrieved successfully'
        })


