---
type: "always_apply"
description: "Example description"
---
# **Hệ thống Đa ngôn ngữ - Kaydence & Kaiser**

---

## **1. Tổng quan Hệ thống i18n**

### **1.1. Ngôn ngữ hỗ trợ**
- **Tiếng Việt (vi)**: Ngôn ngữ chính, default
- **Tiếng Anh (en)**: Ngôn ngữ phụ cho khách hàng quốc tế
- **Mở rộng tương lai**: Tiếng Trung, Tiếng Nhật, Tiếng Hàn

### **1.2. Phạm vi đa ngôn ngữ**
- ✅ **Frontend UI**: Tất cả text, button, label
- ✅ **Product Content**: Tên, mô tả sản phẩm
- ✅ **Blog Content**: Bài viết, category
- ✅ **Email Templates**: Welcome, order confirmation
- ✅ **SMS Messages**: Thông báo đơn hàng
- ✅ **Error Messages**: Validation, system errors
- ✅ **SEO Content**: Meta tags, schema markup

---

## **2. Frontend Internationalization**

### **2.1. Next.js i18n Configuration**
```javascript
// next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  i18n: {
    locales: ['vi', 'en'],
    defaultLocale: 'vi',
    localeDetection: true,
    domains: [
      {
        domain: 'kaydencekaiser.com',
        defaultLocale: 'vi',
      },
      {
        domain: 'en.kaydencekaiser.com',
        defaultLocale: 'en',
      },
    ],
  },
  trailingSlash: false,
  async rewrites() {
    return [
      // Rewrite for Vietnamese (default)
      {
        source: '/san-pham/:path*',
        destination: '/products/:path*',
        locale: false,
      },
      // Rewrite for English
      {
        source: '/products/:path*',
        destination: '/products/:path*',
        locale: false,
      },
    ]
  },
}

module.exports = nextConfig
```

### **2.2. Translation Files Structure**
```
locales/
├── vi/
│   ├── common.json          # Chung: header, footer, buttons
│   ├── products.json        # Sản phẩm: categories, filters
│   ├── cart.json           # Giỏ hàng: checkout, payment
│   ├── outfit.json         # Outfit builder
│   ├── giftbox.json        # Gift box customizer
│   ├── auth.json           # Đăng nhập, đăng ký
│   ├── errors.json         # Thông báo lỗi
│   └── seo.json            # SEO meta content
└── en/
    ├── common.json
    ├── products.json
    ├── cart.json
    ├── outfit.json
    ├── giftbox.json
    ├── auth.json
    ├── errors.json
    └── seo.json
```

### **2.3. Translation Hook Implementation**
```javascript
// hooks/useTranslation.js
import { useRouter } from 'next/router'
import { useState, useEffect } from 'react'

export function useTranslation(namespace = 'common') {
  const { locale } = useRouter()
  const [translations, setTranslations] = useState({})

  useEffect(() => {
    import(`../locales/${locale}/${namespace}.json`)
      .then((module) => setTranslations(module.default))
      .catch(() => setTranslations({}))
  }, [locale, namespace])

  const t = (key, params = {}) => {
    const keys = key.split('.')
    let value = translations

    for (const k of keys) {
      value = value?.[k]
    }

    if (!value) return key

    // Replace parameters
    return Object.keys(params).reduce(
      (str, param) => str.replace(`{{${param}}}`, params[param]),
      value
    )
  }

  return { t, locale }
}
```

### **2.4. Translation Files Examples**
```json
// locales/vi/common.json
{
  "header": {
    "logo_alt": "Kaydence & Kaiser - Thời trang trẻ em cao cấp",
    "menu": {
      "new": "Hàng mới",
      "collections": "Bộ sưu tập",
      "baby": "Baby 0-3 tuổi",
      "girls": "Girls 2-10 tuổi",
      "boys": "Boys 2-10 tuổi",
      "create_outfit": "Tạo Outfit"
    },
    "search_placeholder": "Tìm kiếm sản phẩm...",
    "cart": "Giỏ hàng",
    "account": "Tài khoản"
  },
  "buttons": {
    "add_to_cart": "Thêm vào giỏ",
    "add_to_giftbox": "Thêm vào hộp quà",
    "buy_now": "Mua ngay",
    "view_details": "Xem chi tiết",
    "continue_shopping": "Tiếp tục mua sắm",
    "checkout": "Thanh toán",
    "back": "Quay lại",
    "next": "Tiếp theo",
    "save": "Lưu",
    "cancel": "Hủy"
  },
  "currency": {
    "symbol": "đ",
    "format": "{{amount}}đ"
  }
}
```

