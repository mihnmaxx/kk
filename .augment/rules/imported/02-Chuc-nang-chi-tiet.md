---
type: "agent_requested"
description: "Example description"
---
# **Chức năng chi tiết - Kaydence & Kaiser**

---

## **1. Landing Page & Blog System**

### **1.1. Trang chủ thông minh**
| Thành phần | Mô tả | Ghi chú kỹ thuật |
|------------|-------|------------------|
| **Hero Section** | Banner chính với CTA "Tạo hộp quà" | Animated hero với product showcase |
| **Product Showcase** | Highlight sản phẩm nổi bật theo collection | Dynamic product grid với lazy loading |
| **Outfit Builder CTA** | Khu vực giới thiệu tính năng tạo outfit | Interactive preview với sample outfits |
| **Gift Box Presets** | Banner hiển thị hộp quà có sẵn | Quick access to popular gift boxes |
| **Testimonials** | Đánh giá khách hàng với hình ảnh | Customer review carousel |
| **Newsletter Signup** | Form đăng ký nhận tin | Email capture với incentive |

### **1.2. Blog System & SEO**
| Tính năng | Mô tả | Ghi chú kỹ thuật |
|-----------|-------|------------------|
| **Rich Text Editor** | WYSIWYG editor cho admin | TinyMCE với custom plugins |
| **SEO Optimization** | Auto meta tags, schema markup, sitemap | Dynamic SEO cho từng bài |
| **Category System** | Phân loại: Chăm sóc bé, Xu hướng, Tips | Hierarchical categories |
| **Related Posts** | Bài viết liên quan tự động | Content recommendation engine |
| **Social Sharing** | Chia sẻ lên Facebook, Instagram | Open Graph integration |
| **Multi-language** | Hỗ trợ Tiếng Việt và Tiếng Anh | Django i18n framework |
| **Content Scheduling** | Đăng bài theo lịch | Celery beat scheduler |
| **Reading Time** | Tính toán thời gian đọc | Auto calculate từ content |
| **Table of Contents** | Mục lục tự động từ headings | JavaScript TOC generator |
| **Image Optimization** | Auto resize, WebP conversion | Pillow + WebP support |

#### **SEO Features chi tiết:**
| SEO Element | Tự động | Tùy chỉnh | Ghi chú |
|-------------|---------|-----------|---------|
| **Meta Title** | ✅ | ✅ | Auto từ H1, có thể override |
| **Meta Description** | ✅ | ✅ | Auto từ excerpt, max 160 chars |
| **Open Graph Tags** | ✅ | ✅ | Facebook, Twitter cards |
| **Schema Markup** | ✅ | ❌ | Article, BreadcrumbList |
| **Canonical URL** | ✅ | ✅ | Tránh duplicate content |
| **XML Sitemap** | ✅ | ❌ | Auto update khi có bài mới |
| **Robots.txt** | ✅ | ✅ | Dynamic robots directives |

---

## **2. E-Commerce Core**

### **2.1. Danh mục sản phẩm**
```
├── Baby (0-3 tuổi)
│   ├── Quần áo
│   │   ├── Bodysuits
│   │   ├── Onepieces  
│   │   ├── Dresses
│   │   └── Tops
│   ├── Phụ kiện
│   │   ├── Headbands
│   │   ├── Hair Bows
│   │   ├── Hats & Bonnets
│   │   └── Bibs
│   └── Đồ chơi
│       ├── Soft Toys
│       ├── Stacking Toys
│       └── Silicone Tableware
├── Girls (2-10 tuổi)
│   ├── Quần áo
│   ├── Phụ kiện
│   └── Footwear
└── Boys (2-10 tuổi)
    ├── Quần áo
    ├── Phụ kiện
    └── Hats
```

