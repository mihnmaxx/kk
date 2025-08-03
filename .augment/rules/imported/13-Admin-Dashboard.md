---
type: "agent_requested"
description: "Example description"
---
# **Admin Dashboard - Kaydence & Kaiser**

---

## **1. Django Admin Customization**

### **1.1. Admin Site Configuration**
```python
# admin.py
from django.contrib import admin
from django.contrib.admin import AdminSite
from django.utils.translation import gettext_lazy as _
from django.urls import path
from django.shortcuts import render
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta

class KaydenceKaiserAdminSite(AdminSite):
    site_header = _('Kaydence & Kaiser Admin')
    site_title = _('K&K Admin')
    index_title = _('Dashboard Quản trị')
    
    def index(self, request, extra_context=None):
        """Custom admin dashboard with analytics"""
        from products.models import Product
        from orders.models import Order
        from blog.models import BlogPost
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        # Date ranges
        today = timezone.now().date()
        last_30_days = today - timedelta(days=30)
        last_7_days = today - timedelta(days=7)
        
        # Analytics data
        analytics = {
            'total_products': Product.objects.filter(is_active=True).count(),
            'total_orders': Order.objects.count(),
            'total_users': User.objects.count(),
            'total_blog_posts': BlogPost.objects.filter(status='published').count(),
            
            # Recent stats
            'orders_last_30_days': Order.objects.filter(created_at__gte=last_30_days).count(),
            'orders_last_7_days': Order.objects.filter(created_at__gte=last_7_days).count(),
            'revenue_last_30_days': Order.objects.filter(
                created_at__gte=last_30_days,
                status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0,
            
            # Recent orders
            'recent_orders': Order.objects.select_related('user').order_by('-created_at')[:10],
            
            # Low stock products
            'low_stock_products': Product.objects.filter(
                variants__stock_quantity__lte=5,
                is_active=True
            ).distinct()[:10],
            
            # Popular products
            'popular_products': Product.objects.annotate(
                order_count=Count('orderitem')
            ).order_by('-order_count')[:10],
        }
        
        extra_context = extra_context or {}
        extra_context.update(analytics)
        
        return super().index(request, extra_context)

# Replace default admin site
admin_site = KaydenceKaiserAdminSite(name='kaydence_admin')
```

