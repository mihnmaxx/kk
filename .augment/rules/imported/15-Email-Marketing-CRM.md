---
type: "agent_requested"
description: "Example description"
---
# **Email Marketing & CRM System - Kaydence & Kaiser**

---

## **1. Email Marketing Strategy**

### **1.1. Customer Lifecycle Email Series**
```
Customer Journey Email Flow:
1. Welcome Series (3 emails)
2. Product Education (2 emails)
3. First Purchase Incentive (1 email)
4. Post-Purchase Follow-up (2 emails)
5. Loyalty Program Invitation (1 email)
6. Re-engagement Campaign (3 emails)
7. Win-back Campaign (2 emails)
```

### **1.2. Email Campaign Types**
| Campaign Type | Frequency | Purpose | Target Audience |
|---------------|-----------|---------|-----------------|
| **Newsletter** | Weekly | Brand updates, new products | All subscribers |
| **Promotional** | Bi-weekly | Sales, discounts, special offers | Segmented lists |
| **Educational** | Monthly | Parenting tips, fashion guides | All subscribers |
| **Seasonal** | Quarterly | Holiday collections, seasonal trends | All subscribers |
| **Abandoned Cart** | Triggered | Recover lost sales | Cart abandoners |
| **Browse Abandonment** | Triggered | Re-engage browsers | Product viewers |
| **Post-Purchase** | Triggered | Thank you, care instructions | Recent buyers |
| **Birthday** | Triggered | Special birthday offers | Loyalty members |

---

## **2. Email Automation Workflows**

### **2.1. Welcome Series (3 emails)**
```python
# Email 1: Immediate Welcome (Trigger: Newsletter signup)
WELCOME_EMAIL_1 = {
    'trigger': 'newsletter_signup',
    'delay': '0 minutes',
    'subject_vi': 'Chào mừng đến với Kaydence & Kaiser! 🎉',
    'subject_en': 'Welcome to Kaydence & Kaiser! 🎉',
    'content': {
        'greeting': True,
        'brand_story': True,
        'first_purchase_discount': '10%',
        'social_links': True,
        'cta': 'Khám phá bộ sưu tập'
    }
}

# Email 2: Brand Story & Values (Trigger: 2 days after signup)
WELCOME_EMAIL_2 = {
    'trigger': 'welcome_email_1_sent + 2 days',
    'subject_vi': 'Câu chuyện đằng sau Kaydence & Kaiser',
    'subject_en': 'The Story Behind Kaydence & Kaiser',
    'content': {
        'founder_story': True,
        'sustainability_commitment': True,
        'quality_promise': True,
        'customer_testimonials': True,
        'cta': 'Đọc thêm về chúng tôi'
    }
}

# Email 3: Product Guide (Trigger: 5 days after signup)
WELCOME_EMAIL_3 = {
    'trigger': 'welcome_email_2_sent + 3 days',
    'subject_vi': 'Hướng dẫn chọn size và chăm sóc sản phẩm',
    'subject_en': 'Size Guide & Product Care Instructions',
    'content': {
        'size_guide': True,
        'care_instructions': True,
        'fabric_information': True,
        'styling_tips': True,
        'cta': 'Xem hướng dẫn chi tiết'
    }
}
```

### **2.2. Abandoned Cart Recovery (3 emails)**
```python
# Email 1: Gentle Reminder (1 hour after abandonment)
ABANDONED_CART_1 = {
    'trigger': 'cart_abandoned + 1 hour',
    'subject_vi': 'Bạn quên gì đó trong giỏ hàng rồi! 👶',
    'subject_en': 'You left something in your cart! 👶',
    'content': {
        'cart_items': True,
        'product_images': True,
        'continue_shopping_cta': True,
        'customer_service_info': True
    },
    'personalization': {
        'product_names': True,
        'total_amount': True,
        'customer_name': True
    }
}

# Email 2: Social Proof + Urgency (24 hours after abandonment)
ABANDONED_CART_2 = {
    'trigger': 'cart_abandoned + 24 hours',
    'condition': 'abandoned_cart_1_not_converted',
    'subject_vi': 'Sản phẩm này đang rất được yêu thích! ⭐',
    'subject_en': 'This item is very popular! ⭐',
    'content': {
        'cart_items': True,
        'customer_reviews': True,
        'stock_urgency': True,
        'free_shipping_reminder': True,
        'size_guide_link': True
    }
}

# Email 3: Discount Incentive (72 hours after abandonment)
ABANDONED_CART_3 = {
    'trigger': 'cart_abandoned + 72 hours',
    'condition': 'abandoned_cart_2_not_converted',
    'subject_vi': 'Giảm 15% cho đơn hàng của bạn! 🎁',
    'subject_en': '15% off your order! 🎁',
    'content': {
        'cart_items': True,
        'discount_code': '15%',
        'expiry_countdown': '48 hours',
        'customer_service_contact': True
    }
}
```

