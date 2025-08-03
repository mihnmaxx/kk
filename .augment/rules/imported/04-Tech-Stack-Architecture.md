---
type: "always_apply"
---

# **Tech Stack & Architecture - Kaydence & Kaiser**

---

## **1. Tổng quan Architecture**

### **1.1. Kiến trúc tổng thể**
```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                         │
├─────────────────────────────────────────────────────────┤
│  Web App (Next.js)  │  Mobile App (React Native)       │
│  - SSR/SSG          │  - iOS/Android                    │
│  - PWA Support      │  - Push Notifications             │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                     API LAYER                           │
├─────────────────────────────────────────────────────────┤
│           Django REST Framework / FastAPI               │
│  - RESTful APIs     │  - GraphQL (optional)            │
│  - Authentication  │  - Rate Limiting                   │
│  - API Versioning  │  - Documentation                   │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                   SERVICE LAYER                         │
├─────────────────────────────────────────────────────────┤
│  Business Logic  │  Payment Service  │  Email Service   │
│  - Gift Box      │  - PayOS          │  - SendGrid      │
│  - Outfit Builder│  - MoMo           │  - Mailgun       │
│  - Recommendations│ - VietQR         │  - SMS Service   │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                    DATA LAYER                           │
├─────────────────────────────────────────────────────────┤
│  PostgreSQL      │  Redis           │  File Storage     │
│  - Main Database │  - Cache         │  - AWS S3         │
│  - User Data     │  - Sessions      │  - Images         │
│  - Orders        │  - Queue         │  - Documents      │
└─────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│                INTEGRATION LAYER                        │
├─────────────────────────────────────────────────────────┤
│  KiotViet API    │  Google Services │  Analytics        │
│  - Inventory     │  - OAuth         │  - Google Analytics│
│  - Orders        │  - Maps          │  - Mixpanel       │
│  - Customers     │  - Drive         │  - Hotjar         │
└─────────────────────────────────────────────────────────┘
```

---

## **2. Frontend Technology Stack**

### **2.1. Core Framework**
| Công nghệ | Version | Mục đích | Ghi chú |
|-----------|---------|----------|---------|
| **Next.js** | 14.x | React Framework | SSR/SSG cho SEO |
| **React** | 18.x | UI Library | Component-based |
| **TypeScript** | 5.x | Type Safety | Better DX |
| **Tailwind CSS** | 3.x | Styling | Utility-first CSS |

### **2.2. UI/UX Libraries**
| Công nghệ | Mục đích | Ghi chú |
|-----------|----------|---------|
| **Framer Motion** | Animation | Smooth transitions |
| **Headless UI** | Accessible Components | WAI-ARIA compliant |
| **React Hook Form** | Form Management | Performance optimized |
| **Zod** | Schema Validation | Type-safe validation |
| **Swiper.js** | Carousel/Slider | Touch-friendly |

### **2.3. State Management**
| Công nghệ | Mục đích | Ghi chú |
|-----------|----------|---------|
| **Zustand** | Global State | Lightweight |
| **React Query** | Server State | Caching & sync |
| **React Context** | Component State | Built-in solution |

### **2.4. Specialized Libraries**
| Công nghệ | Mục đích | Ghi chú |
|-----------|----------|---------|
| **HTML5 Canvas** | Outfit Image Generation | Real-time preview |
| **Fabric.js** | Canvas Manipulation | Interactive graphics |
| **React DnD** | Drag & Drop | Enhanced UX |
| **React Intersection Observer** | Lazy Loading | Performance |

---

## **3. Backend Technology Stack**

### **3.1. Core Framework**
```python
# Option 1: Django REST Framework
Django==4.2.x
djangorestframework==3.14.x
django-cors-headers==4.3.x
django-filter==23.x
django-oauth-toolkit==1.7.x

# Option 2: FastAPI (Alternative)
fastapi==0.104.x
uvicorn==0.24.x
pydantic==2.4.x
sqlalchemy==2.0.x
alembic==1.12.x
```