### **2.2. Trang sản phẩm**
| Tính năng | Mô tả | Ghi chú kỹ thuật |
|-----------|-------|------------------|
| **Image Gallery** | Carousel với zoom, 360° view | Swiper.js với lazy loading |
| **Product Variants** | Size, màu sắc, pattern | Dynamic pricing theo variant |
| **Dual Purchase Mode** | "Mua ngay" vs "Thêm vào hộp quà" | Modal selection với preview |
| **Size Guide** | Bảng size chi tiết theo độ tuổi | Interactive size chart |
| **Reviews** | Đánh giá khách hàng với ảnh | Review system với moderation |
| **Related Products** | Sản phẩm liên quan, cross-sell | AI-powered recommendations |

### **2.3. Tìm kiếm & Lọc**
| Tính năng | Mô tả | Ghi chú kỹ thuật |
|-----------|-------|------------------|
| **Smart Search** | Tìm kiếm theo tên, mô tả, SKU | Elasticsearch integration |
| **Filter System** | Lọc theo giá, độ tuổi, giới tính, collection | Real-time filtering với Ajax |
| **Sort Options** | Sắp xếp theo giá, độ phổ biến, mới nhất | Multiple sort criteria |
| **Search Suggestions** | Gợi ý từ khóa khi gõ | Auto-complete với debounce |

---

## **3. Create Your Own K&K Outfit**

### **3.1. Giao diện chính**
```
┌─────────────────────────────────────┐
│  Create Your Own K&K Outfit        │
├─────────────────────────────────────┤
│  [Baby] [Girls] [Boys]              │
├─────────────────────────────────────┤
│  ┌─────┐  ┌─────┐  ┌─────┐          │
│  │Slot1│  │Slot2│  │Slot3│          │
│  │Head │  │Main │  │Acc. │          │
│  │     │  │     │  │     │          │
│  └─────┘  └─────┘  └─────┘          │
├─────────────────────────────────────┤
│        [Preview Area]               │
│     ┌─────────────────┐             │
│     │                 │             │
│     │   Outfit Image  │             │
│     │                 │             │
│     └─────────────────┘             │
├─────────────────────────────────────┤
│ [Download] [Add to Cart] [Share]    │
└─────────────────────────────────────┘
```

### **3.2. Slot System**
| Slot | Danh mục | Ví dụ sản phẩm |
|------|----------|----------------|
| **Slot 1 - Phụ kiện đầu** | Headbands, Hair Bows, Hats | Băng đô hoa, Nơ tóc, Mũ |
| **Slot 2 - Quần áo chính** | Dresses, Tops, Onepieces | Váy, Áo, Jumpsuit |
| **Slot 3 - Phụ kiện khác** | Shoes, Socks, Accessories | Giày, Tất, Túi xách |

### **3.3. Tính năng nâng cao**
| Tính năng | Mô tả | Ghi chú kỹ thuật |
|-----------|-------|------------------|
| **Real-time Preview** | Hình ảnh outfit cập nhật ngay | Canvas-based rendering |
| **URL State Management** | URL thay đổi theo selection | Query params cho bookmark |
| **Product Carousel** | Scroll ngang xem sản phẩm | Touch-friendly navigation |
| **Download Image** | Tải outfit dưới dạng PNG | Canvas to image conversion |
| **Share Link** | Chia sẻ outfit qua URL | Social sharing integration |
| **Bulk Add to Cart** | Thêm cả outfit vào giỏ hàng | Single-click purchase |

---

## **4. Gift Box Customizer**

### **4.1. Flow tạo hộp quà từ đầu**
```
Bước 1: Chọn loại hộp quà
├── Hộp carton (miễn phí)
├── Hộp gỗ thường (+50k)
└── Hộp gỗ cao cấp (+100k)

Bước 2: Chọn Seal
├── Seal thường (+30k)
├── Seal cao cấp (+40k)
└── Seal premium (+50k)

Bước 3: Chọn thiệp
├── Không thiệp (miễn phí)
├── Thiệp đơn giản (+20k)
└── Thiệp cao cấp (+40k)

Bước 4-6: Chọn sản phẩm
├── Quần áo (bắt buộc)
├── Phụ kiện (tùy chọn)
└── Đồ chơi (tùy chọn)

Bước 7: Preview & Confirm
```