### **2.3. Post-Purchase Follow-up**
```python
# Email 1: Order Confirmation & Thank You
POST_PURCHASE_1 = {
    'trigger': 'order_completed',
    'delay': '0 minutes',
    'subject_vi': 'Cảm ơn bạn đã mua hàng! Đơn hàng #{{order_id}}',
    'subject_en': 'Thank you for your order! Order #{{order_id}}',
    'content': {
        'order_summary': True,
        'tracking_info': True,
        'care_instructions': True,
        'social_sharing_cta': True,
        'customer_service_info': True
    }
}

# Email 2: Delivery Confirmation & Review Request
POST_PURCHASE_2 = {
    'trigger': 'order_delivered + 3 days',
    'subject_vi': 'Bạn có hài lòng với sản phẩm không? ⭐',
    'subject_en': 'How do you like your purchase? ⭐',
    'content': {
        'delivery_confirmation': True,
        'review_request': True,
        'photo_review_incentive': True,
        'related_products': True,
        'loyalty_points_earned': True
    }
}
```

---

## **3. Customer Segmentation**

### **3.1. Demographic Segmentation**
```python
# Customer Segments
CUSTOMER_SEGMENTS = {
    'new_parents': {
        'criteria': 'first_time_buyer AND baby_products_purchased',
        'characteristics': 'Cautious, research-heavy, value safety',
        'email_frequency': 'Weekly',
        'content_focus': 'Education, safety, gentle products'
    },
    
    'experienced_parents': {
        'criteria': 'repeat_buyer AND multiple_age_groups_purchased',
        'characteristics': 'Confident, value convenience, brand loyal',
        'email_frequency': 'Bi-weekly',
        'content_focus': 'New arrivals, exclusive offers, styling tips'
    },
    
    'gift_buyers': {
        'criteria': 'gift_box_purchased OR different_shipping_address',
        'characteristics': 'Occasional buyers, value presentation',
        'email_frequency': 'Monthly + seasonal',
        'content_focus': 'Gift guides, seasonal collections, gift boxes'
    },
    
    'high_value_customers': {
        'criteria': 'total_spent > 2000000 OR loyalty_tier >= "gold"',
        'characteristics': 'Premium focused, early adopters',
        'email_frequency': 'Weekly',
        'content_focus': 'VIP previews, exclusive products, personal styling'
    },
    
    'price_sensitive': {
        'criteria': 'only_sale_purchases OR coupon_users',
        'characteristics': 'Budget conscious, deal seekers',
        'email_frequency': 'Promotional only',
        'content_focus': 'Sales, discounts, value propositions'
    }
}
```

### **3.2. Behavioral Segmentation**
```python
# Behavioral Triggers
BEHAVIORAL_SEGMENTS = {
    'browse_abandoners': {
        'trigger': 'viewed_product_not_purchased_7_days',
        'email_series': 'browse_abandonment_series',
        'content': 'Product reminders, similar products, reviews'
    },
    
    'category_enthusiasts': {
        'trigger': 'multiple_purchases_same_category',
        'email_series': 'category_focused_newsletter',
        'content': 'Category-specific content, new arrivals, styling'
    },
    
    'seasonal_shoppers': {
        'trigger': 'purchases_only_during_sales',
        'email_series': 'seasonal_promotional',
        'content': 'Early sale notifications, seasonal collections'
    },
    
    'outfit_builders': {
        'trigger': 'used_outfit_builder_feature',
        'email_series': 'styling_focused',
        'content': 'Styling tips, outfit inspiration, mix & match'
    }
}
```

---

## **4. Email Template System**

### **4.1. Template Architecture**
```html
<!-- Base Email Template -->
<!DOCTYPE html>
<html lang="{{language}}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{email_title}}</title>
    <style>
        /* Responsive email CSS */
        @media only screen and (max-width: 600px) {
            .container { width: 100% !important; }
            .content { padding: 20px !important; }
        }
    </style>
</head>
<body style="margin: 0; padding: 0; background-color: #f8f9fa;">
    <!-- Header -->
    <table class="header" width="100%" cellpadding="0" cellspacing="0">
        <tr>
            <td align="center" style="padding: 20px 0;">
                <img src="{{logo_url}}" alt="Kaydence & Kaiser" width="200">
            </td>
        </tr>
    </table>
    
    <!-- Main Content -->
    <table class="container" width="600" cellpadding="0" cellspacing="0" align="center" style="background-color: white; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
        <tr>
            <td class="content" style="padding: 40px;">
                {% block content %}{% endblock %}
            </td>
        </tr>
    </table>
    
    <!-- Footer -->
    <table class="footer" width="100%" cellpadding="0" cellspacing="0">
        <tr>
            <td align="center" style="padding: 40px 20px; color: #6c757d; font-size: 14px;">
                <p>{{company_address}}</p>
                <p>
                    <a href="{{unsubscribe_url}}" style="color: #6c757d;">Hủy đăng ký</a> | 
                    <a href="{{preferences_url}}" style="color: #6c757d;">Cài đặt email</a>
                </p>
                <div style="margin-top: 20px;">
                    <a href="{{facebook_url}}" style="margin: 0 10px;">Facebook</a>
                    <a href="{{instagram_url}}" style="margin: 0 10px;">Instagram</a>
                </div>
            </td>
        </tr>
    </table>
</body>
</html>
```

