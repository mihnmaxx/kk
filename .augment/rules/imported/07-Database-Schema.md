---
type: "agent_requested"
description: "Example description"
---
# **Database Schema - Kaydence & Kaiser**

---

## **1. Database Overview**

### **1.1. Database Information**
- **Database**: PostgreSQL 15.x
- **Encoding**: UTF-8
- **Timezone**: UTC
- **Naming Convention**: snake_case
- **Primary Keys**: UUID (except for some reference tables)

### **1.2. Schema Structure**
```
kaydence_kaiser_db/
├── public/                 # Main schema
├── auth/                   # Authentication related
├── products/               # Product catalog
├── orders/                 # Order management
├── marketing/              # Email, SMS, campaigns
└── analytics/              # Tracking and reports
```

---

## **2. Core Tables**

### **2.1. Users & Authentication**

#### **users**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    password_hash VARCHAR(255),
    name VARCHAR(255) NOT NULL,
    avatar_url TEXT,
    email_verified BOOLEAN DEFAULT FALSE,
    phone_verified BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    last_login_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_created_at ON users(created_at);
```

#### **user_profiles**
```sql
CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    birth_date DATE,
    gender VARCHAR(10),
    preferences JSONB DEFAULT '{}',
    loyalty_points INTEGER DEFAULT 0,
    loyalty_tier VARCHAR(20) DEFAULT 'bronze',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_profiles_user_id ON user_profiles(user_id);
CREATE INDEX idx_user_profiles_loyalty_tier ON user_profiles(loyalty_tier);
```

#### **user_addresses**
```sql
CREATE TABLE user_addresses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    type VARCHAR(20) DEFAULT 'shipping', -- shipping, billing
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    address TEXT NOT NULL,
    city VARCHAR(100) NOT NULL,
    district VARCHAR(100),
    postal_code VARCHAR(20),
    is_default BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_user_addresses_user_id ON user_addresses(user_id);
```

### **2.2. Product Catalog**

#### **categories**
```sql
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    parent_id INTEGER REFERENCES categories(id),
    age_group VARCHAR(20), -- 0-3, 2-10
    gender VARCHAR(20), -- boy, girl, unisex
    sort_order INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_categories_parent_id ON categories(parent_id);
CREATE INDEX idx_categories_slug ON categories(slug);
CREATE INDEX idx_categories_age_group ON categories(age_group);
```

#### **products**
```sql
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    sku VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    short_description TEXT,
    price DECIMAL(10,2) NOT NULL,
    sale_price DECIMAL(10,2),
    cost_price DECIMAL(10,2),
    category_id INTEGER REFERENCES categories(id),
    age_group VARCHAR(20),
    gender VARCHAR(20),
    material VARCHAR(255),
    care_instructions TEXT,
    weight DECIMAL(8,2),
    dimensions JSONB,
    tags TEXT[],
    is_active BOOLEAN DEFAULT TRUE,
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0,
    seo_title VARCHAR(255),
    seo_description TEXT,
    kiotviet_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_age_group ON products(age_group);
CREATE INDEX idx_products_gender ON products(gender);
CREATE INDEX idx_products_is_active ON products(is_active);
CREATE INDEX idx_products_is_featured ON products(is_featured);
CREATE INDEX idx_products_kiotviet_id ON products(kiotviet_id);

-- Full-text search index
CREATE INDEX idx_products_search ON products 
USING gin(to_tsvector('english', name || ' ' || COALESCE(description, '')));
```

#### **product_variants**
```sql
CREATE TABLE product_variants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) UNIQUE NOT NULL,
    price DECIMAL(10,2),
    sale_price DECIMAL(10,2),
    cost_price DECIMAL(10,2),
    stock_quantity INTEGER DEFAULT 0,
    low_stock_threshold INTEGER DEFAULT 5,
    attributes JSONB DEFAULT '{}', -- size, color, etc.
    is_active BOOLEAN DEFAULT TRUE,
    sort_order INTEGER DEFAULT 0,
    kiotviet_id VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_product_variants_product_id ON product_variants(product_id);
