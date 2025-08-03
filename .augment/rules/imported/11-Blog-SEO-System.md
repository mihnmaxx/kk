---
type: "agent_requested"
description: "Example description"
---
# **Blog & SEO System - Kaydence & Kaiser**

---

## **1. Blog System Architecture**

### **1.1. Content Management Overview**
- **Rich Text Editor**: TinyMCE với custom plugins
- **Content Scheduling**: Đăng bài theo lịch với Celery
- **Multi-language**: Hỗ trợ Tiếng Việt và Tiếng Anh
- **SEO Optimization**: Tự động và tùy chỉnh
- **Performance**: Caching, lazy loading, image optimization

### **1.2. Blog Categories Structure**
```
Blog Categories:
├── Chăm sóc bé (Baby Care)
│   ├── Dinh dưỡng (Nutrition)
│   ├── Giấc ngủ (Sleep)
│   ├── Sức khỏe (Health)
│   └── Phát triển (Development)
├── Xu hướng thời trang (Fashion Trends)
│   ├── Mùa xuân hè (Spring Summer)
│   ├── Mùa thu đông (Fall Winter)
│   ├── Phong cách (Styles)
│   └── Màu sắc (Colors)
├── Tips mua sắm (Shopping Tips)
│   ├── Chọn size (Size Guide)
│   ├── Chất liệu (Materials)
│   ├── Bảo quản (Care Instructions)
│   └── Phối đồ (Styling)
└── Câu chuyện thương hiệu (Brand Stories)
    ├── Behind the scenes
    ├── Sustainability
    ├── Community
    └── Events
```

---

## **2. Django Blog Models**

### **2.1. Blog Models**
```python
# blog/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
from django.utils.text import slugify
from tinymce.models import HTMLField
import readtime

User = get_user_model()

class BlogCategory(models.Model):
    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    sort_order = models.IntegerField(_('Thứ tự'), default=0)
    is_active = models.BooleanField(_('Kích hoạt'), default=True)
    
    # SEO fields
    seo_title_vi = models.CharField(_('SEO Title (VI)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (EN)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (VI)'), blank=True)
    seo_description_en = models.TextField(_('SEO Description (EN)'), blank=True)
    
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)
    
    class Meta:
        verbose_name = _('Danh mục blog')
        verbose_name_plural = _('Danh mục blog')
        ordering = ['sort_order', 'name_vi']
    
    def __str__(self):
        return self.name_vi
    
    @property
    def name(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi

class BlogPost(models.Model):
    STATUS_CHOICES = [
        ('draft', _('Bản nháp')),
        ('scheduled', _('Đã lên lịch')),
        ('published', _('Đã xuất bản')),
        ('archived', _('Lưu trữ')),
    ]
    
    # Basic fields
    title_vi = models.CharField(_('Tiêu đề (Tiếng Việt)'), max_length=255)
    title_en = models.CharField(_('Title (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True)
    excerpt_vi = models.TextField(_('Tóm tắt (Tiếng Việt)'), max_length=500)
    excerpt_en = models.TextField(_('Excerpt (English)'), max_length=500, blank=True)
    
    # Content
    content_vi = HTMLField(_('Nội dung (Tiếng Việt)'))
    content_en = HTMLField(_('Content (English)'), blank=True)
    
    # Media
    featured_image = models.ImageField(_('Ảnh đại diện'), upload_to='blog/featured/')
    featured_image_alt_vi = models.CharField(_('Alt text (VI)'), max_length=255, blank=True)
    featured_image_alt_en = models.CharField(_('Alt text (EN)'), max_length=255, blank=True)
    
    # Relationships
    category = models.ForeignKey(BlogCategory, on_delete=models.CASCADE, verbose_name=_('Danh mục'))
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('Tác giả'))
    tags = models.ManyToManyField('BlogTag', blank=True, verbose_name=_('Tags'))
    related_products = models.ManyToManyField('products.Product', blank=True, verbose_name=_('Sản phẩm liên quan'))
    
    # Publishing
    status = models.CharField(_('Trạng thái'), max_length=20, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(_('Ngày xuất bản'), null=True, blank=True)
    scheduled_at = models.DateTimeField(_('Lên lịch xuất bản'), null=True, blank=True)
    
    # SEO fields
    seo_title_vi = models.CharField(_('SEO Title (VI)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (EN)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (VI)'), max_length=160, blank=True)
    seo_description_en = models.TextField(_('SEO Description (EN)'), max_length=160, blank=True)
    seo_keywords = models.CharField(_('SEO Keywords'), max_length=255, blank=True)
    
    # Analytics
    view_count = models.PositiveIntegerField(_('Lượt xem'), default=0)
    reading_time = models.PositiveIntegerField(_('Thời gian đọc (phút)'), default=0)
    
    # Timestamps
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    updated_at = models.DateTimeField(_('Ngày cập nhật'), auto_now=True)
    
    class Meta:
        verbose_name = _('Bài viết')
        verbose_name_plural = _('Bài viết')
        ordering = ['-published_at', '-created_at']
    
    def __str__(self):
        return self.title_vi
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title_vi)
        
        # Calculate reading time
        content = self.content_vi
        if content:
            self.reading_time = readtime.of_html(content).minutes
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('blog:post_detail', kwargs={'slug': self.slug})
    
    @property
    def title(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.title_en:
            return self.title_en
        return self.title_vi
    
    @property
    def content(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.content_en:
            return self.content_en
        return self.content_vi

class BlogTag(models.Model):
    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=100)
    name_en = models.CharField(_('Name (English)'), max_length=100, blank=True)
    slug = models.SlugField(_('Slug'), unique=True)
    color = models.CharField(_('Màu sắc'), max_length=7, default='#3B82F6')
    
    class Meta:
        verbose_name = _('Tag')
        verbose_name_plural = _('Tags')
    
    def __str__(self):
        return self.name_vi

class BlogComment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    name = models.CharField(_('Tên'), max_length=100)
    email = models.EmailField(_('Email'))
    content = models.TextField(_('Nội dung'))
    is_approved = models.BooleanField(_('Đã duyệt'), default=False)
    created_at = models.DateTimeField(_('Ngày tạo'), auto_now_add=True)
    
    class Meta:
        verbose_name = _('Bình luận')
        verbose_name_plural = _('Bình luận')
        ordering = ['-created_at']
```

