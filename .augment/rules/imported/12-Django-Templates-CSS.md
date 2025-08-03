---
type: "agent_requested"
description: "Example description"
---
# **Django Templates & CSS System - Kaydence & Kaiser**

---

## **1. Django Template Architecture**

### **1.1. Template Structure**
```
templates/
├── base.html                    # Base template
├── partials/                    # Reusable components
│   ├── header.html
│   ├── footer.html
│   ├── navigation.html
│   ├── breadcrumb.html
│   ├── pagination.html
│   └── social_sharing.html
├── admin/                       # Admin customization
│   ├── base_site.html
│   ├── change_form.html
│   └── change_list.html
├── products/                    # Product templates
│   ├── product_list.html
│   ├── product_detail.html
│   ├── category_list.html
│   └── search_results.html
├── blog/                        # Blog templates
│   ├── base.html
│   ├── post_list.html
│   ├── post_detail.html
│   └── category_detail.html
├── cart/                        # Shopping cart
│   ├── cart_detail.html
│   ├── checkout.html
│   └── order_confirmation.html
├── outfit/                      # Outfit builder
│   ├── outfit_builder.html
│   └── outfit_detail.html
├── giftbox/                     # Gift box system
│   ├── giftbox_builder.html
│   ├── giftbox_preview.html
│   └── giftbox_templates.html
├── auth/                        # Authentication
│   ├── login.html
│   ├── register.html
│   └── profile.html
└── emails/                      # Email templates
    ├── base_email.html
    ├── order_confirmation.html
    ├── welcome.html
    └── password_reset.html
```

### **1.2. Template Context Processors**
```python
# context_processors.py
from django.conf import settings
from django.utils import translation
from products.models import Category
from blog.models import BlogCategory

def site_context(request):
    """Global context available in all templates"""
    return {
        'SITE_NAME': 'Kaydence & Kaiser',
        'SITE_URL': settings.SITE_URL,
        'CURRENT_LANGUAGE': translation.get_language(),
        'AVAILABLE_LANGUAGES': settings.LANGUAGES,
        'DEBUG': settings.DEBUG,
    }

def navigation_context(request):
    """Navigation context for header/footer"""
    return {
        'main_categories': Category.objects.filter(
            parent=None, 
            is_active=True
        ).order_by('sort_order'),
        'blog_categories': BlogCategory.objects.filter(
            parent=None,
            is_active=True
        ).order_by('sort_order')[:5],
    }

def cart_context(request):
    """Cart context for header cart icon"""
    cart_count = 0
    if hasattr(request, 'session') and 'cart' in request.session:
        cart_count = sum(item['quantity'] for item in request.session['cart'].values())
    
    return {
        'cart_count': cart_count,
    }
```

---

## **2. Base Templates**

