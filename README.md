# Kaydence & Kaiser - Premium Children's Fashion E-Commerce

**Hệ thống bán hàng & dịch vụ hộp quà tặng cao cấp cho trẻ em**

## 🌟 Tổng quan

Kaydence & Kaiser là thương hiệu chuyên sản xuất đồ cao cấp dành cho trẻ em, nơi ba mẹ có thể:

- **Mua sắm** quần áo, phụ kiện chất lượng cao cho bé
- **Tạo hộp quà** độc đáo, được cá nhân hóa theo từng bé
- **Tạo outfit cá nhân** với tính năng "Create Your Own K&K Outfit"
- **Tặng quà ý nghĩa** với trải nghiệm mua sắm đặc biệt

*Không chỉ là mua hàng, mà là tạo ra những kỷ niệm đẹp cho bé yêu!*

## 🚀 Tính năng chính

### ✅ **Phase 1-3: Foundation** (COMPLETED)
- **Landing Page & Blog System** với SEO optimization
- **E-Commerce Core** với danh mục sản phẩm theo độ tuổi
- **Multi-language Support** (Tiếng Việt & English)

### ✅ **Phase 4: Gift Box System** (COMPLETED)
- **Gift Box Customizer** với variant pricing
- **Hộp quà có sẵn** theo độ tuổi và mùa
- **Preview hộp quà 2D** trước khi đặt hàng

### ✅ **Phase 5: Outfit Builder System** (COMPLETED)
- **Create Your Own K&K Outfit** với 3-slot system
- **Outfit Image Generation** tự động
- **Outfit Sharing System** với social media integration

### ✅ **Phase 6: Shopping Cart & Orders** (COMPLETED)
- **Unified Cart System** hỗ trợ products, gift boxes, outfits
- **Order Management** với guest & user support
- **Payment Integration** (PayOS, MoMo, Bank Transfer)
- **Order Tracking** với email verification

## 🛠️ Tech Stack

### **Backend**
- **Django 4.2** - Python web framework
- **Django REST Framework** - API development
- **PostgreSQL 15** - Primary database
- **Redis 7** - Caching và session management
- **Celery** - Background tasks

### **Frontend** (Planned)
- **Next.js 14** - React framework với SSR/SSG
- **TypeScript** - Type safety
- **Tailwind CSS** - Utility-first CSS
- **Framer Motion** - Animation library

### **DevOps & Deployment**
- **Docker** - Containerization
- **GitHub Actions** - CI/CD pipeline
- **AWS/DigitalOcean** - Cloud hosting

## 📊 API Endpoints

### **Products & Categories**
```
GET    /api/v1/products/                    # List products
GET    /api/v1/products/{id}/               # Product detail
GET    /api/v1/categories/                  # List categories
```

### **Gift Box System**
```
GET    /api/v1/giftboxes/templates/         # Gift box templates
POST   /api/v1/giftboxes/create/            # Create custom gift box
GET    /api/v1/giftboxes/{id}/              # Gift box detail
```

### **Outfit Builder**
```
GET    /api/v1/outfits/categories/          # Outfit categories
POST   /api/v1/outfits/create/              # Create outfit
PUT    /api/v1/outfits/{id}/update-slot/    # Update outfit slot
POST   /api/v1/outfits/{id}/generate-image/ # Generate outfit image
GET    /api/v1/outfits/shared/{token}/      # Shared outfit view
```

### **Shopping Cart & Orders**
```
GET    /api/v1/orders/cart/current/         # Get current cart
POST   /api/v1/orders/cart/add/             # Add to cart
POST   /api/v1/orders/orders/               # Create order
GET    /api/v1/orders/orders/track/         # Track order
POST   /api/v1/orders/payments/create_payment/ # Create payment
```

## 🏗️ Installation & Setup

### **Prerequisites**
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Node.js 18+ (for future frontend)

### **Backend Setup**
```bash
# Clone repository
git clone git@github.com:mihnmaxx/kk.git
cd kk

# Setup virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Setup database
python manage.py migrate
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### **Docker Setup** (Recommended)
```bash
# Build and run with Docker Compose
docker-compose up -d

# Access services
# Backend API: http://localhost:8000
# Admin Panel: http://localhost:8000/admin
```

## 🧪 Testing

### **Run Tests**
```bash
cd backend
source venv/bin/activate

# Run all tests
python manage.py test

# Run specific phase tests
python test_phase5_complete.py  # Outfit Builder
python test_phase6_final.py     # Shopping Cart & Orders
```

### **API Testing**
```bash
# Test with curl
curl -X GET "http://localhost:8000/api/v1/products/"

# Test with Postman
# Import API collection from docs/api-collection.json
```

## 📈 Performance Metrics

### **Target Metrics**
- **Page Load Time**: < 3 seconds
- **API Response Time**: < 100ms
- **Mobile PageSpeed Score**: > 90
- **Uptime**: > 99.9%

### **Business Metrics**
- **Conversion Rate**: Target > 2.5%
- **Average Order Value**: +40-60% với gift box
- **Customer Retention**: Target > 30%
- **Mobile Traffic**: Target > 70%

## 🔐 Security Features

- **HTTPS Everywhere** - SSL/TLS encryption
- **CSRF Protection** - Cross-site request forgery protection
- **XSS Prevention** - Content Security Policy
- **SQL Injection Protection** - Parameterized queries
- **Rate Limiting** - API abuse prevention
- **Data Encryption** - Sensitive data protection

## 📱 Mobile Support

- **Responsive Design** - Mobile-first approach
- **PWA Support** - Progressive Web App features
- **Touch-friendly Interface** - Optimized for mobile interactions
- **Offline Functionality** - Basic offline support

## 🌍 Multi-language Support

- **Vietnamese (vi)** - Primary language
- **English (en)** - International customers
- **Future**: Chinese, Japanese, Korean

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Create Pull Request

## 📄 License

This project is proprietary software owned by Kaydence & Kaiser. All rights reserved.

## 📞 Contact

- **Email**: dev@kaydencekaiser.com
- **Website**: https://kaydencekaiser.com
- **Documentation**: https://docs.kaydencekaiser.com

---

**Made with ❤️ for children and families**
