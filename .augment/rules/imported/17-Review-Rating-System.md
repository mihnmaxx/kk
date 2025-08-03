---
type: "agent_requested"
description: "Example description"
---
# **Review & Rating System - Kaydence & Kaiser**

---

## **1. Review System Overview**

### **1.1. Review Strategy**
- **Authentic Reviews**: Chỉ khách hàng đã mua mới được review
- **Multi-media Reviews**: Text, photos, videos
- **Incentivized Reviews**: Tích điểm loyalty cho reviews chất lượng
- **Moderation System**: AI + manual review để đảm bảo chất lượng
- **SEO Optimization**: Rich snippets, schema markup
- **Trust Building**: Verified purchase badges, helpful votes

### **1.2. Review Collection Strategy**
```
Review Collection Timeline:
Purchase → 3 days → Delivery confirmation email with review request
         → 7 days → Follow-up review reminder (if not reviewed)
         → 14 days → Final review request with incentive
         → 30 days → Photo review campaign
```

---

## **2. Database Schema**

### **2.1. Review Models**
```python
# reviews/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

User = get_user_model()

class ProductReview(models.Model):
    """Đánh giá sản phẩm"""
    RATING_CHOICES = [(i, i) for i in range(1, 6)]
    
    # Basic info
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE, null=True, blank=True)
    
    # Review content
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    
    # Detailed ratings
    quality_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, null=True, blank=True)
    fit_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, null=True, blank=True)
    value_rating = models.PositiveSmallIntegerField(choices=RATING_CHOICES, null=True, blank=True)
    
    # Metadata
    is_verified_purchase = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=False)
    
    # Engagement
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    
    # Moderation
    moderation_status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Chờ duyệt'),
        ('approved', 'Đã duyệt'),
        ('rejected', 'Từ chối'),
        ('flagged', 'Bị báo cáo'),
    ])
    moderation_notes = models.TextField(blank=True)
    moderated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='moderated_reviews')
    moderated_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['product', 'user', 'order']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.name} - {self.product.name} ({self.rating}⭐)"
    
    @property
    def average_detailed_rating(self):
        """Tính rating trung bình từ các detailed ratings"""
        ratings = [r for r in [self.quality_rating, self.fit_rating, self.value_rating] if r]
        return sum(ratings) / len(ratings) if ratings else self.rating
    
    @property
    def helpfulness_score(self):
        """Tính điểm hữu ích"""
        total_votes = self.helpful_count + self.not_helpful_count
        if total_votes == 0:
            return 0
        return (self.helpful_count / total_votes) * 100

class ReviewMedia(models.Model):
    """Media đính kèm review (ảnh, video)"""
    MEDIA_TYPES = [
        ('image', 'Hình ảnh'),
        ('video', 'Video'),
    ]
    
    review = models.ForeignKey(ProductReview, on_delete=models.CASCADE, related_name='media')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES)
    file_url = models.URLField()
    thumbnail_url = models.URLField(blank=True)
    caption = models.CharField(max_length=255, blank=True)
    
    # Metadata
    file_size = models.PositiveIntegerField(null=True, blank=True)  # bytes
    duration = models.PositiveIntegerField(null=True, blank=True)  # seconds for video
    
    is_approved = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['sort_order', 'created_at']

class ReviewHelpfulness(models.Model):
    """Đánh giá độ hữu ích của review"""
    review = models.ForeignKey(ProductReview, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    is_helpful = models.BooleanField()  # True = helpful, False = not helpful
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['review', 'user']

class ReviewIncentive(models.Model):
    """Khuyến khích viết review"""
    INCENTIVE_TYPES = [
        ('points', 'Điểm loyalty'),
        ('discount', 'Mã giảm giá'),
        ('gift', 'Quà tặng'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey('orders.Order', on_delete=models.CASCADE)
    
    incentive_type = models.CharField(max_length=20, choices=INCENTIVE_TYPES)
    incentive_value = models.PositiveIntegerField()  # Points, discount %, etc.
    
    # Status
    is_sent = models.BooleanField(default=False)
    is_claimed = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    
    # Review completion
    review_completed = models.BooleanField(default=False)
    review = models.ForeignKey(ProductReview, on_delete=models.SET_NULL, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class ReviewTemplate(models.Model):
    """Template gợi ý cho review"""
    category = models.ForeignKey('products.Category', on_delete=models.CASCADE)
    
    title_suggestions = models.JSONField(default=list)  # List of suggested titles
    question_prompts = models.JSONField(default=list)   # List of questions to guide users
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Template for {self.category.name}"
```