### **3.2. Database & Caching**
| Công nghệ | Version | Mục đích | Ghi chú |
|-----------|---------|----------|---------|
| **PostgreSQL** | 15.x | Main Database | ACID compliance |
| **Redis** | 7.x | Cache & Queue | In-memory store |
| **Elasticsearch** | 8.x | Search Engine | Full-text search |

### **3.3. Task Queue & Background Jobs**
```python
# Celery for async tasks
celery==5.3.x
redis==5.0.x  # Message broker
flower==2.0.x  # Monitoring

# Background tasks
- Email sending
- Image processing
- Report generation
- Data synchronization
```

### **3.4. Authentication & Security**
| Công nghệ | Mục đích | Ghi chú |
|-----------|----------|---------|
| **JWT** | Token Authentication | Stateless auth |
| **OAuth 2.0** | Social Login | Google integration |
| **bcrypt** | Password Hashing | Secure hashing |
| **django-ratelimit** | Rate Limiting | API protection |

---

## **4. Database Design**

### **4.1. Core Tables**
```sql
-- Users & Authentication
users (id, email, phone, name, created_at, updated_at)
user_profiles (user_id, avatar, birth_date, preferences)
user_addresses (user_id, type, address, city, district)

-- Products & Catalog
categories (id, name, slug, parent_id, sort_order)
products (id, name, slug, sku, description, price, category_id)
product_variants (id, product_id, name, sku, price, stock)
product_images (id, product_id, url, alt_text, sort_order)

-- Gift Box System
gift_box_templates (id, name, base_price, description)
gift_box_variants (id, template_id, type, name, price)
gift_boxes (id, user_id, template_id, total_price, status)
gift_box_items (id, gift_box_id, product_id, quantity)
gift_box_variants_selected (id, gift_box_id, variant_id)

-- Outfit Builder
outfits (id, user_id, category, share_token, created_at)
outfit_slots (id, outfit_id, slot_number, product_id)

-- Orders & Payments
orders (id, user_id, total_amount, status, payment_method)
order_items (id, order_id, product_id, quantity, price, type)
payments (id, order_id, amount, method, status, transaction_id)
```

### **4.2. Indexes & Performance**
```sql
-- Performance indexes
CREATE INDEX idx_products_category ON products(category_id);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_orders_user_status ON orders(user_id, status);
CREATE INDEX idx_gift_boxes_user ON gift_boxes(user_id);
CREATE INDEX idx_outfits_share_token ON outfits(share_token);

-- Full-text search
CREATE INDEX idx_products_search ON products USING gin(to_tsvector('english', name || ' ' || description));
```

---

## **5. API Design**

### **5.1. RESTful API Structure**
```
/api/v1/
├── auth/
│   ├── login/
│   ├── register/
│   ├── refresh/
│   └── logout/
├── products/
│   ├── /                    # List products
│   ├── /{id}/              # Product detail
│   ├── /search/            # Search products
│   └── /categories/        # Categories
├── outfit-builder/
│   ├── /categories/        # Get categories by age
│   ├── /products/          # Get products by category
│   ├── /create/            # Create outfit
│   ├── /{id}/              # Get outfit
│   └── /share/{token}/     # Shared outfit
├── gift-boxes/
│   ├── /templates/         # Gift box templates
│   ├── /variants/          # Available variants
│   ├── /create/            # Create gift box
│   ├── /calculate-price/   # Price calculation
│   └── /{id}/              # Gift box detail
├── cart/
│   ├── /                   # Get cart
│   ├── /add/               # Add item
│   ├── /update/            # Update item
│   ├── /remove/            # Remove item
│   └── /convert-to-giftbox/ # Convert to gift box
├── orders/
│   ├── /                   # List orders
│   ├── /create/            # Create order
│   ├── /{id}/              # Order detail
│   └── /{id}/status/       # Update status
└── payments/
    ├── /create-qr/         # Generate QR code
    ├── /webhook/           # Payment webhook
    └── /verify/            # Verify payment
```