---

## **3. SEO Optimization System**

### **3.1. SEO Manager**
```python
# blog/seo.py
from django.utils.html import strip_tags
from django.utils.text import Truncator
from django.conf import settings
import re

class SEOManager:
    @staticmethod
    def generate_meta_title(post, language='vi'):
        """Generate SEO title for blog post"""
        if language == 'en' and post.seo_title_en:
            return post.seo_title_en
        elif post.seo_title_vi:
            return post.seo_title_vi
        
        # Auto generate from title
        title = post.title_en if language == 'en' and post.title_en else post.title_vi
        brand = "Kaydence & Kaiser"
        
        if len(title) + len(brand) + 3 <= 60:  # 3 for " | "
            return f"{title} | {brand}"
        else:
            return Truncator(title).chars(57) + "..."
    
    @staticmethod
    def generate_meta_description(post, language='vi'):
        """Generate SEO description for blog post"""
        if language == 'en' and post.seo_description_en:
            return post.seo_description_en
        elif post.seo_description_vi:
            return post.seo_description_vi
        
        # Auto generate from excerpt or content
        excerpt = post.excerpt_en if language == 'en' and post.excerpt_en else post.excerpt_vi
        if excerpt:
            return Truncator(excerpt).chars(160)
        
        # Fallback to content
        content = post.content_en if language == 'en' and post.content_en else post.content_vi
        clean_content = strip_tags(content)
        return Truncator(clean_content).chars(160)
    
    @staticmethod
    def generate_schema_markup(post, request):
        """Generate JSON-LD schema markup for blog post"""
        from django.urls import reverse
        
        schema = {
            "@context": "https://schema.org",
            "@type": "BlogPosting",
            "headline": post.title,
            "description": SEOManager.generate_meta_description(post),
            "image": request.build_absolute_uri(post.featured_image.url) if post.featured_image else None,
            "author": {
                "@type": "Person",
                "name": post.author.get_full_name() or post.author.username
            },
            "publisher": {
                "@type": "Organization",
                "name": "Kaydence & Kaiser",
                "logo": {
                    "@type": "ImageObject",
                    "url": request.build_absolute_uri("/static/images/logo.png")
                }
            },
            "datePublished": post.published_at.isoformat() if post.published_at else post.created_at.isoformat(),
            "dateModified": post.updated_at.isoformat(),
            "mainEntityOfPage": {
                "@type": "WebPage",
                "@id": request.build_absolute_uri(post.get_absolute_url())
            }
        }
        
        # Add breadcrumb
        breadcrumb = {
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
                    "name": "Blog",
                    "item": request.build_absolute_uri(reverse('blog:post_list'))
                },
                {
                    "@type": "ListItem",
                    "position": 3,
                    "name": post.category.name,
                    "item": request.build_absolute_uri(reverse('blog:category_detail', kwargs={'slug': post.category.slug}))
                },
                {
                    "@type": "ListItem",
                    "position": 4,
                    "name": post.title,
                    "item": request.build_absolute_uri(post.get_absolute_url())
                }
            ]
        }
        
        return [schema, breadcrumb]
```