### **2.1. Main Base Template**
```html
<!-- templates/base.html -->
{% load static %}
{% load i18n %}

<!DOCTYPE html>
<html lang="{{ LANGUAGE_CODE }}" dir="{% if LANGUAGE_BIDI %}rtl{% else %}ltr{% endif %}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="IE=edge">
    
    <!-- SEO Meta Tags -->
    <title>{% block title %}{{ SITE_NAME }}{% endblock %}</title>
    <meta name="description" content="{% block meta_description %}Thời trang trẻ em cao cấp, hộp quà tặng độc đáo cho bé yêu{% endblock %}">
    <meta name="keywords" content="{% block meta_keywords %}thời trang trẻ em, hộp quà tặng, kaydence kaiser{% endblock %}">
    <meta name="author" content="{{ SITE_NAME }}">
    
    <!-- Open Graph -->
    <meta property="og:title" content="{% block og_title %}{{ SITE_NAME }}{% endblock %}">
    <meta property="og:description" content="{% block og_description %}Thời trang trẻ em cao cấp, hộp quà tặng độc đáo cho bé yêu{% endblock %}">
    <meta property="og:type" content="{% block og_type %}website{% endblock %}">
    <meta property="og:url" content="{{ request.build_absolute_uri }}">
    <meta property="og:site_name" content="{{ SITE_NAME }}">
    <meta property="og:image" content="{% block og_image %}{% static 'images/og-default.jpg' %}{% endblock %}">
    
    <!-- Twitter Card -->
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{% block twitter_title %}{{ SITE_NAME }}{% endblock %}">
    <meta name="twitter:description" content="{% block twitter_description %}Thời trang trẻ em cao cấp, hộp quà tặng độc đáo cho bé yêu{% endblock %}">
    <meta name="twitter:image" content="{% block twitter_image %}{% static 'images/og-default.jpg' %}{% endblock %}">
    
    <!-- Favicon -->
    <link rel="icon" type="image/x-icon" href="{% static 'images/favicon.ico' %}">
    <link rel="apple-touch-icon" sizes="180x180" href="{% static 'images/apple-touch-icon.png' %}">
    <link rel="icon" type="image/png" sizes="32x32" href="{% static 'images/favicon-32x32.png' %}">
    <link rel="icon" type="image/png" sizes="16x16" href="{% static 'images/favicon-16x16.png' %}">
    
    <!-- Preconnect to external domains -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    
    <!-- Fonts -->
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    
    <!-- CSS -->
    <link href="{% static 'css/tailwind.css' %}" rel="stylesheet">
    <link href="{% static 'css/main.css' %}" rel="stylesheet">
    {% block extra_css %}{% endblock %}
    
    <!-- Structured Data -->
    {% block structured_data %}
    <script type="application/ld+json">
    {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "{{ SITE_NAME }}",
        "url": "{{ SITE_URL }}",
        "logo": "{{ SITE_URL }}{% static 'images/logo.png' %}",
        "sameAs": [
            "https://www.facebook.com/kaydencekaiser",
            "https://www.instagram.com/kaydencekaiser"
        ]
    }
    </script>
    {% endblock %}
    
    {% block extra_head %}{% endblock %}
</head>
<body class="{% block body_class %}{% endblock %}">
    <!-- Skip to main content for accessibility -->
    <a href="#main-content" class="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 bg-blue-600 text-white px-4 py-2 rounded">
        {% trans 'Chuyển đến nội dung chính' %}
    </a>
    
    <!-- Header -->
    {% include 'partials/header.html' %}
    
    <!-- Main Content -->
    <main id="main-content" class="main-content">
        {% block content %}{% endblock %}
    </main>
    
    <!-- Footer -->
    {% include 'partials/footer.html' %}
    
    <!-- Loading Overlay -->
    <div id="loading-overlay" class="loading-overlay hidden">
        <div class="loading-spinner">
            <div class="spinner"></div>
            <p>{% trans 'Đang tải...' %}</p>
        </div>
    </div>
    
    <!-- Toast Notifications -->
    <div id="toast-container" class="toast-container"></div>
    
    <!-- JavaScript -->
    <script src="{% static 'js/main.js' %}"></script>
    {% block extra_js %}{% endblock %}
    
    <!-- Analytics -->
    {% if not DEBUG %}
    <!-- Google Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'GA_MEASUREMENT_ID');
    </script>
    {% endif %}
</body>
</html>
```