---

## **3. Review Collection System**

### **3.1. Automated Review Requests**
```python
# services/review_service.py
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from datetime import timedelta
from celery import shared_task

class ReviewCollectionService:
    @staticmethod
    @shared_task
    def send_review_requests():
        """Gửi yêu cầu review tự động"""
        from orders.models import Order
        
        # Đơn hàng đã giao 3 ngày, chưa có review
        three_days_ago = timezone.now() - timedelta(days=3)
        
        orders_for_review = Order.objects.filter(
            status='delivered',
            delivered_at__date=three_days_ago.date(),
            items__product__reviews__isnull=True
        ).distinct()
        
        for order in orders_for_review:
            ReviewCollectionService.send_review_request_email(order, 'initial')
    
    @staticmethod
    def send_review_request_email(order, email_type='initial'):
        """Gửi email yêu cầu review"""
        
        # Tạo review incentive
        incentive = ReviewIncentive.objects.create(
            user=order.user,
            order=order,
            incentive_type='points',
            incentive_value=50,  # 50 loyalty points
            expires_at=timezone.now() + timedelta(days=30)
        )
        
        # Email content based on type
        email_templates = {
            'initial': {
                'subject': 'Bạn có hài lòng với đơn hàng #{order_id}? ⭐',
                'template': 'emails/review_request_initial.html'
            },
            'reminder': {
                'subject': 'Đừng quên chia sẻ trải nghiệm của bạn! 💭',
                'template': 'emails/review_request_reminder.html'
            },
            'final': {
                'subject': 'Cuối cùng! Nhận 50 điểm khi viết review 🎁',
                'template': 'emails/review_request_final.html'
            }
        }
        
        email_config = email_templates.get(email_type, email_templates['initial'])
        
        context = {
            'user': order.user,
            'order': order,
            'incentive': incentive,
            'review_url': f"https://kaydencekaiser.com/review/create/{order.id}/",
            'products': order.items.all()
        }
        
        html_content = render_to_string(email_config['template'], context)
        
        send_mail(
            subject=email_config['subject'].format(order_id=order.id),
            message='',
            from_email='noreply@kaydencekaiser.com',
            recipient_list=[order.user.email],
            html_message=html_content
        )
        
        incentive.is_sent = True
        incentive.save()
    
    @staticmethod
    def create_review_from_order(order, user, review_data):
        """Tạo review từ đơn hàng"""
        reviews_created = []
        
        for item in order.items.all():
            if item.product:
                # Check if review already exists
                existing_review = ProductReview.objects.filter(
                    product=item.product,
                    user=user,
                    order=order
                ).first()
                
                if not existing_review:
                    review = ProductReview.objects.create(
                        product=item.product,
                        user=user,
                        order=order,
                        rating=review_data.get('rating', 5),
                        title=review_data.get('title', ''),
                        content=review_data.get('content', ''),
                        quality_rating=review_data.get('quality_rating'),
                        fit_rating=review_data.get('fit_rating'),
                        value_rating=review_data.get('value_rating'),
                        is_verified_purchase=True,
                        moderation_status='pending'
                    )
                    
                    reviews_created.append(review)
        
        # Mark incentive as claimed
        incentive = ReviewIncentive.objects.filter(
            user=user,
            order=order,
            review_completed=False
        ).first()
        
        if incentive:
            incentive.review_completed = True
            incentive.is_claimed = True
            incentive.save()
            
            # Award loyalty points
            if incentive.incentive_type == 'points':
                user.profile.loyalty_points += incentive.incentive_value
                user.profile.save()
        
        return reviews_created
```

