---
type: "agent_requested"
description: "Example description"
---
# **API Documentation - Kaydence & Kaiser**

---

## **1. API Overview**

### **1.1. Base Information**
- **Base URL**: `https://api.kaydencekaiser.com/v1`
- **Authentication**: JWT Bearer Token
- **Content Type**: `application/json`
- **Rate Limiting**: 1000 requests/hour per IP
- **API Version**: v1

### **1.2. Response Format**
```json
{
  "success": true,
  "data": {
    // Response data here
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

### **1.3. Error Format**
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input data",
    "details": {
      "email": ["This field is required"],
      "password": ["Password must be at least 8 characters"]
    }
  },
  "message": "Validation failed"
}
```

---

## **2. Authentication APIs**

### **2.1. Guest Order Creation**
```http
POST /orders/guest-checkout
Content-Type: application/json

{
  "email": "customer@example.com",
  "phone": "0901234567",
  "shipping_name": "Nguyen Van A",
  "shipping_address": "123 Nguyen Trai, Q1",
  "shipping_city": "Ho Chi Minh City",
  "items": [
    {
      "type": "individual_product",
      "product_id": "uuid-here",
      "quantity": 1
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "order_id": "ORDER-001",
    "verification_token": "abc123xyz",
    "tracking_url": "/track-order/ORDER-001/?token=abc123xyz",
    "total_amount": 350000,
    "payment": {
      "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
      "payment_url": "https://pay.payos.vn/web/uuid-here"
    }
  }
}
```

### **2.2. Guest Order Tracking**
```http
GET /track-order/{order_id}?token={verification_token}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "order_id": "ORDER-001",
    "status": "processing",
    "created_at": "2025-01-01T00:00:00Z",
    "tracking_steps": [
      {"name": "Đặt hàng", "completed": true, "date": "2025-01-01T00:00:00Z"},
      {"name": "Xác nhận", "completed": true, "date": "2025-01-01T01:00:00Z"},
      {"name": "Đang chuẩn bị", "completed": true, "date": null},
      {"name": "Đang giao", "completed": false, "date": null},
      {"name": "Hoàn thành", "completed": false, "date": null}
    ],
    "items": [
      {
        "name": "Organic Cotton Dress",
        "quantity": 1,
        "price": 350000
      }
    ]
  }
}
```

### **2.3. Create Account from Guest**
```http
POST /auth/create-from-guest
Content-Type: application/json

{
  "email": "customer@example.com",
  "phone": "0901234567",
  "password": "password123" // Optional, auto-generated if not provided
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": 1,
      "email": "customer@example.com",
      "name": "Nguyen Van A",
      "phone": "0901234567",
      "loyalty_points": 350,
      "loyalty_tier": "bronze"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    },
    "merged_orders": 2
  }
}
```

### **2.4. Login (When Needed)**
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "user": {
      "id": 1,
      "email": "user@example.com",
      "name": "Nguyen Van A",
      "phone": "0901234567",
      "loyalty_points": 1250,
      "loyalty_tier": "silver"
    },
    "tokens": {
      "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
      "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
    }
  }
}
```

### **2.5. Google OAuth**
```http
POST /auth/google
Content-Type: application/json

{
  "token": "google_oauth_token_here",
  "merge_guest_data": {
    "email": "user@example.com",
    "phone": "0901234567"
  }
}
```

### **2.6. Long-term Token Refresh**
```http
POST /auth/refresh
Authorization: Bearer {refresh_token}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access": "new_access_token_here",
    "refresh": "new_refresh_token_here", // If rotated
    "expires_in": 2592000 // 30 days
  }
}
```

---

## **3. Product APIs**

### **3.1. List Products**
```http
GET /products?category=baby&page=1&per_page=20&sort=price_asc
```

**Query Parameters:**
- `category`: baby|girls|boys
- `age_group`: 0-3|2-10
- `gender`: boy|girl|unisex
- `price_min`: minimum price
- `price_max`: maximum price
- `search`: search keyword
- `sort`: price_asc|price_desc|name_asc|created_desc
- `page`: page number (default: 1)
- `per_page`: items per page (default: 20, max: 100)

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Organic Cotton Dress - Pippa Pink",
      "slug": "organic-cotton-dress-pippa-pink",
      "sku": "DRESS_001",
      "price": 350000,
      "sale_price": null,
      "description": "Beautiful organic cotton dress...",
      "category": {
        "id": 1,
        "name": "Baby Dresses",
        "slug": "baby-dresses"
      },
      "images": [
        {
          "id": 1,
          "url": "https://cdn.kaydencekaiser.com/products/dress-001-1.jpg",
          "alt": "Organic Cotton Dress - Front View"
        }
      ],
      "variants": [
        {
          "id": 1,
          "name": "Size 6M",
          "sku": "DRESS_001_6M",
          "price": 350000,
          "stock": 10
        }
      ],
      "tags": ["organic", "cotton", "baby", "dress"],
      "age_group": "0-3",
      "gender": "girl",
      "created_at": "2025-01-01T00:00:00Z"
    }
  ],
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "total_pages": 8
  }
}
```