```json
// locales/en/common.json
{
  "header": {
    "logo_alt": "Kaydence & Kaiser - Premium Children's Fashion",
    "menu": {
      "new": "New",
      "collections": "Collections",
      "baby": "Baby 0-3 Yrs",
      "girls": "Girls 2-10 Yrs",
      "boys": "Boys 2-10 Yrs",
      "create_outfit": "Create Outfit"
    },
    "search_placeholder": "Search products...",
    "cart": "Cart",
    "account": "Account"
  },
  "buttons": {
    "add_to_cart": "Add to Cart",
    "add_to_giftbox": "Add to Gift Box",
    "buy_now": "Buy Now",
    "view_details": "View Details",
    "continue_shopping": "Continue Shopping",
    "checkout": "Checkout",
    "back": "Back",
    "next": "Next",
    "save": "Save",
    "cancel": "Cancel"
  },
  "currency": {
    "symbol": "$",
    "format": "${{amount}} USD"
  }
}
```

### **2.5. Component Usage Examples**
```jsx
// components/ProductCard.jsx
import { useTranslation } from '@/hooks/useTranslation'

export function ProductCard({ product }) {
  const { t } = useTranslation('products')

  return (
    <div className="product-card">
      <img src={product.image} alt={product.name} />
      <h3>{product.name}</h3>
      <p className="price">{t('currency.format', { amount: product.price })}</p>
      <div className="actions">
        <button>{t('buttons.add_to_cart')}</button>
        <button>{t('buttons.add_to_giftbox')}</button>
      </div>
    </div>
  )
}
```

---

## **3. Backend Internationalization**

### **3.1. Django i18n Settings**
```python
# settings/base.py
from django.utils.translation import gettext_lazy as _

# Internationalization
LANGUAGE_CODE = 'vi'
TIME_ZONE = 'Asia/Ho_Chi_Minh'
USE_I18N = True
USE_TZ = True

LANGUAGES = [
    ('vi', _('Tiếng Việt')),
    ('en', _('English')),
]

LOCALE_PATHS = [
    BASE_DIR / 'locale',
]

# Middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',  # i18n middleware
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

### **3.2. Model Translations**
```python
# models.py
from django.db import models
from django.utils.translation import gettext_lazy as _