CREATE INDEX idx_product_variants_sku ON product_variants(sku);
CREATE INDEX idx_product_variants_stock ON product_variants(stock_quantity);
```

#### **product_images**
```sql
CREATE TABLE product_images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    alt_text VARCHAR(255),
    sort_order INTEGER DEFAULT 0,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_product_images_product_id ON product_images(product_id);
```

---

## **3. Gift Box System**

### **3.1. Gift Box Templates & Variants**

#### **gift_box_templates**
```sql
CREATE TABLE gift_box_templates (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    base_price DECIMAL(10,2) NOT NULL,
    capacity_min INTEGER DEFAULT 1,
    capacity_max INTEGER DEFAULT 10,
    age_group VARCHAR(20),
    gender VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### **gift_box_variant_types**
```sql
CREATE TABLE gift_box_variant_types (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL, -- seal, box_material, card
    display_name VARCHAR(255) NOT NULL,
    description TEXT,
    is_required BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0
);

INSERT INTO gift_box_variant_types (name, display_name, is_required) VALUES
('seal', 'Loại Seal', TRUE),
('box_material', 'Chất liệu hộp', TRUE),
('card', 'Thiệp chúc mừng', FALSE);
```

#### **gift_box_variants**
```sql
CREATE TABLE gift_box_variants (
    id SERIAL PRIMARY KEY,
    variant_type_id INTEGER REFERENCES gift_box_variant_types(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL DEFAULT 0,
    image_url TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### **3.2. Gift Box Orders**

#### **gift_boxes**
```sql
CREATE TABLE gift_boxes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    template_id INTEGER REFERENCES gift_box_templates(id),
    name VARCHAR(255),
    base_price DECIMAL(10,2) NOT NULL,
    variant_price DECIMAL(10,2) DEFAULT 0,
    total_price DECIMAL(10,2) NOT NULL,
    custom_message TEXT,
    status VARCHAR(50) DEFAULT 'draft', -- draft, completed, ordered
    share_token VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_gift_boxes_user_id ON gift_boxes(user_id);
CREATE INDEX idx_gift_boxes_share_token ON gift_boxes(share_token);
CREATE INDEX idx_gift_boxes_status ON gift_boxes(status);
```

#### **gift_box_selected_variants**
```sql
CREATE TABLE gift_box_selected_variants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gift_box_id UUID REFERENCES gift_boxes(id) ON DELETE CASCADE,
    variant_id INTEGER REFERENCES gift_box_variants(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_gift_box_variants_gift_box_id ON gift_box_selected_variants(gift_box_id);
```

#### **gift_box_items**
```sql
CREATE TABLE gift_box_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    gift_box_id UUID REFERENCES gift_boxes(id) ON DELETE CASCADE,
    product_id UUID REFERENCES products(id),
    variant_id UUID REFERENCES product_variants(id),
    quantity INTEGER DEFAULT 1,
    original_price DECIMAL(10,2), -- Price if bought individually
    gift_box_price DECIMAL(10,2) DEFAULT 0, -- Price in gift box (usually 0)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_gift_box_items_gift_box_id ON gift_box_items(gift_box_id);
```

---

## **4. Outfit Builder System**

### **4.1. Outfit Configuration**

#### **outfit_slots**
```sql
CREATE TABLE outfit_slots (
    id SERIAL PRIMARY KEY,
    slot_number INTEGER NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    age_group VARCHAR(20) NOT NULL,
    is_required BOOLEAN DEFAULT FALSE,
    sort_order INTEGER DEFAULT 0
);

INSERT INTO outfit_slots (slot_number, name, age_group, is_required) VALUES
(1, 'Phụ kiện đầu', 'baby', FALSE),
(2, 'Quần áo chính', 'baby', TRUE),
(3, 'Phụ kiện khác', 'baby', FALSE),
(1, 'Phụ kiện đầu', 'girls', FALSE),
(2, 'Quần áo chính', 'girls', TRUE),
(3, 'Phụ kiện khác', 'girls', FALSE),
(1, 'Phụ kiện đầu', 'boys', FALSE),
(2, 'Quần áo chính', 'boys', TRUE),
(3, 'Phụ kiện khác', 'boys', FALSE);
```

#### **outfit_slot_categories**
```sql
CREATE TABLE outfit_slot_categories (
    id SERIAL PRIMARY KEY,
    slot_id INTEGER REFERENCES outfit_slots(id),
    category_id INTEGER REFERENCES categories(id),
    sort_order INTEGER DEFAULT 0
);

CREATE INDEX idx_outfit_slot_categories_slot_id ON outfit_slot_categories(slot_id);
```

### **4.2. User Outfits**

#### **outfits**
```sql
CREATE TABLE outfits (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    name VARCHAR(255),
    category VARCHAR(20) NOT NULL, -- baby, girls, boys
    total_price DECIMAL(10,2) DEFAULT 0,
    share_token VARCHAR(100) UNIQUE,
    image_url TEXT,
    is_public BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_outfits_user_id ON outfits(user_id);
CREATE INDEX idx_outfits_share_token ON outfits(share_token);
CREATE INDEX idx_outfits_category ON outfits(category);
```

#### **outfit_products**
```sql
CREATE TABLE outfit_products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    outfit_id UUID REFERENCES outfits(id) ON DELETE CASCADE,
    slot_number INTEGER NOT NULL,
    product_id UUID REFERENCES products(id),
    variant_id UUID REFERENCES product_variants(id),
    price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_outfit_products_outfit_id ON outfit_products(outfit_id);
```

---

## **5. Shopping Cart & Orders**

### **5.1. Shopping Cart**

#### **carts**
```sql
CREATE TABLE carts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id VARCHAR(255),
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_carts_user_id ON carts(user_id);
CREATE INDEX idx_carts_session_id ON carts(session_id);
```

#### **cart_items**
```sql
CREATE TABLE cart_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cart_id UUID REFERENCES carts(id) ON DELETE CASCADE,
    item_type VARCHAR(50) NOT NULL, -- individual_product, gift_box, outfit
    product_id UUID REFERENCES products(id),
    variant_id UUID REFERENCES product_variants(id),
    gift_box_id UUID REFERENCES gift_boxes(id),
    outfit_id UUID REFERENCES outfits(id),
    quantity INTEGER DEFAULT 1,
    price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cart_items_cart_id ON cart_items(cart_id);
CREATE INDEX idx_cart_items_type ON cart_items(item_type);
```

### **5.2. Orders**

#### **orders**
```sql
CREATE TABLE orders (
    id VARCHAR(50) PRIMARY KEY, -- ORDER-001, ORDER-002
    user_id UUID REFERENCES users(id),
    status VARCHAR(50) DEFAULT 'pending', 
    -- pending, confirmed, processing, shipped, delivered, cancelled
    subtotal DECIMAL(10,2) NOT NULL,
    shipping_fee DECIMAL(10,2) DEFAULT 0,
    tax_amount DECIMAL(10,2) DEFAULT 0,
    discount_amount DECIMAL(10,2) DEFAULT 0,
    total_amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'VND',
    
    -- Shipping information
    shipping_name VARCHAR(255) NOT NULL,
    shipping_phone VARCHAR(20) NOT NULL,
    shipping_address TEXT NOT NULL,
    shipping_city VARCHAR(100) NOT NULL,
    shipping_district VARCHAR(100),
    shipping_postal_code VARCHAR(20),
    
    -- Order metadata
    notes TEXT,
    internal_notes TEXT,
    tracking_number VARCHAR(255),
    shipped_at TIMESTAMP,
    delivered_at TIMESTAMP,
    
    -- Integration
    kiotviet_id VARCHAR(100),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_orders_user_id ON orders(user_id);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_created_at ON orders(created_at);
```

#### **order_items**
```sql
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id VARCHAR(50) REFERENCES orders(id) ON DELETE CASCADE,
    item_type VARCHAR(50) NOT NULL,
    product_id UUID REFERENCES products(id),
    variant_id UUID REFERENCES product_variants(id),
    gift_box_id UUID REFERENCES gift_boxes(id),
    outfit_id UUID REFERENCES outfits(id),
    
    -- Item details
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    
    -- Metadata
    metadata JSONB DEFAULT '{}',
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_type ON order_items(item_type);
```

---

## **6. Payment System**

#### **payments**
```sql
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id VARCHAR(50) REFERENCES orders(id),
    payment_method VARCHAR(50) NOT NULL, -- payos, momo, bank_transfer
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'VND',
    status VARCHAR(50) DEFAULT 'pending',
    -- pending, processing, completed, failed, cancelled, refunded
    
    -- Payment gateway data
    transaction_id VARCHAR(255),
    gateway_response JSONB,
    
    -- QR Code data
    qr_code_data TEXT,
    qr_code_url TEXT,
    payment_url TEXT,
    expires_at TIMESTAMP,
    
    -- Timestamps
    paid_at TIMESTAMP,
    failed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_payments_order_id ON payments(order_id);
CREATE INDEX idx_payments_status ON payments(status);
CREATE INDEX idx_payments_transaction_id ON payments(transaction_id);
```

---

## **7. Marketing & CRM**

#### **email_campaigns**
```sql
CREATE TABLE email_campaigns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    subject VARCHAR(255) NOT NULL,
    template_id VARCHAR(100),
    content TEXT,
    status VARCHAR(50) DEFAULT 'draft',
    scheduled_at TIMESTAMP,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### **email_logs**
```sql
CREATE TABLE email_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    email VARCHAR(255) NOT NULL,
    subject VARCHAR(255),
    template VARCHAR(100),
    status VARCHAR(50), -- sent, delivered, opened, clicked, bounced
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    delivered_at TIMESTAMP,
    opened_at TIMESTAMP,
    clicked_at TIMESTAMP
);

CREATE INDEX idx_email_logs_user_id ON email_logs(user_id);
CREATE INDEX idx_email_logs_status ON email_logs(status);
```

---

## **8. Analytics & Tracking**

#### **page_views**
```sql
CREATE TABLE page_views (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id VARCHAR(255),
    page_url TEXT NOT NULL,
    page_title VARCHAR(255),
    referrer TEXT,
    user_agent TEXT,
    ip_address INET,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_page_views_user_id ON page_views(user_id);
CREATE INDEX idx_page_views_created_at ON page_views(created_at);
```

#### **product_views**
```sql
CREATE TABLE product_views (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    product_id UUID REFERENCES products(id),
    session_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_product_views_product_id ON product_views(product_id);
CREATE INDEX idx_product_views_user_id ON product_views(user_id);
```

---

## **9. Indexes & Performance**

### **9.1. Additional Performance Indexes**
```sql
-- Composite indexes for common queries
CREATE INDEX idx_products_category_active ON products(category_id, is_active);
CREATE INDEX idx_products_featured_active ON products(is_featured, is_active);
CREATE INDEX idx_orders_user_status ON orders(user_id, status);
CREATE INDEX idx_cart_items_cart_type ON cart_items(cart_id, item_type);

-- Partial indexes
CREATE INDEX idx_active_products ON products(id) WHERE is_active = TRUE;
CREATE INDEX idx_pending_orders ON orders(id) WHERE status = 'pending';
```

### **9.2. Database Functions**
```sql
-- Update timestamps automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply to all tables with updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

---

*Database schema này được thiết kế để hỗ trợ tất cả tính năng của hệ thống Kaydence & Kaiser với performance và scalability tối ưu.*