### **3.2. SEO Middleware**
```python
# blog/middleware.py
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponse
from django.template.loader import render_to_string

class SEOMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        # Only process HTML responses
        if not response.get('Content-Type', '').startswith('text/html'):
            return response
        
        # Add canonical URL
        if hasattr(request, 'canonical_url'):
            canonical_tag = f'<link rel="canonical" href="{request.canonical_url}">'
            response.content = response.content.replace(
                b'</head>',
                f'{canonical_tag}</head>'.encode('utf-8')
            )
        
        # Add hreflang tags for multilingual content
        if hasattr(request, 'hreflang_urls'):
            hreflang_tags = ''
            for lang, url in request.hreflang_urls.items():
                hreflang_tags += f'<link rel="alternate" hreflang="{lang}" href="{url}">\n'
            
            response.content = response.content.replace(
                b'</head>',
                f'{hreflang_tags}</head>'.encode('utf-8')
            )
        
        return response
```

---

## **4. Blog Views & Templates**

### **4.1. Blog Views**
```python
# blog/views.py
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, F
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.utils import translation
from .models import BlogPost, BlogCategory
from .seo import SEOManager

@cache_page(60 * 15)  # Cache for 15 minutes
def post_list(request):
    posts = BlogPost.objects.filter(
        status='published',
        published_at__lte=timezone.now()
    ).select_related('category', 'author').prefetch_related('tags')
    
    # Filter by category
    category_slug = request.GET.get('category')
    if category_slug:
        category = get_object_or_404(BlogCategory, slug=category_slug)
        posts = posts.filter(category=category)
    
    # Search
    search_query = request.GET.get('q')
    if search_query:
        posts = posts.filter(
            Q(title_vi__icontains=search_query) |
            Q(title_en__icontains=search_query) |
            Q(content_vi__icontains=search_query) |
            Q(content_en__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(posts, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # SEO
    seo_title = "Blog - Kaydence & Kaiser"
    seo_description = "Khám phá những bài viết hữu ích về chăm sóc bé, xu hướng thời trang trẻ em và tips mua sắm từ Kaydence & Kaiser."
    
    context = {
        'page_obj': page_obj,
        'categories': BlogCategory.objects.filter(is_active=True),
        'seo_title': seo_title,
        'seo_description': seo_description,
    }
    
    return render(request, 'blog/post_list.html', context)

def post_detail(request, slug):
    post = get_object_or_404(
        BlogPost.objects.select_related('category', 'author').prefetch_related('tags', 'related_products'),
        slug=slug,
        status='published'
    )
    
    # Increment view count
    BlogPost.objects.filter(pk=post.pk).update(view_count=F('view_count') + 1)
    
    # Related posts
    related_posts = BlogPost.objects.filter(
        category=post.category,
        status='published'
    ).exclude(pk=post.pk)[:3]
    
    # SEO
    seo_title = SEOManager.generate_meta_title(post, translation.get_language())
    seo_description = SEOManager.generate_meta_description(post, translation.get_language())
    schema_markup = SEOManager.generate_schema_markup(post, request)
    
    # Set canonical URL
    request.canonical_url = request.build_absolute_uri(post.get_absolute_url())
    
    # Set hreflang URLs
    request.hreflang_urls = {
        'vi': request.build_absolute_uri(post.get_absolute_url()),
        'en': request.build_absolute_uri(f'/en{post.get_absolute_url()}'),
    }
    
    context = {
        'post': post,
        'related_posts': related_posts,
        'seo_title': seo_title,
        'seo_description': seo_description,
        'schema_markup': schema_markup,
    }
    
    return render(request, 'blog/post_detail.html', context)
```