### **2.2. Header Template**
```html
<!-- templates/partials/header.html -->
{% load static %}
{% load i18n %}

<header class="header">
    <!-- Announcement Bar -->
    <div class="announcement-bar bg-pink-100 text-pink-800 text-center py-2 text-sm">
        <div class="container">
            <p>🎉 {% trans 'Miễn phí vận chuyển cho đơn hàng trên 500.000đ' %} 🎉</p>
        </div>
    </div>
    
    <!-- Main Header -->
    <div class="header-main bg-white shadow-sm">
        <div class="container">
            <div class="flex items-center justify-between py-4">
                <!-- Logo -->
                <div class="logo">
                    <a href="/" class="flex items-center">
                        <img src="{% static 'images/logo.png' %}" 
                             alt="{{ SITE_NAME }}" 
                             class="h-10 w-auto">
                        <span class="ml-2 text-xl font-bold text-gray-900 hidden md:block">
                            Kaydence & Kaiser
                        </span>
                    </a>
                </div>
                
                <!-- Desktop Navigation -->
                <nav class="hidden lg:flex items-center space-x-8">
                    <a href="{% url 'products:new' %}" class="nav-link">
                        {% trans 'Hàng mới' %}
                    </a>
                    
                    <!-- Categories Dropdown -->
                    <div class="relative group">
                        <button class="nav-link flex items-center">
                            {% trans 'Danh mục' %}
                            <svg class="ml-1 h-4 w-4" fill="currentColor" viewBox="0 0 20 20">
                                <path fill-rule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clip-rule="evenodd" />
                            </svg>
                        </button>
                        
                        <div class="absolute left-0 mt-2 w-64 bg-white rounded-md shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                            <div class="py-2">
                                {% for category in main_categories %}
                                <a href="{% url 'products:category_detail' category.slug %}" 
                                   class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {{ category.name }}
                                </a>
                                {% endfor %}
                            </div>
                        </div>
                    </div>
                    
                    <a href="{% url 'outfit:builder' %}" class="nav-link text-pink-600 font-medium">
                        {% trans 'Tạo Outfit' %}
                    </a>
                    
                    <a href="{% url 'blog:post_list' %}" class="nav-link">
                        {% trans 'Blog' %}
                    </a>
                </nav>
                
                <!-- Right Actions -->
                <div class="flex items-center space-x-4">
                    <!-- Search -->
                    <div class="relative hidden md:block">
                        <input type="text" 
                               id="search-input"
                               placeholder="{% trans 'Tìm kiếm sản phẩm...' %}"
                               class="w-64 pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <svg class="h-5 w-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                            </svg>
                        </div>
                    </div>
                    
                    <!-- Language Switcher -->
                    {% include 'partials/language_switcher.html' %}
                    
                    <!-- User Account -->
                    <div class="relative group">
                        <button class="p-2 text-gray-600 hover:text-gray-900">
                            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                            </svg>
                        </button>
                        
                        <div class="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                            <div class="py-2">
                                {% if user.is_authenticated %}
                                <a href="{% url 'auth:profile' %}" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {% trans 'Tài khoản của tôi' %}
                                </a>
                                <a href="{% url 'orders:list' %}" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {% trans 'Đơn hàng' %}
                                </a>
                                <a href="{% url 'auth:logout' %}" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {% trans 'Đăng xuất' %}
                                </a>
                                {% else %}
                                <a href="{% url 'auth:login' %}" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {% trans 'Đăng nhập' %}
                                </a>
                                <a href="{% url 'auth:register' %}" class="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                                    {% trans 'Đăng ký' %}
                                </a>
                                {% endif %}
                            </div>
                        </div>
                    </div>
                    
                    <!-- Shopping Cart -->
                    <a href="{% url 'cart:detail' %}" class="relative p-2 text-gray-600 hover:text-gray-900">
                        <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4m0 0L7 13m0 0l-1.5 6M7 13l-1.5 6m0 0h9m-9 0h9" />
                        </svg>
                        {% if cart_count > 0 %}
                        <span class="absolute -top-1 -right-1 bg-pink-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                            {{ cart_count }}
                        </span>
                        {% endif %}
                    </a>
                    
                    <!-- Mobile Menu Button -->
                    <button id="mobile-menu-button" class="lg:hidden p-2 text-gray-600 hover:text-gray-900">
                        <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
                        </svg>
                    </button>
                </div>
            </div>
        </div>
    </div>
    
    <!-- Mobile Menu -->
    <div id="mobile-menu" class="lg:hidden bg-white border-t border-gray-200 hidden">
        <div class="container py-4">
            <!-- Mobile Search -->
            <div class="mb-4">
                <input type="text" 
                       placeholder="{% trans 'Tìm kiếm sản phẩm...' %}"
                       class="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg">
            </div>
            
            <!-- Mobile Navigation -->
            <nav class="space-y-2">
                <a href="{% url 'products:new' %}" class="block py-2 text-gray-700">
                    {% trans 'Hàng mới' %}
                </a>
                
                {% for category in main_categories %}
                <a href="{% url 'products:category_detail' category.slug %}" class="block py-2 text-gray-700">
                    {{ category.name }}
                </a>
                {% endfor %}
                
                <a href="{% url 'outfit:builder' %}" class="block py-2 text-pink-600 font-medium">
                    {% trans 'Tạo Outfit' %}
                </a>
                
                <a href="{% url 'blog:post_list' %}" class="block py-2 text-gray-700">
                    {% trans 'Blog' %}
                </a>
            </nav>
        </div>
    </div>
</header>
```