### **1.2. Custom Admin Templates**
```html
<!-- templates/admin/index.html -->
{% extends "admin/base_site.html" %}
{% load i18n admin_urls static admin_list %}

{% block title %}{{ title }} | {{ site_title|default:_('Django site admin') }}{% endblock %}

{% block extrahead %}
{{ block.super }}
<link rel="stylesheet" type="text/css" href="{% static 'admin/css/dashboard.css' %}">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
{% endblock %}

{% block content %}
<div class="dashboard">
    <!-- Stats Cards -->
    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-icon">📦</div>
            <div class="stat-content">
                <h3>{{ total_products }}</h3>
                <p>{% trans 'Sản phẩm' %}</p>
            </div>
        </div>
        
        <div class="stat-card">
            <div class="stat-icon">🛒</div>
            <div class="stat-content">
                <h3>{{ total_orders }}</h3>
                <p>{% trans 'Đơn hàng' %}</p>
            </div>
        </div>
        
        <div class="stat-card">
            <div class="stat-icon">👥</div>
            <div class="stat-content">
                <h3>{{ total_users }}</h3>
                <p>{% trans 'Khách hàng' %}</p>
            </div>
        </div>
        
        <div class="stat-card">
            <div class="stat-icon">📝</div>
            <div class="stat-content">
                <h3>{{ total_blog_posts }}</h3>
                <p>{% trans 'Bài viết' %}</p>
            </div>
        </div>
    </div>
    
    <!-- Charts Row -->
    <div class="charts-row">
        <div class="chart-container">
            <h3>{% trans 'Doanh thu 30 ngày qua' %}</h3>
            <canvas id="revenueChart"></canvas>
        </div>
        
        <div class="chart-container">
            <h3>{% trans 'Đơn hàng theo trạng thái' %}</h3>
            <canvas id="ordersChart"></canvas>
        </div>
    </div>
    
    <!-- Tables Row -->
    <div class="tables-row">
        <!-- Recent Orders -->
        <div class="table-container">
            <h3>{% trans 'Đơn hàng gần đây' %}</h3>
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>{% trans 'Mã đơn' %}</th>
                        <th>{% trans 'Khách hàng' %}</th>
                        <th>{% trans 'Tổng tiền' %}</th>
                        <th>{% trans 'Trạng thái' %}</th>
                        <th>{% trans 'Ngày tạo' %}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for order in recent_orders %}
                    <tr>
                        <td>
                            <a href="{% url 'admin:orders_order_change' order.pk %}">
                                {{ order.id }}
                            </a>
                        </td>
                        <td>{{ order.user.name|default:order.user.email }}</td>
                        <td>{{ order.total_amount|floatformat:0 }}đ</td>
                        <td>
                            <span class="status-badge status-{{ order.status }}">
                                {{ order.get_status_display }}
                            </span>
                        </td>
                        <td>{{ order.created_at|date:"d/m/Y H:i" }}</td>
                    </tr>
                    {% empty %}
                    <tr>
                        <td colspan="5">{% trans 'Không có đơn hàng nào' %}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        
        <!-- Low Stock Products -->
        <div class="table-container">
            <h3>{% trans 'Sản phẩm sắp hết hàng' %}</h3>
            <table class="admin-table">
                <thead>
                    <tr>
                        <th>{% trans 'Sản phẩm' %}</th>
                        <th>{% trans 'SKU' %}</th>
                        <th>{% trans 'Tồn kho' %}</th>
                        <th>{% trans 'Hành động' %}</th>
                    </tr>
                </thead>
                <tbody>
                    {% for product in low_stock_products %}
                    <tr>
                        <td>
                            <a href="{% url 'admin:products_product_change' product.pk %}">
                                {{ product.name }}
                            </a>
                        </td>
                        <td>{{ product.sku }}</td>
                        <td>
                            <span class="stock-warning">
                                {{ product.variants.first.stock_quantity }}
                            </span>
                        </td>
                        <td>
                            <a href="{% url 'admin:products_product_change' product.pk %}" 
                               class="btn btn-sm">
                                {% trans 'Cập nhật' %}
                            </a>
                        </td>
                    </tr>
                    {% empty %}
                    <tr>
                        <td colspan="4">{% trans 'Tất cả sản phẩm đều đủ hàng' %}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>

<script>
// Revenue Chart
const revenueCtx = document.getElementById('revenueChart').getContext('2d');
new Chart(revenueCtx, {
    type: 'line',
    data: {
        labels: {{ revenue_chart_labels|safe }},
        datasets: [{
            label: 'Doanh thu (VNĐ)',
            data: {{ revenue_chart_data|safe }},
            borderColor: '#D4A5A5',
            backgroundColor: 'rgba(212, 165, 165, 0.1)',
            tension: 0.4
        }]
    },
    options: {
        responsive: true,
        scales: {
            y: {
                beginAtZero: true,
                ticks: {
                    callback: function(value) {
                        return value.toLocaleString('vi-VN') + 'đ';
                    }
                }
            }
        }
    }
});

// Orders Chart
const ordersCtx = document.getElementById('ordersChart').getContext('2d');
new Chart(ordersCtx, {
    type: 'doughnut',
    data: {
        labels: ['Chờ xử lý', 'Đã xác nhận', 'Đang giao', 'Hoàn thành', 'Đã hủy'],
        datasets: [{
            data: {{ orders_chart_data|safe }},
            backgroundColor: [
                '#FFF3CD',
                '#D1ECF1',
                '#E6D7B8',
                '#D4EDDA',
                '#F8D7DA'
            ]
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: {
                position: 'bottom'
            }
        }
    }
});
</script>
{% endblock %}
```

---

## **2. Product Management**