### **4.2. Variant Pricing System**
| Component | Giá cơ bản | Variants | Phụ phí |
|-----------|------------|----------|---------|
| **Base Gift Box** | 200,000đ | Small/Medium/Large | 0đ/50k/100k |
| **Seal Options** | - | Thường/Cao cấp/Premium | 30k/40k/50k |
| **Box Material** | - | Carton/Gỗ/Gỗ cao cấp | 0đ/50k/100k |
| **Card Options** | - | Không/Đơn giản/Cao cấp | 0đ/20k/40k |

### **4.3. Hệ thống gợi ý thông minh**
| Loại gợi ý | Thuật toán | Ví dụ |
|------------|------------|-------|
| **Theo độ tuổi** | Age-based filtering | "Phù hợp cho bé 2-3 tuổi" |
| **Theo giới tính** | Gender-based recommendations | "Bé gái sẽ thích thêm..." |
| **Theo danh mục** | Category completion | "Thêm phụ kiện để hoàn thiện" |
| **Cross-selling** | Collaborative filtering | "Khách hàng thường chọn thêm..." |
| **Trending** | Popularity-based | "Sản phẩm hot nhất tháng này" |

---

## **5. Unified Cart System**

### **5.1. Cấu trúc giỏ hàng**
```json
{
  "cart_id": "uuid",
  "items": [
    {
      "type": "gift_box",
      "base_price": 200000,
      "variants": {
        "seal": {"type": "premium", "price": 50000},
        "box": {"type": "wood_premium", "price": 100000},
        "card": {"type": "premium", "price": 40000}
      },
      "products": [
        {"sku": "DRESS_001", "price": 0},
        {"sku": "HEADBAND_001", "price": 0}
      ],
      "total": 390000
    },
    {
      "type": "individual_product", 
      "sku": "SHIRT_001",
      "price": 250000,
      "quantity": 2,
      "total": 500000
    },
    {
      "type": "outfit",
      "products": [
        {"sku": "DRESS_002", "price": 300000},
        {"sku": "HEADBAND_002", "price": 50000}
      ],
      "total": 350000
    }
  ],
  "grand_total": 1240000
}
```

### **5.2. Tính năng chuyển đổi**
| Chuyển đổi | Mô tả | Ghi chú |
|------------|-------|---------|
| **Product → Gift Box** | Chuyển sản phẩm riêng thành hộp quà | Wizard hướng dẫn từng bước |
| **Product → Outfit** | Gợi ý sản phẩm phối hợp | AI matching algorithm |
| **Outfit → Gift Box** | Đóng gói outfit thành quà | Preset gift box cho outfit |

---

## **6. Thanh toán & Xác nhận**

### **6.1. Phương thức thanh toán**
| Phương thức | Phí giao dịch | Thời gian xử lý | Ghi chú |
|-------------|---------------|-----------------|---------|
| **PayOS/VietQR** | 1,990đ/giao dịch | Real-time | Miễn phí 100 lượt/tháng |
| **MoMo** | 2.2-3% + 3,650đ | Real-time | Phổ biến tại VN |
| **QR tĩnh** | Miễn phí | Manual check | Không tự động xác nhận |

### **6.2. Quy trình thanh toán**
```
1. Review Cart → 2. Shipping Info → 3. Payment Method → 4. Confirm Order
                                                      ↓
5. Generate QR → 6. Customer Pay → 7. Webhook → 8. Auto Confirm
```

### **6.3. Xác nhận tự động**
| Sự kiện | Hành động | Thông báo |
|---------|-----------|-----------|
| **Payment Success** | Cập nhật trạng thái đơn hàng | SMS + Email confirmation |
| **Order Processing** | Gửi đơn về KiotViet | Email với hình ảnh hộp quà mẫu |
| **Shipping** | Cập nhật tracking | SMS với link theo dõi |
| **Delivered** | Hoàn thành đơn hàng | Email cảm ơn + review request |

---

*Tài liệu này mô tả chi tiết các chức năng chính của hệ thống. Các tính năng sẽ được triển khai theo từng phase.*