---

## **5. Blog Templates**

### **5.1. Base Blog Template**
```html
<!-- templates/blog/base.html -->
{% load static %}
{% load i18n %}

<!DOCTYPE html>
<html lang="{{ LANGUAGE_CODE }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    
    <!-- SEO Meta Tags -->
    <title>{{ seo_title|default:"Blog - Kaydence & Kaiser" }}</title>
    <meta name="description" content="{{ seo_description|default:'Khám phá những bài viết hữu ích về chăm sóc bé và thời trang trẻ em.' }}">
    <meta name="keywords" content="{{ seo_keywords|default:'thời trang trẻ em, chăm sóc bé, kaydence kaiser' }}">
    
    <!-- Open Graph -->
    <meta property="og:title" content="{{ seo_title }}">
    <meta property="og:description" content="{{ seo_description }}">
    <meta property="og:type" content="{% block og_type %}website{% endblock %}">
    <meta property="og:url" content="{{ request.build_absolute_uri }}">
    <meta property="og:site_name" content="Kaydence & Kaiser">
    {% if featured_image %}
    <meta property="og:image" content="{{ request.build_absolute_uri }}{{ featured_image.url }}">
    {% endif %}
    
    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{{ seo_title }}">
    <meta name="twitter:description" content="{{ seo_description }}">
    {% if featured_image %}
    <meta name="twitter:image" content="{{ request.build_absolute_uri }}{{ featured_image.url }}">
    {% endif %}
    
    <!-- Favicon -->
    <link rel="icon" type="image/x-icon" href="{% static 'images/favicon.ico' %}">
    
    <!-- CSS -->
    <link href="{% static 'css/blog.css' %}" rel="stylesheet">
    
    <!-- Schema Markup -->
    {% if schema_markup %}
        {% for schema in schema_markup %}
        <script type="application/ld+json">
            {{ schema|safe }}
        </script>
        {% endfor %}
    {% endif %}
    
    {% block extra_head %}{% endblock %}
</head>
<body>
    <!-- Header -->
    {% include 'partials/header.html' %}
    
    <!-- Breadcrumb -->
    <nav class="breadcrumb" aria-label="{% trans 'Breadcrumb' %}">
        <div class="container">
            <ol class="breadcrumb-list">
                <li><a href="/">{% trans 'Trang chủ' %}</a></li>
                <li><a href="{% url 'blog:post_list' %}">{% trans 'Blog' %}</a></li>
                {% block breadcrumb %}{% endblock %}
            </ol>
        </div>
    </nav>
    
    <!-- Main Content -->
    <main class="main-content">
        {% block content %}{% endblock %}
    </main>
    
    <!-- Footer -->
    {% include 'partials/footer.html' %}
    
    <!-- JavaScript -->
    <script src="{% static 'js/blog.js' %}"></script>
    {% block extra_js %}{% endblock %}
</body>
</html>
```