### **3.2. Review Templates & Prompts**
```python
# Review guidance system
REVIEW_TEMPLATES = {
    'baby_clothing': {
        'title_suggestions': [
            'Chất liệu mềm mại, bé rất thích!',
            'Size vừa vặn, chất lượng tốt',
            'Đáng tiền, sẽ mua thêm',
            'Thiết kế dễ thương, dễ mặc'
        ],
        'question_prompts': [
            'Chất liệu có mềm mại và an toàn cho da bé không?',
            'Size có vừa vặn như mô tả không?',
            'Bé có thích mặc không? Có khó chịu gì không?',
            'Màu sắc có giống như hình không?',
            'Có dễ giặt và bảo quản không?'
        ]
    },
    'girls_clothing': {
        'title_suggestions': [
            'Con gái mình rất thích!',
            'Chất lượng tốt, giá hợp lý',
            'Thiết kế xinh xắn, chất liệu ok',
            'Đúng như mong đợi'
        ],
        'question_prompts': [
            'Bé có thích thiết kế không?',
            'Chất liệu có thoải mái khi mặc không?',
            'Size có phù hợp với độ tuổi không?',
            'Có dễ phối đồ không?',
            'Giá cả có phù hợp với chất lượng không?'
        ]
    }
}

class ReviewTemplateService:
    @staticmethod
    def get_review_prompts(product):
        """Lấy gợi ý review cho sản phẩm"""
        category_key = ReviewTemplateService.get_category_key(product.category)
        
        template = REVIEW_TEMPLATES.get(category_key, {
            'title_suggestions': ['Sản phẩm tốt, đáng mua'],
            'question_prompts': ['Bạn có hài lòng với sản phẩm này không?']
        })
        
        return template
    
    @staticmethod
    def get_category_key(category):
        """Map category to template key"""
        if 'baby' in category.slug.lower():
            return 'baby_clothing'
        elif 'girls' in category.slug.lower():
            return 'girls_clothing'
        elif 'boys' in category.slug.lower():
            return 'boys_clothing'
        else:
            return 'general'
```

---

## **4. Review Moderation System**