### **4.2. Dynamic Content Blocks**
```python
# Email Content Blocks
EMAIL_BLOCKS = {
    'product_grid': {
        'template': 'blocks/product_grid.html',
        'data_source': 'recommended_products',
        'max_items': 4,
        'responsive': True
    },
    
    'cart_items': {
        'template': 'blocks/cart_items.html',
        'data_source': 'abandoned_cart_items',
        'show_total': True,
        'cta_button': True
    },
    
    'customer_reviews': {
        'template': 'blocks/reviews.html',
        'data_source': 'product_reviews',
        'max_reviews': 3,
        'show_photos': True
    },
    
    'blog_articles': {
        'template': 'blocks/blog_preview.html',
        'data_source': 'latest_blog_posts',
        'max_articles': 2,
        'show_excerpt': True
    }
}
```

---

## **5. CRM Integration**

### **5.1. Customer Data Model**
```python
# CRM Customer Profile
class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Demographics
    age_group = models.CharField(max_length=20, choices=AGE_GROUPS)
    parenting_stage = models.CharField(max_length=30, choices=PARENTING_STAGES)
    household_income = models.CharField(max_length=20, choices=INCOME_RANGES)
    location_type = models.CharField(max_length=20, choices=LOCATION_TYPES)
    
    # Preferences
    preferred_brands = models.JSONField(default=list)
    size_preferences = models.JSONField(default=dict)
    color_preferences = models.JSONField(default=list)
    price_sensitivity = models.CharField(max_length=20, choices=PRICE_SENSITIVITY)
    
    # Behavior
    email_engagement_score = models.FloatField(default=0.0)
    purchase_frequency = models.CharField(max_length=20)
    average_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_purchase_date = models.DateTimeField(null=True, blank=True)
    
    # Communication
    email_subscribed = models.BooleanField(default=True)
    sms_subscribed = models.BooleanField(default=False)
    preferred_language = models.CharField(max_length=5, default='vi')
    email_frequency = models.CharField(max_length=20, default='weekly')
    
    # Lifecycle
    lifecycle_stage = models.CharField(max_length=30, choices=LIFECYCLE_STAGES)
    churn_risk_score = models.FloatField(default=0.0)
    lifetime_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

# Email Engagement Tracking
class EmailEngagement(models.Model):
    customer = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE)
    campaign = models.ForeignKey('EmailCampaign', on_delete=models.CASCADE)
    
    sent_at = models.DateTimeField()
    delivered_at = models.DateTimeField(null=True, blank=True)
    opened_at = models.DateTimeField(null=True, blank=True)
    clicked_at = models.DateTimeField(null=True, blank=True)
    unsubscribed_at = models.DateTimeField(null=True, blank=True)
    
    # Engagement metrics
    open_count = models.PositiveIntegerField(default=0)
    click_count = models.PositiveIntegerField(default=0)
    time_spent_reading = models.DurationField(null=True, blank=True)
```

### **5.2. Automated Segmentation**
```python
# Automated Customer Segmentation
class CustomerSegmentationService:
    @staticmethod
    def update_customer_segments():
        """Chạy hàng ngày để cập nhật segments"""
        
        # High-value customers
        high_value = CustomerProfile.objects.filter(
            lifetime_value__gte=2000000
        ).update(segments=['high_value'])
        
        # At-risk customers
        thirty_days_ago = timezone.now() - timedelta(days=30)
        at_risk = CustomerProfile.objects.filter(
            last_purchase_date__lt=thirty_days_ago,
            churn_risk_score__gte=0.7
        ).update(segments=['at_risk'])
        
        # New parents
        new_parents = CustomerProfile.objects.filter(
            parenting_stage='new_parent',
            user__date_joined__gte=timezone.now() - timedelta(days=90)
        ).update(segments=['new_parent'])
        
        # Loyal customers
        loyal = CustomerProfile.objects.filter(
            purchase_frequency='high',
            email_engagement_score__gte=0.8
        ).update(segments=['loyal'])
    
    @staticmethod
    def calculate_engagement_score(customer):
        """Tính điểm engagement dựa trên email behavior"""
        engagements = EmailEngagement.objects.filter(
            customer=customer,
            sent_at__gte=timezone.now() - timedelta(days=90)
        )
        
        if not engagements.exists():
            return 0.0
        
        total_sent = engagements.count()
        total_opened = engagements.filter(opened_at__isnull=False).count()
        total_clicked = engagements.filter(clicked_at__isnull=False).count()
        
        open_rate = total_opened / total_sent if total_sent > 0 else 0
        click_rate = total_clicked / total_opened if total_opened > 0 else 0
        
        # Weighted score
        engagement_score = (open_rate * 0.6) + (click_rate * 0.4)
        
        return round(engagement_score, 2)
```