### **5.2. Blog Post Detail Template**
```html
<!-- templates/blog/post_detail.html -->
{% extends 'blog/base.html' %}
{% load static %}
{% load i18n %}

{% block og_type %}article{% endblock %}

{% block breadcrumb %}
<li><a href="{% url 'blog:category_detail' post.category.slug %}">{{ post.category.name }}</a></li>
<li aria-current="page">{{ post.title }}</li>
{% endblock %}

{% block content %}
<article class="blog-post">
    <div class="container">
        <header class="post-header">
            <div class="post-meta">
                <span class="category">
                    <a href="{% url 'blog:category_detail' post.category.slug %}">
                        {{ post.category.name }}
                    </a>
                </span>
                <time datetime="{{ post.published_at|date:'c' }}">
                    {{ post.published_at|date:'d/m/Y' }}
                </time>
                <span class="reading-time">
                    {{ post.reading_time }} {% trans 'phút đọc' %}
                </span>
            </div>
            
            <h1 class="post-title">{{ post.title }}</h1>
            
            <div class="post-excerpt">
                {{ post.excerpt }}
            </div>
            
            {% if post.featured_image %}
            <div class="post-featured-image">
                <img src="{{ post.featured_image.url }}" 
                     alt="{{ post.featured_image_alt|default:post.title }}"
                     loading="lazy">
            </div>
            {% endif %}
            
            <div class="post-author">
                <span>{% trans 'Tác giả' %}: {{ post.author.get_full_name|default:post.author.username }}</span>
            </div>
        </header>
        
        <div class="post-content">
            <!-- Table of Contents -->
            <div class="table-of-contents" id="toc">
                <h3>{% trans 'Mục lục' %}</h3>
                <ul id="toc-list"></ul>
            </div>
            
            <!-- Post Content -->
            <div class="content-body">
                {{ post.content|safe }}
            </div>
            
            <!-- Tags -->
            {% if post.tags.exists %}
            <div class="post-tags">
                <h4>{% trans 'Tags' %}:</h4>
                {% for tag in post.tags.all %}
                <a href="{% url 'blog:tag_detail' tag.slug %}" 
                   class="tag" 
                   style="background-color: {{ tag.color }}20; color: {{ tag.color }};">
                    {{ tag.name }}
                </a>
                {% endfor %}
            </div>
            {% endif %}
            
            <!-- Social Sharing -->
            <div class="social-sharing">
                <h4>{% trans 'Chia sẻ bài viết' %}:</h4>
                <div class="share-buttons">
                    <a href="https://www.facebook.com/sharer/sharer.php?u={{ request.build_absolute_uri }}" 
                       target="_blank" class="share-btn facebook">
                        Facebook
                    </a>
                    <a href="https://twitter.com/intent/tweet?url={{ request.build_absolute_uri }}&text={{ post.title }}" 
                       target="_blank" class="share-btn twitter">
                        Twitter
                    </a>
                    <a href="https://www.linkedin.com/sharing/share-offsite/?url={{ request.build_absolute_uri }}" 
                       target="_blank" class="share-btn linkedin">
                        LinkedIn
                    </a>
                </div>
            </div>
        </div>
        
        <!-- Related Products -->
        {% if post.related_products.exists %}
        <section class="related-products">
            <h3>{% trans 'Sản phẩm liên quan' %}</h3>
            <div class="products-grid">
                {% for product in post.related_products.all %}
                <div class="product-card">
                    <a href="{{ product.get_absolute_url }}">
                        <img src="{{ product.featured_image.url }}" alt="{{ product.name }}">
                        <h4>{{ product.name }}</h4>
                        <p class="price">{{ product.price|floatformat:0 }}đ</p>
                    </a>
                </div>
                {% endfor %}
            </div>
        </section>
        {% endif %}
        
        <!-- Related Posts -->
        {% if related_posts %}
        <section class="related-posts">
            <h3>{% trans 'Bài viết liên quan' %}</h3>
            <div class="posts-grid">
                {% for related_post in related_posts %}
                <article class="post-card">
                    <a href="{{ related_post.get_absolute_url }}">
                        {% if related_post.featured_image %}
                        <img src="{{ related_post.featured_image.url }}" alt="{{ related_post.title }}">
                        {% endif %}
                        <div class="post-card-content">
                            <h4>{{ related_post.title }}</h4>
                            <p>{{ related_post.excerpt|truncatewords:20 }}</p>
                            <time>{{ related_post.published_at|date:'d/m/Y' }}</time>
                        </div>
                    </a>
                </article>
                {% endfor %}
            </div>
        </section>
        {% endif %}
    </div>
</article>
{% endblock %}

{% block extra_js %}
<script>
// Generate Table of Contents
document.addEventListener('DOMContentLoaded', function() {
    const headings = document.querySelectorAll('.content-body h2, .content-body h3, .content-body h4');
    const tocList = document.getElementById('toc-list');
    
    if (headings.length > 0) {
        headings.forEach((heading, index) => {
            // Add ID to heading
            const id = `heading-${index}`;
            heading.id = id;
            
            // Create TOC item
            const li = document.createElement('li');
            li.className = `toc-${heading.tagName.toLowerCase()}`;
            
            const a = document.createElement('a');
            a.href = `#${id}`;
            a.textContent = heading.textContent;
            
            li.appendChild(a);
            tocList.appendChild(li);
        });
    } else {
        document.getElementById('toc').style.display = 'none';
    }
});

// Smooth scrolling for TOC links
document.querySelectorAll('#toc a').forEach(link => {
    link.addEventListener('click', function(e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});
</script>
{% endblock %}
```

---

*Blog & SEO System này cung cấp foundation mạnh mẽ cho content marketing và organic traffic growth của Kaydence & Kaiser.*