### **4.1. AI-Powered Moderation**
```python
# services/review_moderation.py
import re
from textblob import TextBlob
from django.conf import settings

class ReviewModerationService:
    # Spam/fake review indicators
    SPAM_KEYWORDS = [
        'fake', 'scam', 'terrible', 'worst ever', 'amazing deal',
        'best product ever', 'life changing', 'miracle'
    ]
    
    INAPPROPRIATE_CONTENT = [
        'profanity_list',  # Add actual profanity words
        'hate_speech_patterns',
        'personal_attacks'
    ]
    
    @staticmethod
    def moderate_review(review):
        """Tự động kiểm duyệt review"""
        moderation_result = {
            'auto_approve': False,
            'requires_manual_review': False,
            'rejection_reasons': [],
            'confidence_score': 0.0
        }
        
        # Check content length
        if len(review.content.strip()) < 10:
            moderation_result['rejection_reasons'].append('Nội dung quá ngắn')
            return moderation_result
        
        # Check for spam patterns
        spam_score = ReviewModerationService.calculate_spam_score(review)
        if spam_score > 0.7:
            moderation_result['rejection_reasons'].append('Nghi ngờ spam')
            return moderation_result
        
        # Check sentiment appropriateness
        sentiment_score = ReviewModerationService.analyze_sentiment(review.content)
        
        # Check for inappropriate content
        if ReviewModerationService.contains_inappropriate_content(review.content):
            moderation_result['rejection_reasons'].append('Nội dung không phù hợp')
            return moderation_result
        
        # Check user history
        user_trust_score = ReviewModerationService.calculate_user_trust_score(review.user)
        
        # Calculate overall confidence
        confidence_factors = [
            (1 - spam_score) * 0.3,
            abs(sentiment_score) * 0.2,  # Not too extreme
            user_trust_score * 0.3,
            (1 if review.is_verified_purchase else 0.5) * 0.2
        ]
        
        moderation_result['confidence_score'] = sum(confidence_factors)
        
        # Auto-approve if high confidence
        if moderation_result['confidence_score'] > 0.8 and not moderation_result['rejection_reasons']:
            moderation_result['auto_approve'] = True
            review.moderation_status = 'approved'
            review.is_approved = True
        elif moderation_result['confidence_score'] > 0.5:
            moderation_result['requires_manual_review'] = True
            review.moderation_status = 'pending'
        else:
            review.moderation_status = 'rejected'
            
        review.save()
        return moderation_result
    
    @staticmethod
    def calculate_spam_score(review):
        """Tính điểm spam của review"""
        content = review.content.lower()
        spam_indicators = 0
        
        # Check for spam keywords
        for keyword in ReviewModerationService.SPAM_KEYWORDS:
            if keyword in content:
                spam_indicators += 1
        
        # Check for excessive punctuation
        if len(re.findall(r'[!]{3,}', content)) > 0:
            spam_indicators += 1
        
        # Check for all caps
        if len([word for word in content.split() if word.isupper()]) > 3:
            spam_indicators += 1
        
        # Check for repeated characters
        if len(re.findall(r'(.)\1{3,}', content)) > 0:
            spam_indicators += 1
        
        return min(spam_indicators / 5.0, 1.0)
    
    @staticmethod
    def analyze_sentiment(content):
        """Phân tích sentiment của review"""
        try:
            blob = TextBlob(content)
            return blob.sentiment.polarity  # -1 to 1
        except:
            return 0.0
    
    @staticmethod
    def calculate_user_trust_score(user):
        """Tính điểm tin cậy của user"""
        # Factors: account age, purchase history, previous reviews
        account_age_days = (timezone.now() - user.date_joined).days
        age_score = min(account_age_days / 365.0, 1.0)  # Max 1 year
        
        # Purchase history
        purchase_count = user.orders.filter(status='completed').count()
        purchase_score = min(purchase_count / 10.0, 1.0)  # Max 10 orders
        
        # Previous reviews quality
        previous_reviews = ProductReview.objects.filter(
            user=user,
            moderation_status='approved'
        )
        
        if previous_reviews.exists():
            avg_helpfulness = previous_reviews.aggregate(
                avg_helpful=models.Avg('helpful_count')
            )['avg_helpful'] or 0
            review_score = min(avg_helpfulness / 5.0, 1.0)
        else:
            review_score = 0.5  # Neutral for new reviewers
        
        return (age_score * 0.3 + purchase_score * 0.4 + review_score * 0.3)
```

### **4.2. Manual Moderation Interface**
```python
# admin/review_admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import ProductReview, ReviewMedia

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = [
        'product_name', 'user_name', 'rating', 'moderation_status',
        'is_verified_purchase', 'helpful_count', 'created_at', 'actions'
    ]
    
    list_filter = [
        'moderation_status', 'is_verified_purchase', 'rating',
        'created_at', 'is_featured'
    ]
    
    search_fields = [
        'product__name', 'user__name', 'user__email', 'title', 'content'
    ]
    
    readonly_fields = [
        'user', 'product', 'order', 'created_at', 'updated_at',
        'helpful_count', 'not_helpful_count', 'review_media_preview'
    ]
    
    fieldsets = (
        ('Review Information', {
            'fields': ('user', 'product', 'order', 'is_verified_purchase')
        }),
        ('Content', {
            'fields': ('rating', 'title', 'content', 'quality_rating', 'fit_rating', 'value_rating')
        }),
        ('Media', {
            'fields': ('review_media_preview',),
            'classes': ('wide',)
        }),
        ('Moderation', {
            'fields': ('moderation_status', 'moderation_notes', 'moderated_by', 'moderated_at')
        }),
        ('Engagement', {
            'fields': ('helpful_count', 'not_helpful_count', 'is_featured')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def product_name(self, obj):
        return obj.product.name
    product_name.short_description = 'Product'
    
    def user_name(self, obj):
        return obj.user.name or obj.user.email
    user_name.short_description = 'User'
    
    def actions(self, obj):
        return format_html(
            '<a class="button" href="{}">Approve</a> '
            '<a class="button" href="{}">Reject</a>',
            reverse('admin:approve_review', args=[obj.pk]),
            reverse('admin:reject_review', args=[obj.pk])
        )
    actions.short_description = 'Actions'
    
    def review_media_preview(self, obj):
        """Hiển thị media đính kèm"""
        media_html = ""
        for media in obj.media.all():
            if media.media_type == 'image':
                media_html += f'<img src="{media.file_url}" width="100" style="margin: 5px;">'
            elif media.media_type == 'video':
                media_html += f'<video width="100" controls style="margin: 5px;"><source src="{media.file_url}"></video>'
        
        return format_html(media_html) if media_html else "No media"
    review_media_preview.short_description = 'Media'
    
    actions = ['approve_reviews', 'reject_reviews', 'feature_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(
            moderation_status='approved',
            is_approved=True,
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f'{queryset.count()} reviews approved.')
    approve_reviews.short_description = 'Approve selected reviews'
    
    def reject_reviews(self, request, queryset):
        queryset.update(
            moderation_status='rejected',
            is_approved=False,
            moderated_by=request.user,
            moderated_at=timezone.now()
        )
        self.message_user(request, f'{queryset.count()} reviews rejected.')
    reject_reviews.short_description = 'Reject selected reviews'
```