### **3.2. Product Detail**
```http
GET /products/{id}
```

### **3.3. Search Products**
```http
GET /products/search?q=dress&category=baby
```

### **3.4. Product Categories**
```http
GET /products/categories
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Baby (0-3 tuổi)",
      "slug": "baby",
      "children": [
        {
          "id": 2,
          "name": "Quần áo",
          "slug": "baby-clothing",
          "children": [
            {"id": 3, "name": "Dresses", "slug": "baby-dresses"},
            {"id": 4, "name": "Tops", "slug": "baby-tops"}
          ]
        }
      ]
    }
  ]
}
```

---

## **4. Outfit Builder APIs**

### **4.1. Get Categories by Age**
```http
GET /outfit-builder/categories?age_group=girls
```

**Response:**
```json
{
  "success": true,
  "data": {
    "slots": [
      {
        "slot": 1,
        "name": "Phụ kiện đầu",
        "categories": [
          {"id": 10, "name": "Headbands", "slug": "headbands"},
          {"id": 11, "name": "Hair Bows", "slug": "hair-bows"},
          {"id": 12, "name": "Hats", "slug": "girls-hats"}
        ]
      },
      {
        "slot": 2,
        "name": "Quần áo chính",
        "categories": [
          {"id": 20, "name": "Dresses", "slug": "girls-dresses"},
          {"id": 21, "name": "Tops", "slug": "girls-tops"}
        ]
      },
      {
        "slot": 3,
        "name": "Phụ kiện khác",
        "categories": [
          {"id": 30, "name": "Shoes", "slug": "girls-footwear"},
          {"id": 31, "name": "Socks", "slug": "girls-tights-socks"}
        ]
      }
    ]
  }
}
```

### **4.2. Get Products by Category & Slot**
```http
GET /outfit-builder/products?category=headbands&slot=1&age_group=girls
```

### **4.3. Create Outfit**
```http
POST /outfit-builder/create
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "category": "girls",
  "slots": {
    "slot_1": {
      "product_id": 101,
      "category": "headbands"
    },
    "slot_2": {
      "product_id": 201,
      "category": "dresses"
    },
    "slot_3": null
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "uuid-here",
    "category": "girls",
    "slots": {
      "slot_1": {
        "product": {
          "id": 101,
          "name": "Organic Cotton Headband - Pippa Pink",
          "price": 25000,
          "image": "https://cdn.kaydencekaiser.com/products/headband-001.jpg"
        }
      },
      "slot_2": {
        "product": {
          "id": 201,
          "name": "Organic Cotton Dress - Pippa Pink",
          "price": 350000,
          "image": "https://cdn.kaydencekaiser.com/products/dress-001.jpg"
        }
      },
      "slot_3": null
    },
    "total_price": 375000,
    "share_url": "https://kaydencekaiser.com/outfit/uuid-here",
    "created_at": "2025-01-01T00:00:00Z"
  }
}
```

### **4.4. Get Outfit by ID**
```http
GET /outfit-builder/{id}
```

### **4.5. Generate Outfit Image**
```http
POST /outfit-builder/{id}/generate-image
```

**Response:**
```json
{
  "success": true,
  "data": {
    "image_url": "https://cdn.kaydencekaiser.com/outfits/uuid-here.png",
    "download_url": "https://api.kaydencekaiser.com/v1/outfit-builder/uuid-here/download"
  }
}
```

---

## **5. Gift Box APIs**

### **5.1. Get Gift Box Templates**
```http
GET /gift-boxes/templates
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "name": "Hộp quà cơ bản",
      "base_price": 200000,
      "description": "Hộp quà carton với seal cơ bản",
      "capacity": "3-5 sản phẩm"
    }
  ]
}
```

### **5.2. Get Available Variants**
```http
GET /gift-boxes/variants
```

**Response:**
```json
{
  "success": true,
  "data": {
    "seals": [
      {"id": 1, "name": "Seal thường", "price": 30000},
      {"id": 2, "name": "Seal cao cấp", "price": 40000},
      {"id": 3, "name": "Seal premium", "price": 50000}
    ],
    "box_materials": [
      {"id": 1, "name": "Hộp carton", "price": 0},
      {"id": 2, "name": "Hộp gỗ thường", "price": 50000},
      {"id": 3, "name": "Hộp gỗ cao cấp", "price": 100000}
    ],
    "cards": [
      {"id": 1, "name": "Không thiệp", "price": 0},
      {"id": 2, "name": "Thiệp đơn giản", "price": 20000},
      {"id": 3, "name": "Thiệp cao cấp", "price": 40000}
    ]
  }
}
```