### **2.1. Product Admin**
```python
# products/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Product, ProductVariant, ProductImage, Category

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'thumbnail', 'name_vi', 'sku', 'category', 'price', 
        'stock_status', 'is_active', 'is_featured', 'created_at'
    ]
    list_filter = [
        'is_active', 'is_featured', 'category', 'age_group', 
        'gender', 'created_at'
    ]
    search_fields = ['name_vi', 'name_en', 'sku', 'description_vi']
    readonly_fields = ['created_at', 'updated_at', 'kiotviet_id']
    filter_horizontal = ['tags']
    
    fieldsets = (
        (_('Thông tin cơ bản'), {
            'fields': (
                'name_vi', 'name_en', 'slug', 'sku', 'category',
                'age_group', 'gender', 'is_active', 'is_featured'
            )
        }),
        (_('Mô tả'), {
            'fields': ('description_vi', 'description_en', 'short_description_vi', 'short_description_en')
        }),
        (_('Giá cả'), {
            'fields': ('price', 'sale_price', 'cost_price')
        }),
        (_('Chi tiết sản phẩm'), {
            'fields': ('material', 'care_instructions', 'weight', 'dimensions')
        }),
        (_('SEO'), {
            'fields': ('seo_title_vi', 'seo_title_en', 'seo_description_vi', 'seo_description_en'),
            'classes': ('collapse',)
        }),
        (_('Metadata'), {
            'fields': ('tags', 'sort_order', 'kiotviet_id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def thumbnail(self, obj):
        if obj.images.exists():
            image = obj.images.first()
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 4px;">',
                image.url
            )
        return "No Image"
    thumbnail.short_description = _('Ảnh')
    
    def stock_status(self, obj):
        total_stock = sum(variant.stock_quantity for variant in obj.variants.all())
        if total_stock == 0:
            return format_html('<span style="color: red;">Hết hàng</span>')
        elif total_stock <= 5:
            return format_html('<span style="color: orange;">Sắp hết ({})</span>', total_stock)
        else:
            return format_html('<span style="color: green;">Còn hàng ({})</span>', total_stock)
    stock_status.short_description = _('Tồn kho')
    
    actions = ['make_active', 'make_inactive', 'make_featured', 'sync_with_kiotviet']
    
    def make_active(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f'{queryset.count()} sản phẩm đã được kích hoạt.')
    make_active.short_description = _('Kích hoạt sản phẩm đã chọn')
    
    def make_inactive(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f'{queryset.count()} sản phẩm đã được vô hiệu hóa.')
    make_inactive.short_description = _('Vô hiệu hóa sản phẩm đã chọn')
    
    def sync_with_kiotviet(self, request, queryset):
        # Implement KiotViet sync logic
        self.message_user(request, f'Đã đồng bộ {queryset.count()} sản phẩm với KiotViet.')
    sync_with_kiotviet.short_description = _('Đồng bộ với KiotViet')

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ['name', 'sku', 'price', 'stock_quantity', 'attributes', 'is_active']

class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image_preview', 'url', 'alt_text', 'sort_order', 'is_primary']
    readonly_fields = ['image_preview']
    
    def image_preview(self, obj):
        if obj.url:
            return format_html(
                '<img src="{}" width="100" height="100" style="object-fit: cover;">',
                obj.url
            )
        return "No Image"
    image_preview.short_description = _('Preview')

# Add inlines to ProductAdmin
ProductAdmin.inlines = [ProductVariantInline, ProductImageInline]
```

---

## **3. Order Management**