---

## **5. SEO & Rich Snippets**

### **5.1. Schema Markup for Reviews**
```python
# services/review_seo.py
from django.urls import reverse

class ReviewSEOService:
    @staticmethod
    def generate_product_review_schema(product, request):
        """Tạo schema markup cho product reviews"""
        reviews = product.reviews.filter(
            is_approved=True,
            moderation_status='approved'
        )[:10]  # Top 10 reviews
        
        if not reviews.exists():
            return None
        
        # Calculate aggregate rating
        total_rating = sum(review.rating for review in reviews)
        avg_rating = total_rating / reviews.count()
        
        schema = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": product.name,
            "image": request.build_absolute_uri(product.featured_image.url) if product.featured_image else None,
            "description": product.short_description or product.description,
            "sku": product.sku,
            "brand": {
                "@type": "Brand",
                "name": "Kaydence & Kaiser"
            },
            "aggregateRating": {
                "@type": "AggregateRating",
                "ratingValue": round(avg_rating, 1),
                "reviewCount": reviews.count(),
                "bestRating": 5,
                "worstRating": 1
            },
            "review": []
        }
        
        # Add individual reviews
        for review in reviews:
            review_schema = {
                "@type": "Review",
                "reviewRating": {
                    "@type": "Rating",
                    "ratingValue": review.rating,
                    "bestRating": 5,
                    "worstRating": 1
                },
                "author": {
                    "@type": "Person",
                    "name": review.user.name or "Anonymous"
                },
                "datePublished": review.created_at.isoformat(),
                "reviewBody": review.content,
                "name": review.title
            }
            
            schema["review"].append(review_schema)
        
        return schema
    
    @staticmethod
    def generate_review_breadcrumb(product, request):
        """Tạo breadcrumb cho trang reviews"""
        return {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": 1,
                    "name": "Trang chủ",
                    "item": request.build_absolute_uri("/")
                },
                {
                    "@type": "ListItem",
                    "position": 2,
                    "name": product.category.name,
                    "item": request.build_absolute_uri(
                        reverse('products:category_detail', kwargs={'slug': product.category.slug})
                    )
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": product.name,
                    "item": request.build_absolute_uri(
                        reverse('products:product_detail', kwargs={'slug': product.slug})
                    )
                },
                {
                    "@type": "ListItem",
                    "position": 4,
                    "name": "Đánh giá",
                    "item": request.build_absolute_uri(
                        reverse('reviews:product_reviews', kwargs={'product_slug': product.slug})
                    )
                }
            ]
        }
```

---

*Review & Rating System này tạo nền tảng mạnh mẽ cho social proof và SEO, giúp tăng trust và conversion rate cho Kaydence & Kaiser.*