---

## **6. Campaign Performance & Analytics**

### **6.1. Email Metrics Dashboard**
```python
# Email Campaign Analytics
class EmailCampaignAnalytics:
    @staticmethod
    def get_campaign_metrics(campaign_id, date_range=30):
        """Lấy metrics cho campaign"""
        campaign = EmailCampaign.objects.get(id=campaign_id)
        engagements = EmailEngagement.objects.filter(
            campaign=campaign,
            sent_at__gte=timezone.now() - timedelta(days=date_range)
        )
        
        total_sent = engagements.count()
        total_delivered = engagements.filter(delivered_at__isnull=False).count()
        total_opened = engagements.filter(opened_at__isnull=False).count()
        total_clicked = engagements.filter(clicked_at__isnull=False).count()
        total_unsubscribed = engagements.filter(unsubscribed_at__isnull=False).count()
        
        # Calculate rates
        delivery_rate = (total_delivered / total_sent * 100) if total_sent > 0 else 0
        open_rate = (total_opened / total_delivered * 100) if total_delivered > 0 else 0
        click_rate = (total_clicked / total_opened * 100) if total_opened > 0 else 0
        unsubscribe_rate = (total_unsubscribed / total_delivered * 100) if total_delivered > 0 else 0
        
        return {
            'total_sent': total_sent,
            'delivery_rate': round(delivery_rate, 2),
            'open_rate': round(open_rate, 2),
            'click_rate': round(click_rate, 2),
            'unsubscribe_rate': round(unsubscribe_rate, 2),
            'revenue_generated': calculate_campaign_revenue(campaign),
            'roi': calculate_campaign_roi(campaign)
        }
    
    @staticmethod
    def get_segment_performance():
        """So sánh performance giữa các segments"""
        segments = ['new_parent', 'experienced_parent', 'high_value', 'price_sensitive']
        performance = {}
        
        for segment in segments:
            customers = CustomerProfile.objects.filter(segments__contains=[segment])
            engagements = EmailEngagement.objects.filter(
                customer__in=customers,
                sent_at__gte=timezone.now() - timedelta(days=30)
            )
            
            performance[segment] = {
                'avg_open_rate': engagements.aggregate(
                    avg_open=Avg('open_count')
                )['avg_open'] or 0,
                'avg_click_rate': engagements.aggregate(
                    avg_click=Avg('click_count')
                )['avg_click'] or 0,
                'total_customers': customers.count()
            }
        
        return performance
```

### **6.2. A/B Testing Framework**
```python
# A/B Testing for Email Campaigns
class EmailABTest(models.Model):
    name = models.CharField(max_length=255)
    campaign = models.ForeignKey('EmailCampaign', on_delete=models.CASCADE)
    
    # Test configuration
    test_type = models.CharField(max_length=50, choices=[
        ('subject_line', 'Subject Line'),
        ('send_time', 'Send Time'),
        ('content', 'Email Content'),
        ('cta_button', 'CTA Button'),
        ('sender_name', 'Sender Name')
    ])
    
    # Variants
    variant_a = models.JSONField()  # Control
    variant_b = models.JSONField()  # Test
    
    # Test parameters
    traffic_split = models.FloatField(default=0.5)  # 50/50 split
    sample_size = models.PositiveIntegerField()
    confidence_level = models.FloatField(default=0.95)
    
    # Results
    winner = models.CharField(max_length=10, choices=[('A', 'Variant A'), ('B', 'Variant B')], null=True)
    statistical_significance = models.BooleanField(default=False)
    
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField(null=True, blank=True)
    
    def calculate_winner(self):
        """Tính toán variant thắng cuộc"""
        # Implementation of statistical significance testing
        pass
```

---

*Email Marketing & CRM System này cung cấp foundation mạnh mẽ cho customer engagement và retention của Kaydence & Kaiser.*