### **5.3. Calculate Gift Box Price**
```http
POST /gift-boxes/calculate-price
Content-Type: application/json

{
  "template_id": 1,
  "variants": {
    "seal_id": 2,
    "box_material_id": 2,
    "card_id": 2
  },
  "products": [
    {"product_id": 101, "quantity": 1},
    {"product_id": 201, "quantity": 1}
  ]
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "base_price": 200000,
    "variant_price": 110000,
    "product_price": 0,
    "total_price": 310000,
    "breakdown": {
      "base": 200000,
      "seal": 40000,
      "box_material": 50000,
      "card": 20000,
      "products": "Included in gift box"
    }
  }
}
```

### **5.4. Create Gift Box**
```http
POST /gift-boxes/create
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "template_id": 1,
  "variants": {
    "seal_id": 2,
    "box_material_id": 2,
    "card_id": 2
  },
  "products": [
    {"product_id": 101, "quantity": 1},
    {"product_id": 201, "quantity": 1}
  ],
  "custom_message": "Chúc mừng sinh nhật bé yêu!"
}
```

---

## **6. Cart APIs**

### **6.1. Get Cart**
```http
GET /cart
Authorization: Bearer {access_token}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": "cart-uuid",
    "items": [
      {
        "id": "item-1",
        "type": "individual_product",
        "product": {
          "id": 101,
          "name": "Organic Cotton Dress",
          "price": 350000,
          "image": "https://cdn.kaydencekaiser.com/products/dress-001.jpg"
        },
        "quantity": 1,
        "total": 350000
      },
      {
        "id": "item-2",
        "type": "gift_box",
        "gift_box": {
          "id": "giftbox-uuid",
          "template_name": "Hộp quà cơ bản",
          "variants": {
            "seal": "Seal cao cấp",
            "box_material": "Hộp gỗ thường",
            "card": "Thiệp đơn giản"
          },
          "products": [
            {"name": "Organic Cotton Headband", "quantity": 1},
            {"name": "Organic Cotton Dress", "quantity": 1}
          ]
        },
        "quantity": 1,
        "total": 310000
      }
    ],
    "subtotal": 660000,
    "shipping": 30000,
    "total": 690000,
    "item_count": 2
  }
}
```

### **6.2. Add Item to Cart**
```http
POST /cart/add
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "type": "individual_product",
  "product_id": 101,
  "quantity": 1
}
```

### **6.3. Update Cart Item**
```http
PUT /cart/items/{item_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "quantity": 2
}
```

### **6.4. Remove Cart Item**
```http
DELETE /cart/items/{item_id}
Authorization: Bearer {access_token}
```

### **6.5. Convert Product to Gift Box**
```http
POST /cart/convert-to-giftbox
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "item_ids": ["item-1", "item-2"],
  "template_id": 1,
  "variants": {
    "seal_id": 2,
    "box_material_id": 2,
    "card_id": 2
  }
}
```

---

## **7. Order APIs**

### **7.1. Create Order**
```http
POST /orders/create
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "shipping_address": {
    "name": "Nguyen Van A",
    "phone": "0901234567",
    "address": "123 Nguyen Trai",
    "city": "Ho Chi Minh City",
    "district": "District 1"
  },
  "payment_method": "payos",
  "notes": "Giao hàng giờ hành chính"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "order": {
      "id": "ORDER-001",
      "total_amount": 690000,
      "status": "pending_payment",
      "created_at": "2025-01-01T00:00:00Z"
    },
    "payment": {
      "method": "payos",
      "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
      "payment_url": "https://pay.payos.vn/web/uuid-here",
      "expires_at": "2025-01-01T00:15:00Z"
    }
  }
}
```

### **7.2. Get Order Detail**
```http
GET /orders/{order_id}
Authorization: Bearer {access_token}
```

### **7.3. List Orders**
```http
GET /orders?status=completed&page=1
Authorization: Bearer {access_token}
```

---

## **8. Payment APIs**

### **8.1. Payment Webhook**
```http
POST /payments/webhook
Content-Type: application/json
X-Signature: webhook_signature

{
  "order_id": "ORDER-001",
  "status": "success",
  "amount": 690000,
  "transaction_id": "TXN-123456",
  "payment_method": "payos"
}
```

### **8.2. Verify Payment**
```http
POST /payments/verify
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "order_id": "ORDER-001",
  "transaction_id": "TXN-123456"
}
```

---

## **9. Error Codes**

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `VALIDATION_ERROR` | 400 | Invalid input data |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Access denied |
| `NOT_FOUND` | 404 | Resource not found |
| `CONFLICT` | 409 | Resource conflict |
| `RATE_LIMITED` | 429 | Too many requests |
| `SERVER_ERROR` | 500 | Internal server error |
| `PAYMENT_FAILED` | 402 | Payment processing failed |
| `OUT_OF_STOCK` | 409 | Product out of stock |

---

*API này sẽ được cập nhật thường xuyên. Vui lòng check version và changelog trước khi integrate.*