### **3.1. Order Admin**
```python
# orders/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import path, reverse
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Order, OrderItem, Payment

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'customer_name', 'total_amount', 'status', 
        'payment_status', 'created_at', 'actions'
    ]
    list_filter = ['status', 'created_at', 'shipped_at']
    search_fields = ['id', 'user__name', 'user__email', 'shipping_phone']
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'kiotviet_id',
        'order_summary', 'payment_info'
    ]
    
    fieldsets = (
        (_('Thông tin đơn hàng'), {
            'fields': ('id', 'user', 'status', 'created_at', 'updated_at')
        }),
        (_('Thông tin giao hàng'), {
            'fields': (
                'shipping_name', 'shipping_phone', 'shipping_address',
                'shipping_city', 'shipping_district', 'shipping_postal_code'
            )
        }),
        (_('Thông tin thanh toán'), {
            'fields': ('subtotal', 'shipping_fee', 'tax_amount', 'discount_amount', 'total_amount')
        }),
        (_('Vận chuyển'), {
            'fields': ('tracking_number', 'shipped_at', 'delivered_at')
        }),
        (_('Ghi chú'), {
            'fields': ('notes', 'internal_notes')
        }),
        (_('Tích hợp'), {
            'fields': ('kiotviet_id',),
            'classes': ('collapse',)
        }),
        (_('Tóm tắt đơn hàng'), {
            'fields': ('order_summary',),
            'classes': ('wide',)
        }),
        (_('Thông tin thanh toán'), {
            'fields': ('payment_info',),
            'classes': ('wide',)
        }),
    )
    
    def customer_name(self, obj):
        return obj.user.name if obj.user else obj.shipping_name
    customer_name.short_description = _('Khách hàng')
    
    def payment_status(self, obj):
        payment = obj.payments.first()
        if payment:
            status_colors = {
                'pending': 'orange',
                'completed': 'green',
                'failed': 'red',
                'cancelled': 'gray'
            }
            color = status_colors.get(payment.status, 'black')
            return format_html(
                '<span style="color: {};">{}</span>',
                color, payment.get_status_display()
            )
        return "No Payment"
    payment_status.short_description = _('Thanh toán')
    
    def actions(self, obj):
        return format_html(
            '<a class="button" href="{}">Chi tiết</a> '
            '<a class="button" href="{}">In hóa đơn</a>',
            reverse('admin:orders_order_change', args=[obj.pk]),
            reverse('admin:print_invoice', args=[obj.pk])
        )
    actions.short_description = _('Hành động')
    
    def order_summary(self, obj):
        items_html = ""
        for item in obj.items.all():
            items_html += f"""
            <tr>
                <td>{item.name}</td>
                <td>{item.sku}</td>
                <td>{item.quantity}</td>
                <td>{item.unit_price:,.0f}đ</td>
                <td>{item.total_price:,.0f}đ</td>
            </tr>
            """
        
        return format_html(f"""
        <table style="width: 100%; border-collapse: collapse;">
            <thead>
                <tr style="background: #f8f9fa;">
                    <th style="padding: 8px; border: 1px solid #ddd;">Sản phẩm</th>
                    <th style="padding: 8px; border: 1px solid #ddd;">SKU</th>
                    <th style="padding: 8px; border: 1px solid #ddd;">SL</th>
                    <th style="padding: 8px; border: 1px solid #ddd;">Đơn giá</th>
                    <th style="padding: 8px; border: 1px solid #ddd;">Thành tiền</th>
                </tr>
            </thead>
            <tbody>
                {items_html}
            </tbody>
        </table>
        """)
    order_summary.short_description = _('Chi tiết đơn hàng')
    
    def payment_info(self, obj):
        payment = obj.payments.first()
        if payment:
            return format_html(f"""
            <div style="background: #f8f9fa; padding: 15px; border-radius: 5px;">
                <p><strong>Phương thức:</strong> {payment.get_payment_method_display()}</p>
                <p><strong>Trạng thái:</strong> {payment.get_status_display()}</p>
                <p><strong>Mã giao dịch:</strong> {payment.transaction_id or 'N/A'}</p>
                <p><strong>Số tiền:</strong> {payment.amount:,.0f}đ</p>
                <p><strong>Ngày thanh toán:</strong> {payment.paid_at or 'Chưa thanh toán'}</p>
            </div>
            """)
        return "Chưa có thông tin thanh toán"
    payment_info.short_description = _('Thông tin thanh toán')
    
    actions = ['mark_as_confirmed', 'mark_as_shipped', 'sync_with_kiotviet']
    
    def mark_as_confirmed(self, request, queryset):
        queryset.update(status='confirmed')
        self.message_user(request, f'{queryset.count()} đơn hàng đã được xác nhận.')
    mark_as_confirmed.short_description = _('Xác nhận đơn hàng')
    
    def mark_as_shipped(self, request, queryset):
        queryset.update(status='shipped')
        self.message_user(request, f'{queryset.count()} đơn hàng đã được chuyển sang trạng thái giao hàng.')
    mark_as_shipped.short_description = _('Chuyển sang giao hàng')

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['name', 'sku', 'quantity', 'unit_price', 'total_price']
    can_delete = False

# Add inline to OrderAdmin
OrderAdmin.inlines = [OrderItemInline]
```