---

## **3. CSS Architecture**

### **3.1. Main CSS Structure**
```css
/* static/css/main.css */

/* CSS Variables */
:root {
  /* Colors - Pastel & Soft */
  --primary-pink: #F4E4E6;
  --primary-blue: #E8F4F8;
  --primary-cream: #FFF8F0;
  --primary-sage: #E8F0E8;
  
  --accent-rose: #D4A5A5;
  --accent-gold: #E6D7B8;
  --accent-lavender: #E0D4E8;
  --accent-mint: #C8E6D0;
  
  --neutral-white: #FFFFFF;
  --neutral-light: #F8F9FA;
  --neutral-medium: #6C757D;
  --neutral-dark: #343A40;
  
  --success-green: #D4EDDA;
  --warning-yellow: #FFF3CD;
  --error-red: #F8D7DA;
  --info-blue: #D1ECF1;
  
  /* Typography */
  --font-primary: 'Inter', 'Segoe UI', system-ui, sans-serif;
  --font-secondary: 'Poppins', 'Inter', sans-serif;
  --font-accent: 'Quicksand', 'Poppins', sans-serif;
  
  /* Spacing */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-5: 1.25rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  --space-10: 2.5rem;
  --space-12: 3rem;
  --space-16: 4rem;
  --space-20: 5rem;
  
  /* Shadows */
  --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
  --shadow-xl: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
  
  /* Border Radius */
  --radius-sm: 0.25rem;
  --radius-md: 0.375rem;
  --radius-lg: 0.5rem;
  --radius-xl: 0.75rem;
  --radius-2xl: 1rem;
  
  /* Transitions */
  --transition-fast: 150ms ease-in-out;
  --transition-normal: 300ms ease-in-out;
  --transition-slow: 500ms ease-in-out;
}

/* Base Styles */
* {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
}

body {
  font-family: var(--font-primary);
  line-height: 1.6;
  color: var(--neutral-dark);
  background-color: var(--neutral-white);
  margin: 0;
  padding: 0;
}

/* Container */
.container {
  max-width: 1280px;
  margin: 0 auto;
  padding: 0 var(--space-4);
}

@media (min-width: 640px) {
  .container {
    padding: 0 var(--space-6);
  }
}

@media (min-width: 1024px) {
  .container {
    padding: 0 var(--space-8);
  }
}

/* Typography */
h1, h2, h3, h4, h5, h6 {
  font-family: var(--font-secondary);
  font-weight: 600;
  line-height: 1.2;
  margin: 0 0 var(--space-4) 0;
}

h1 { font-size: 2.5rem; }
h2 { font-size: 2rem; }
h3 { font-size: 1.5rem; }
h4 { font-size: 1.25rem; }
h5 { font-size: 1.125rem; }
h6 { font-size: 1rem; }

p {
  margin: 0 0 var(--space-4) 0;
}

a {
  color: var(--accent-rose);
  text-decoration: none;
  transition: color var(--transition-fast);
}

a:hover {
  color: var(--neutral-dark);
}

/* Buttons */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-3) var(--space-6);
  border: none;
  border-radius: var(--radius-lg);
  font-family: var(--font-primary);
  font-size: 1rem;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: all var(--transition-fast);
  white-space: nowrap;
}

.btn-primary {
  background: linear-gradient(135deg, var(--primary-pink), var(--accent-rose));
  color: var(--neutral-dark);
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-md);
}

.btn-secondary {
  background: transparent;
  border: 2px solid var(--accent-rose);
  color: var(--accent-rose);
}

.btn-secondary:hover {
  background: var(--accent-rose);
  color: var(--neutral-white);
}

.btn-outline {
  background: transparent;
  border: 1px solid var(--neutral-medium);
  color: var(--neutral-medium);
}

.btn-outline:hover {
  background: var(--neutral-light);
  border-color: var(--neutral-dark);
  color: var(--neutral-dark);
}

/* Forms */
.form-group {
  margin-bottom: var(--space-4);
}

.form-label {
  display: block;
  margin-bottom: var(--space-2);
  font-weight: 500;
  color: var(--neutral-dark);
}

.form-input {
  width: 100%;
  padding: var(--space-3) var(--space-4);
  border: 2px solid var(--primary-blue);
  border-radius: var(--radius-lg);
  font-size: 1rem;
  transition: border-color var(--transition-fast);
}

.form-input:focus {
  outline: none;
  border-color: var(--accent-rose);
  box-shadow: 0 0 0 3px rgba(212, 165, 165, 0.1);
}

/* Cards */
.card {
  background: var(--neutral-white);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: all var(--transition-normal);
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lg);
}

.card-header {
  padding: var(--space-6);
  border-bottom: 1px solid var(--neutral-light);
}

.card-body {
  padding: var(--space-6);
}

.card-footer {
  padding: var(--space-6);
  border-top: 1px solid var(--neutral-light);
  background: var(--neutral-light);
}

/* Product Cards */
.product-card {
  background: var(--neutral-white);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  transition: all var(--transition-normal);
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-xl);
}

.product-card-image {
  position: relative;
  aspect-ratio: 1;
  overflow: hidden;
}

.product-card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform var(--transition-slow);
}

.product-card:hover .product-card-image img {
  transform: scale(1.05);
}

.product-card-content {
  padding: var(--space-4);
}

.product-card-title {
  font-size: 1.125rem;
  font-weight: 600;
  margin-bottom: var(--space-2);
  color: var(--neutral-dark);
}

.product-card-price {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--accent-rose);
  margin-bottom: var(--space-4);
}

.product-card-actions {
  display: flex;
  gap: var(--space-2);
}

/* Header Styles */
.header {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--neutral-white);
}

.announcement-bar {
  background: var(--primary-pink);
  color: var(--neutral-dark);
  text-align: center;
  padding: var(--space-2) 0;
  font-size: 0.875rem;
}

.header-main {
  box-shadow: var(--shadow-sm);
}

.nav-link {
  color: var(--neutral-dark);
  font-weight: 500;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  transition: all var(--transition-fast);
}

.nav-link:hover {
  background: var(--neutral-light);
  color: var(--accent-rose);
}

/* Loading States */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.loading-spinner {
  text-align: center;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--neutral-light);
  border-top: 4px solid var(--accent-rose);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto var(--space-4);
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* Toast Notifications */
.toast-container {
  position: fixed;
  top: var(--space-4);
  right: var(--space-4);
  z-index: 9999;
}

.toast {
  background: var(--neutral-white);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  padding: var(--space-4);
  margin-bottom: var(--space-2);
  min-width: 300px;
  animation: slideIn 0.3s ease-out;
}

.toast.success {
  border-left: 4px solid var(--success-green);
}

.toast.error {
  border-left: 4px solid var(--error-red);
}

.toast.warning {
  border-left: 4px solid var(--warning-yellow);
}

@keyframes slideIn {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .container {
    padding: 0 var(--space-4);
  }
  
  h1 { font-size: 2rem; }
  h2 { font-size: 1.75rem; }
  h3 { font-size: 1.25rem; }
  
  .btn {
    padding: var(--space-2) var(--space-4);
    font-size: 0.875rem;
  }
  
  .product-card-actions {
    flex-direction: column;
  }
}

/* Accessibility */
.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.focus\:not-sr-only:focus {
  position: static;
  width: auto;
  height: auto;
  padding: var(--space-2) var(--space-4);
  margin: 0;
  overflow: visible;
  clip: auto;
  white-space: normal;
}

/* Print Styles */
@media print {
  .header,
  .footer,
  .btn,
  .toast-container {
    display: none !important;
  }
  
  body {
    font-size: 12pt;
    line-height: 1.4;
  }
  
  h1, h2, h3 {
    page-break-after: avoid;
  }
}
```

---

*Django Templates & CSS System này cung cấp foundation mạnh mẽ và linh hoạt cho giao diện người dùng của Kaydence & Kaiser.*
