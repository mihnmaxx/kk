"""
Gift Box Recommendation Service

This service provides various recommendation algorithms for gift boxes and products.
"""

from django.db.models import Count, Q, Avg, F
from django.utils import timezone
from datetime import timedelta
import random
from typing import List, Dict, Optional, Tuple

from ..models import (
    GiftBoxTemplate, 
    ProductView, 
    UserPreference, 
    TemplateSimilarity,
    ProductBundle,
    RecommendationLog
)


class RecommendationService:
    """Main recommendation service with multiple algorithms."""
    
    def __init__(self, user=None, session_key=None):
        self.user = user
        self.session_key = session_key
    
    def get_popular_templates(self, limit: int = 6, **filters) -> List[GiftBoxTemplate]:
        """Get popular templates based on views and purchases."""
        queryset = GiftBoxTemplate.objects.filter(is_active=True)
        
        # Apply filters
        if filters.get('age_group'):
            queryset = queryset.filter(age_group=filters['age_group'])
        if filters.get('template_type'):
            queryset = queryset.filter(template_type=filters['template_type'])
        if filters.get('budget_min'):
            try:
                budget_min = float(filters['budget_min'])
                queryset = queryset.filter(base_price__gte=budget_min)
            except (ValueError, TypeError):
                pass
        if filters.get('budget_max'):
            try:
                budget_max = float(filters['budget_max'])
                queryset = queryset.filter(base_price__lte=budget_max)
            except (ValueError, TypeError):
                pass
        
        # Annotate with popularity metrics
        queryset = queryset.annotate(
            view_count=Count('views', distinct=True),
            gift_box_count=Count('gift_boxes', distinct=True)
        ).annotate(
            popularity_score=F('view_count') + F('gift_box_count') * 3
        )
        
        # Order by popularity and featured status
        return queryset.order_by('-is_featured', '-popularity_score', '-created_at')[:limit]
    
    def get_similar_templates(self, template_id: int, limit: int = 6) -> List[GiftBoxTemplate]:
        """Get templates similar to the given template."""
        try:
            base_template = GiftBoxTemplate.objects.get(id=template_id, is_active=True)
        except GiftBoxTemplate.DoesNotExist:
            return []
        
        # Try to get pre-computed similarities
        similarities = TemplateSimilarity.objects.filter(
            template_a=base_template
        ).select_related('template_b').order_by('-similarity_score')[:limit]
        
        if similarities:
            return [sim.template_b for sim in similarities]
        
        # Fallback: content-based similarity
        return self._get_content_based_similar_templates(base_template, limit)
    
    def _get_content_based_similar_templates(self, base_template: GiftBoxTemplate, limit: int) -> List[GiftBoxTemplate]:
        """Get similar templates based on content attributes."""
        similar_templates = GiftBoxTemplate.objects.filter(
            is_active=True
        ).exclude(id=base_template.id)
        
        # Same age group gets higher priority
        same_age_group = similar_templates.filter(age_group=base_template.age_group)
        
        # Same template type
        same_type = similar_templates.filter(template_type=base_template.template_type)
        
        # Similar price range (±30%)
        price_min = base_template.base_price * 0.7
        price_max = base_template.base_price * 1.3
        similar_price = similar_templates.filter(
            base_price__gte=price_min,
            base_price__lte=price_max
        )
        
        # Combine and prioritize
        results = []
        
        # First: same age group and type
        results.extend(same_age_group.filter(template_type=base_template.template_type)[:2])
        
        # Second: same age group, different type
        results.extend(same_age_group.exclude(template_type=base_template.template_type)[:2])
        
        # Third: same type, different age group
        results.extend(same_type.exclude(age_group=base_template.age_group)[:1])
        
        # Fourth: similar price range
        existing_ids = [t.id for t in results]
        results.extend(similar_price.exclude(id__in=existing_ids)[:1])
        
        return results[:limit]
    
    def get_personalized_recommendations(self, limit: int = 6) -> List[GiftBoxTemplate]:
        """Get personalized recommendations based on user behavior."""
        if not self.user:
            return self.get_popular_templates(limit=limit)
        
        try:
            preferences = self.user.gift_preferences
        except UserPreference.DoesNotExist:
            return self.get_popular_templates(limit=limit)
        
        # Get user's viewing history
        recent_views = ProductView.objects.filter(
            user=self.user,
            template__isnull=False,
            viewed_at__gte=timezone.now() - timedelta(days=30)
        ).values_list('template_id', flat=True).distinct()
        
        # Build personalized query
        queryset = GiftBoxTemplate.objects.filter(is_active=True)
        
        # Apply user preferences
        if preferences.preferred_age_groups:
            queryset = queryset.filter(age_group__in=preferences.preferred_age_groups)
        
        if preferences.preferred_occasions:
            queryset = queryset.filter(template_type__in=preferences.preferred_occasions)
        
        if preferences.min_budget and preferences.max_budget:
            queryset = queryset.filter(
                base_price__gte=preferences.min_budget,
                base_price__lte=preferences.max_budget
            )
        
        # Exclude recently viewed
        if recent_views:
            queryset = queryset.exclude(id__in=recent_views)
        
        # Order by relevance
        queryset = queryset.annotate(
            view_count=Count('views', distinct=True)
        ).order_by('-is_featured', '-view_count', '?')
        
        return list(queryset[:limit])
    
    def get_bundle_recommendations(self, age_group: str = None, occasion: str = None, limit: int = 6) -> List[ProductBundle]:
        """Get product bundle recommendations."""
        queryset = ProductBundle.objects.filter(is_active=True)
        
        if age_group:
            queryset = queryset.filter(age_group=age_group)
        if occasion:
            queryset = queryset.filter(occasion=occasion)
        
        return queryset.order_by('-is_featured', '-purchase_count', '-view_count')[:limit]
    
    def get_item_recommendations_for_giftbox(self, giftbox_id: str, limit: int = 8) -> List[Dict]:
        """Get product recommendations for a specific gift box."""
        from ..models import GiftBox
        
        try:
            giftbox = GiftBox.objects.get(id=giftbox_id)
        except GiftBox.DoesNotExist:
            return []
        
        template = giftbox.template
        existing_product_ids = list(giftbox.items.values_list('product_id', flat=True))
        
        # Get products from similar templates
        similar_templates = self.get_similar_templates(template.id, limit=3)
        
        recommendations = []
        
        # Products from similar templates
        for sim_template in similar_templates:
            sim_giftboxes = sim_template.gift_boxes.filter(
                status__in=['completed', 'ordered']
            ).prefetch_related('items__product')
            
            for sim_giftbox in sim_giftboxes[:2]:
                for item in sim_giftbox.items.all():
                    if item.product_id not in existing_product_ids:
                        recommendations.append({
                            'product': item.product,
                            'reason': f'Popular in {sim_template.name_vi}',
                            'confidence': 0.8
                        })
        
        # Popular products in same age group
        from products.models import Product
        popular_products = Product.objects.filter(
            is_active=True,
            age_groups__contains=[template.age_group]
        ).exclude(
            id__in=existing_product_ids
        ).annotate(
            order_count=Count('order_items')
        ).order_by('-order_count')[:limit//2]
        
        for product in popular_products:
            recommendations.append({
                'product': product,
                'reason': f'Popular for {template.age_group}',
                'confidence': 0.6
            })
        
        # Remove duplicates and limit
        seen_ids = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec['product'].id not in seen_ids:
                seen_ids.add(rec['product'].id)
                unique_recommendations.append(rec)
                if len(unique_recommendations) >= limit:
                    break
        
        return unique_recommendations
    
    def log_recommendation(self, recommendation_type: str, context: Dict, 
                          templates: List = None, products: List = None):
        """Log recommendation for analysis."""
        RecommendationLog.objects.create(
            user=self.user,
            session_key=self.session_key,
            recommendation_type=recommendation_type,
            context_data=context,
            recommended_templates=[t.id for t in templates] if templates else [],
            recommended_products=[p.id for p in products] if products else []
        )

    def track_view(self, template=None, product=None, duration=0, request=None):
        """Track user view for future recommendations."""
        view_data = {
            'user': self.user,
            'session_key': self.session_key,
            'template': template,
            'product': product,
            'view_duration': duration,
        }

        if request:
            view_data.update({
                'ip_address': self._get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')[:500]
            })

        ProductView.objects.create(**view_data)

    def _get_client_ip(self, request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SimilarityCalculator:
    """Calculate similarity scores between templates."""

    @staticmethod
    def calculate_template_similarity(template_a: GiftBoxTemplate, template_b: GiftBoxTemplate) -> float:
        """Calculate similarity score between two templates."""
        if template_a.id == template_b.id:
            return 1.0

        score = 0.0

        # Age group match (30% weight)
        if template_a.age_group == template_b.age_group:
            score += 0.3

        # Template type match (25% weight)
        if template_a.template_type == template_b.template_type:
            score += 0.25

        # Price similarity (20% weight)
        price_diff = abs(float(template_a.base_price) - float(template_b.base_price))
        max_price = max(float(template_a.base_price), float(template_b.base_price))
        if max_price > 0:
            price_similarity = 1 - (price_diff / max_price)
            score += 0.2 * max(0, price_similarity)

        # Item count similarity (15% weight)
        item_diff = abs(template_a.max_items - template_b.max_items)
        max_items = max(template_a.max_items, template_b.max_items)
        if max_items > 0:
            item_similarity = 1 - (item_diff / max_items)
            score += 0.15 * max(0, item_similarity)

        # Featured status (10% weight)
        if template_a.is_featured == template_b.is_featured:
            score += 0.1

        return min(1.0, score)

    @staticmethod
    def compute_all_similarities():
        """Compute and store all template similarities."""
        templates = list(GiftBoxTemplate.objects.filter(is_active=True))

        # Clear existing similarities
        TemplateSimilarity.objects.all().delete()

        similarities_to_create = []

        for i, template_a in enumerate(templates):
            for template_b in templates[i+1:]:
                similarity_score = SimilarityCalculator.calculate_template_similarity(
                    template_a, template_b
                )

                if similarity_score > 0.1:  # Only store meaningful similarities
                    similarities_to_create.extend([
                        TemplateSimilarity(
                            template_a=template_a,
                            template_b=template_b,
                            similarity_score=similarity_score,
                            age_group_match=(template_a.age_group == template_b.age_group),
                            occasion_match=(template_a.template_type == template_b.template_type),
                            price_similarity=1 - abs(float(template_a.base_price) - float(template_b.base_price)) / max(float(template_a.base_price), float(template_b.base_price))
                        ),
                        TemplateSimilarity(
                            template_a=template_b,
                            template_b=template_a,
                            similarity_score=similarity_score,
                            age_group_match=(template_a.age_group == template_b.age_group),
                            occasion_match=(template_a.template_type == template_b.template_type),
                            price_similarity=1 - abs(float(template_a.base_price) - float(template_b.base_price)) / max(float(template_a.base_price), float(template_b.base_price))
                        )
                    ])

        # Bulk create similarities
        TemplateSimilarity.objects.bulk_create(similarities_to_create, batch_size=1000)

        return len(similarities_to_create)