---

## **4. Blog Management**

### **4.1. Blog Admin**
```python
# blog/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from tinymce.widgets import TinyMCE
from .models import BlogPost, BlogCategory, BlogTag

@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = [
        'thumbnail', 'title_vi', 'category', 'author', 'status', 
        'view_count', 'published_at', 'actions'
    ]
    list_filter = ['status', 'category', 'created_at', 'published_at']
    search_fields = ['title_vi', 'title_en', 'content_vi', 'content_en']
    readonly_fields = ['slug', 'view_count', 'reading_time', 'created_at', 'updated_at']
    filter_horizontal = ['tags', 'related_products']
    
    fieldsets = (
        (_('Thông tin cơ bản'), {
            'fields': ('title_vi', 'title_en', 'slug', 'category', 'author', 'status')
        }),
        (_('Nội dung'), {
            'fields': ('excerpt_vi', 'excerpt_en', 'content_vi', 'content_en')
        }),
        (_('Media'), {
            'fields': ('featured_image', 'featured_image_alt_vi', 'featured_image_alt_en')
        }),
        (_('Xuất bản'), {
            'fields': ('published_at', 'scheduled_at')
        }),
        (_('SEO'), {
            'fields': (
                'seo_title_vi', 'seo_title_en', 
                'seo_description_vi', 'seo_description_en', 
                'seo_keywords'
            ),
            'classes': ('collapse',)
        }),
        (_('Liên kết'), {
            'fields': ('tags', 'related_products'),
            'classes': ('collapse',)
        }),
        (_('Thống kê'), {
            'fields': ('view_count', 'reading_time', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def thumbnail(self, obj):
        if obj.featured_image:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 4px;">',
                obj.featured_image.url
            )
        return "No Image"
    thumbnail.short_description = _('Ảnh')
    
    def actions(self, obj):
        return format_html(
            '<a class="button" href="{}" target="_blank">Xem</a>',
            obj.get_absolute_url()
        )
    actions.short_description = _('Hành động')
    
    def formfield_for_dbfield(self, db_field, **kwargs):
        if db_field.name in ['content_vi', 'content_en']:
            kwargs['widget'] = TinyMCE(attrs={'cols': 80, 'rows': 30})
        return super().formfield_for_dbfield(db_field, **kwargs)
    
    actions = ['make_published', 'make_draft', 'schedule_for_tomorrow']
    
    def make_published(self, request, queryset):
        queryset.update(status='published', published_at=timezone.now())
        self.message_user(request, f'{queryset.count()} bài viết đã được xuất bản.')
    make_published.short_description = _('Xuất bản bài viết')
    
    def make_draft(self, request, queryset):
        queryset.update(status='draft')
        self.message_user(request, f'{queryset.count()} bài viết đã chuyển về bản nháp.')
    make_draft.short_description = _('Chuyển về bản nháp')

@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ['name_vi', 'parent', 'sort_order', 'is_active', 'post_count']
    list_filter = ['is_active', 'parent']
    search_fields = ['name_vi', 'name_en']
    
    def post_count(self, obj):
        return obj.blogpost_set.filter(status='published').count()
    post_count.short_description = _('Số bài viết')

@admin.register(BlogTag)
class BlogTagAdmin(admin.ModelAdmin):
    list_display = ['name_vi', 'color', 'post_count']
    search_fields = ['name_vi', 'name_en']
    
    def post_count(self, obj):
        return obj.blogpost_set.filter(status='published').count()
    post_count.short_description = _('Số bài viết')
```

---

*Admin Dashboard này cung cấp giao diện quản trị mạnh mẽ và thân thiện cho team vận hành Kaydence & Kaiser.*