### **5.2. API Response Format**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "name": "Product Name",
    "price": 250000
  },
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 100,
    "total_pages": 5
  },
  "message": "Success"
}
```

---

## **6. Integration Services**

### **6.1. Payment Integration**
```python
# PayOS Integration
class PayOSService:
    def create_payment_link(self, order_data):
        # Generate QR code for payment
        pass
    
    def verify_webhook(self, signature, payload):
        # Verify payment webhook
        pass

# MoMo Integration  
class MoMoService:
    def create_payment(self, order_data):
        # Create MoMo payment
        pass
```

### **6.2. KiotViet Integration**
```python
# KiotViet API Service
class KiotVietService:
    def sync_products(self):
        # Sync products from KiotViet
        pass
    
    def sync_inventory(self):
        # Sync inventory levels
        pass
    
    def create_order(self, order_data):
        # Send order to KiotViet
        pass
    
    def sync_customers(self):
        # Sync customer data
        pass
```

### **6.3. Email & SMS Services**
```python
# Email Service với đa ngôn ngữ
class EmailService:
    def send_welcome_email(self, user, language='vi'):
        pass

    def send_order_confirmation(self, order, language='vi'):
        pass

    def send_gift_box_preview(self, gift_box, language='vi'):
        pass

    def send_blog_notification(self, subscribers, post, language='vi'):
        pass

# SMS Service với template đa ngôn ngữ
class SMSService:
    def send_order_confirmation(self, phone, order_id, language='vi'):
        pass

    def send_shipping_notification(self, phone, tracking_url, language='vi'):
        pass
```

### **6.4. Blog & SEO Services**
```python
# Blog Service
class BlogService:
    def publish_scheduled_posts(self):
        # Celery task để publish bài viết theo lịch
        pass

    def generate_sitemap(self):
        # Tạo XML sitemap cho blog
        pass

    def calculate_reading_time(self, content):
        # Tính thời gian đọc từ HTML content
        pass

# SEO Service
class SEOService:
    def generate_meta_tags(self, obj, language='vi'):
        # Tạo meta tags tự động
        pass

    def generate_schema_markup(self, obj, request):
        # Tạo JSON-LD schema
        pass

    def optimize_images(self, image_path):
        # Tối ưu hóa ảnh: resize, WebP conversion
        pass
```

---

## **7. Deployment & DevOps**

### **7.1. Infrastructure**
```yaml
# Docker Compose Setup
version: '3.8'
services:
  web:
    build: .
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=production
  
  api:
    build: ./backend
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: kaydence_kaiser
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
```

### **7.2. CI/CD Pipeline**
```yaml
# GitHub Actions
name: Deploy to Production
on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Tests
        run: |
          npm test
          python -m pytest
  
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Server
        run: |
          docker-compose up -d --build
```

### **7.3. Monitoring & Analytics**
| Service | Mục đích | Ghi chú |
|---------|----------|---------|
| **Google Analytics 4** | Web Analytics | User behavior tracking |
| **Sentry** | Error Monitoring | Real-time error tracking |
| **Uptime Robot** | Uptime Monitoring | 99.9% availability |
| **New Relic** | Performance Monitoring | APM solution |

---

## **8. Security & Performance**

### **8.1. Security Measures**
- **HTTPS Everywhere**: SSL/TLS encryption
- **CSRF Protection**: Cross-site request forgery protection
- **XSS Prevention**: Content Security Policy
- **SQL Injection**: Parameterized queries
- **Rate Limiting**: API abuse prevention
- **Data Encryption**: Sensitive data encryption

### **8.2. Performance Optimization**
- **CDN**: CloudFlare for static assets
- **Image Optimization**: WebP format, lazy loading
- **Database Optimization**: Query optimization, indexing
- **Caching Strategy**: Redis for frequently accessed data
- **Code Splitting**: Dynamic imports for better loading

---

*Architecture này đảm bảo scalability, maintainability và performance cho dự án Kaydence & Kaiser.*