class Category(models.Model):
    name_vi = models.CharField(_('Tên (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'), blank=True)
    description_en = models.TextField(_('Description (English)'), blank=True)
    
    class Meta:
        verbose_name = _('Danh mục')
        verbose_name_plural = _('Danh mục')
    
    def __str__(self):
        return self.name_vi
    
    @property
    def name(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi
    
    @property
    def description(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.description_en:
            return self.description_en
        return self.description_vi

class Product(models.Model):
    name_vi = models.CharField(_('Tên sản phẩm (Tiếng Việt)'), max_length=255)
    name_en = models.CharField(_('Product Name (English)'), max_length=255, blank=True)
    slug = models.SlugField(_('Slug'), unique=True)
    description_vi = models.TextField(_('Mô tả (Tiếng Việt)'))
    description_en = models.TextField(_('Description (English)'), blank=True)
    short_description_vi = models.TextField(_('Mô tả ngắn (Tiếng Việt)'), blank=True)
    short_description_en = models.TextField(_('Short Description (English)'), blank=True)
    
    # SEO fields
    seo_title_vi = models.CharField(_('SEO Title (Tiếng Việt)'), max_length=255, blank=True)
    seo_title_en = models.CharField(_('SEO Title (English)'), max_length=255, blank=True)
    seo_description_vi = models.TextField(_('SEO Description (Tiếng Việt)'), blank=True)
    seo_description_en = models.TextField(_('SEO Description (English)'), blank=True)
    
    class Meta:
        verbose_name = _('Sản phẩm')
        verbose_name_plural = _('Sản phẩm')
    
    @property
    def name(self):
        from django.utils import translation
        lang = translation.get_language()
        if lang == 'en' and self.name_en:
            return self.name_en
        return self.name_vi
```

### **3.3. API Serializers with i18n**
```python
# serializers.py
from rest_framework import serializers
from django.utils import translation

class ProductSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    short_description = serializers.SerializerMethodField()
    seo_title = serializers.SerializerMethodField()
    seo_description = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'short_description',
            'price', 'sale_price', 'seo_title', 'seo_description'
        ]
    
    def get_name(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.name_en:
            return obj.name_en
        return obj.name_vi
    
    def get_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.description_en:
            return obj.description_en
        return obj.description_vi
    
    def get_short_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.short_description_en:
            return obj.short_description_en
        return obj.short_description_vi
    
    def get_seo_title(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_title_en:
            return obj.seo_title_en
        return obj.seo_title_vi or obj.name
    
    def get_seo_description(self, obj):
        lang = translation.get_language()
        if lang == 'en' and obj.seo_description_en:
            return obj.seo_description_en
        return obj.seo_description_vi or obj.short_description
```

---

## **4. URL Structure & SEO**

### **4.1. Multilingual URL Patterns**
```python
# urls.py
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.urls import path, include

# Non-translatable URLs (API, admin)
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
]

# Translatable URLs
urlpatterns += i18n_patterns(
    path('', include('frontend.urls')),
    path('san-pham/', include('products.urls')),  # Vietnamese
    path('products/', include('products.urls')),   # English
    path('blog/', include('blog.urls')),
    prefix_default_language=False,
)
```

### **4.2. SEO-friendly URLs**
```
Vietnamese (Default):
- kaydencekaiser.com/
- kaydencekaiser.com/san-pham/
- kaydencekaiser.com/san-pham/baby-0-3-tuoi/
- kaydencekaiser.com/tao-outfit/
- kaydencekaiser.com/hop-qua/
- kaydencekaiser.com/blog/cham-soc-be/

English:
- en.kaydencekaiser.com/
- en.kaydencekaiser.com/products/
- en.kaydencekaiser.com/products/baby-0-3-yrs/
- en.kaydencekaiser.com/create-outfit/
- en.kaydencekaiser.com/gift-boxes/
- en.kaydencekaiser.com/blog/baby-care/
```

---

## **5. Email & SMS Templates**

### **5.1. Email Template Structure**
```python
# email_templates.py
from django.template.loader import render_to_string
from django.utils import translation
from django.core.mail import EmailMultiAlternatives

class MultilingualEmailService:
    def send_order_confirmation(self, user, order, language='vi'):
        with translation.override(language):
            subject = _('Xác nhận đơn hàng #{{order_id}}').format(order_id=order.id)
            
            context = {
                'user': user,
                'order': order,
                'language': language,
            }
            
            # Text version
            text_content = render_to_string(
                f'emails/order_confirmation_{language}.txt', 
                context
            )
            
            # HTML version
            html_content = render_to_string(
                f'emails/order_confirmation_{language}.html', 
                context
            )
            
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email='noreply@kaydencekaiser.com',
                to=[user.email]
            )
            email.attach_alternative(html_content, "text/html")
            email.send()
```

### **5.2. SMS Templates**
```python
# sms_templates.py
SMS_TEMPLATES = {
    'vi': {
        'order_confirmed': 'Kaydence&Kaiser: Don hang #{order_id} da duoc xac nhan. Tong tien: {total}d. Cam on ban!',
        'order_shipped': 'Kaydence&Kaiser: Don hang #{order_id} dang duoc giao. Ma van don: {tracking}. Theo doi tai: {url}',
        'payment_reminder': 'Kaydence&Kaiser: Don hang #{order_id} chua thanh toan. Vui long thanh toan trong 24h.',
    },
    'en': {
        'order_confirmed': 'Kaydence&Kaiser: Order #{order_id} confirmed. Total: ${total} USD. Thank you!',
        'order_shipped': 'Kaydence&Kaiser: Order #{order_id} is being delivered. Tracking: {tracking}. Track at: {url}',
        'payment_reminder': 'Kaydence&Kaiser: Order #{order_id} payment pending. Please pay within 24h.',
    }
}
```

---

## **6. Language Switching**

### **6.1. Language Switcher Component**
```jsx
// components/LanguageSwitcher.jsx
import { useRouter } from 'next/router'
import { useState } from 'react'

export function LanguageSwitcher() {
  const router = useRouter()
  const [isOpen, setIsOpen] = useState(false)

  const languages = [
    { code: 'vi', name: 'Tiếng Việt', flag: '🇻🇳' },
    { code: 'en', name: 'English', flag: '🇺🇸' },
  ]

  const currentLanguage = languages.find(lang => lang.code === router.locale)

  const switchLanguage = (locale) => {
    const { pathname, asPath, query } = router
    router.push({ pathname, query }, asPath, { locale })
    setIsOpen(false)
  }

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-100"
      >
        <span>{currentLanguage?.flag}</span>
        <span className="hidden md:block">{currentLanguage?.name}</span>
        <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
        </svg>
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg z-50">
          {languages.map((language) => (
            <button
              key={language.code}
              onClick={() => switchLanguage(language.code)}
              className={`w-full text-left px-4 py-2 hover:bg-gray-100 flex items-center space-x-2 ${
                router.locale === language.code ? 'bg-gray-50' : ''
              }`}
            >
              <span>{language.flag}</span>
              <span>{language.name}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
```

---

## **7. Translation Management**

### **7.1. Translation Workflow**
```bash
# Extract translatable strings
python manage.py makemessages -l vi
python manage.py makemessages -l en

# Compile translations
python manage.py compilemessages

# Frontend translations
npm run extract-translations
npm run translate
```

### **7.2. Translation Keys Convention**
```
Naming Convention:
- page.section.element
- action.verb_noun
- message.type_context

Examples:
- header.menu.new_arrivals
- button.add_to_cart
- message.error_payment_failed
- form.label_email_address
- seo.title_product_detail
```

---

*Hệ thống đa ngôn ngữ này đảm bảo trải nghiệm nhất quán cho cả khách hàng Việt Nam và quốc tế.*
