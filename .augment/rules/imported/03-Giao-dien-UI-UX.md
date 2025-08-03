---
type: "agent_requested"
description: "Example description"
---
# **Thiết kế Giao diện UI/UX - Kaydence & Kaiser**
## **Tham khảo Jamie Kay Design System**

---

## **1. Design Philosophy**

### **1.1. Nguyên tắc thiết kế**
- **Clean & Minimal**: Giao diện sạch sẽ, tập trung vào sản phẩm
- **Child-Friendly**: Màu sắc dịu mắt, an toàn cho mắt trẻ em
- **Parent-Focused**: Dễ sử dụng cho mẹ bỉm sữa, phụ huynh bận rộn
- **Mobile-First**: Ưu tiên trải nghiệm trên điện thoại

### **1.2. Cảm xúc mục tiêu**
- **Tin cậy**: Sản phẩm chất lượng, an toàn
- **Yêu thương**: Tình cảm gia đình, chăm sóc bé
- **Tiện lợi**: Mua sắm dễ dàng, nhanh chóng
- **Đặc biệt**: Trải nghiệm độc đáo, khác biệt

---

## **2. Color Palette**

### **2.1. Primary Colors**
```css
/* Tông màu chính - Pastel & Soft */
--primary-pink: #F4E4E6;      /* Hồng pastel chính */
--primary-blue: #E8F4F8;      /* Xanh pastel nhẹ */
--primary-cream: #FFF8F0;     /* Kem ấm áp */
--primary-sage: #E8F0E8;      /* Xanh sage dịu */
```

### **2.2. Secondary Colors**
```css
/* Màu phụ - Accent & Highlight */
--accent-rose: #D4A5A5;       /* Hồng đậm hơn */
--accent-gold: #E6D7B8;       /* Vàng gold nhẹ */
--accent-lavender: #E0D4E8;   /* Tím lavender */
--accent-mint: #C8E6D0;       /* Xanh mint */
```

### **2.3. Neutral Colors**
```css
/* Màu trung tính */
--neutral-white: #FFFFFF;     /* Trắng tinh khiết */
--neutral-light: #F8F9FA;     /* Xám rất nhẹ */
--neutral-medium: #6C757D;    /* Xám trung bình */
--neutral-dark: #343A40;      /* Xám đậm cho text */
```

### **2.4. Functional Colors**
```css
/* Màu chức năng */
--success-green: #D4EDDA;     /* Xanh thành công */
--warning-yellow: #FFF3CD;    /* Vàng cảnh báo */
--error-red: #F8D7DA;         /* Đỏ lỗi */
--info-blue: #D1ECF1;         /* Xanh thông tin */
```

---

## **3. Typography**

### **3.1. Font Family**
```css
/* Primary Font - Clean & Readable */
--font-primary: 'Inter', 'Segoe UI', system-ui, sans-serif;

/* Secondary Font - Elegant & Soft */
--font-secondary: 'Poppins', 'Inter', sans-serif;

/* Accent Font - Playful (for headings) */
--font-accent: 'Quicksand', 'Poppins', sans-serif;
```

### **3.2. Font Sizes & Weights**
```css
/* Headings */
--text-h1: 2.5rem;    /* 40px - Hero titles */
--text-h2: 2rem;      /* 32px - Section titles */
--text-h3: 1.5rem;    /* 24px - Subsection titles */
--text-h4: 1.25rem;   /* 20px - Card titles */

/* Body Text */
--text-lg: 1.125rem;  /* 18px - Large body */
--text-base: 1rem;    /* 16px - Regular body */
--text-sm: 0.875rem;  /* 14px - Small text */
--text-xs: 0.75rem;   /* 12px - Captions */

/* Font Weights */
--weight-light: 300;
--weight-regular: 400;
--weight-medium: 500;
--weight-semibold: 600;
--weight-bold: 700;
```

---

## **4. Layout System**

### **4.1. Grid System**
```css
/* Container Sizes */
--container-sm: 640px;    /* Mobile */
--container-md: 768px;    /* Tablet */
--container-lg: 1024px;   /* Desktop */
--container-xl: 1280px;   /* Large Desktop */
--container-2xl: 1536px;  /* Extra Large */

/* Grid Columns */
.grid-mobile: 2 columns;   /* Mobile: 2 sản phẩm/hàng */
.grid-tablet: 3 columns;   /* Tablet: 3 sản phẩm/hàng */
.grid-desktop: 4 columns;  /* Desktop: 4 sản phẩm/hàng */
```

### **4.2. Spacing System**
```css
/* Spacing Scale - 8px base */
--space-1: 0.25rem;   /* 4px */
--space-2: 0.5rem;    /* 8px */
--space-3: 0.75rem;   /* 12px */
--space-4: 1rem;      /* 16px */
--space-5: 1.25rem;   /* 20px */
--space-6: 1.5rem;    /* 24px */
--space-8: 2rem;      /* 32px */
--space-10: 2.5rem;   /* 40px */
--space-12: 3rem;     /* 48px */
--space-16: 4rem;     /* 64px */
--space-20: 5rem;     /* 80px */
```

---

## **5. Component Design**

### **5.1. Buttons**
```css
/* Primary Button - CTA chính */
.btn-primary {
  background: linear-gradient(135deg, #F4E4E6, #D4A5A5);
  color: #343A40;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.3s ease;
}

/* Secondary Button - Hành động phụ */
.btn-secondary {
  background: transparent;
  border: 2px solid #D4A5A5;
  color: #D4A5A5;
  padding: 10px 22px;
  border-radius: 8px;
}

/* Outline Button - Subtle actions */
.btn-outline {
  background: transparent;
  border: 1px solid #E8F4F8;
  color: #6C757D;
  padding: 8px 16px;
  border-radius: 6px;
}
```

### **5.2. Cards**
```css
/* Product Card */
.product-card {
  background: #FFFFFF;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  overflow: hidden;
  transition: transform 0.3s ease;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

/* Gift Box Card */
.gift-box-card {
  background: linear-gradient(135deg, #FFF8F0, #F4E4E6);
  border-radius: 16px;
  padding: 24px;
  border: 2px solid #E6D7B8;
}
```

### **5.3. Form Elements**
```css
/* Input Fields */
.form-input {
  background: #FFFFFF;
  border: 2px solid #E8F4F8;
  border-radius: 8px;
  padding: 12px 16px;
  font-size: 16px;
  transition: border-color 0.3s ease;
}

.form-input:focus {
  border-color: #D4A5A5;
  outline: none;
  box-shadow: 0 0 0 3px rgba(212, 165, 165, 0.1);
}

/* Select Dropdown */
.form-select {
  background: #FFFFFF url('dropdown-icon.svg') no-repeat right 12px center;
  border: 2px solid #E8F4F8;
  border-radius: 8px;
  padding: 12px 40px 12px 16px;
}
```

---

## **6. Layout Templates**

### **6.1. Header Layout**
```html
<header class="header">
  <div class="header-top">
    <!-- Announcement bar -->
    <div class="announcement">Sale on now: Get up to 50% off 💫</div>
  </div>
  
  <div class="header-main">
    <div class="container">
      <!-- Logo -->
      <div class="logo">
        <img src="kaydence-kaiser-logo.png" alt="Kaydence & Kaiser">
      </div>
      
      <!-- Navigation -->
      <nav class="nav-main">
        <a href="/new">New</a>
        <a href="/collections">Collections</a>
        <a href="/baby">Baby 0-3 Yrs</a>
        <a href="/girls">Girls 2-10 Yrs</a>
        <a href="/boys">Boys 2-10 Yrs</a>
        <a href="/create-outfit">Create Outfit</a>
      </nav>
      
      <!-- Actions -->
      <div class="header-actions">
        <button class="search-btn">🔍</button>
        <a href="/account">👤</a>
        <a href="/cart">🛒 <span class="cart-count">0</span></a>
      </div>
    </div>
  </div>
</header>
```

### **6.2. Product Grid Layout**
```html
<section class="product-grid">
  <div class="container">
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
      <div class="product-card">
        <div class="product-image">
          <img src="product.jpg" alt="Product Name">
          <div class="product-badge">New</div>
        </div>
        <div class="product-info">
          <h3 class="product-title">Organic Cotton Dress</h3>
          <p class="product-price">$34.99 USD</p>
          <div class="product-actions">
            <button class="btn-primary">Add to Cart</button>
            <button class="btn-outline">Add to Gift Box</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>
```

### **6.3. Create Outfit Layout**
```html
<section class="outfit-builder">
  <div class="container">
    <h1 class="text-center mb-8">Create Your Own K&K Outfit</h1>
    
    <!-- Age Selection -->
    <div class="age-tabs">
      <button class="tab active">Baby</button>
      <button class="tab">Girls</button>
      <button class="tab">Boys</button>
    </div>
    
    <!-- Slot System -->
    <div class="outfit-slots">
      <div class="slot" data-slot="1">
        <div class="slot-header">Phụ kiện đầu</div>
        <div class="slot-content">
          <div class="slot-placeholder">Click to select</div>
        </div>
      </div>
      
      <div class="slot" data-slot="2">
        <div class="slot-header">Quần áo chính</div>
        <div class="slot-content">
          <div class="slot-placeholder">Click to select</div>
        </div>
      </div>
      
      <div class="slot" data-slot="3">
        <div class="slot-header">Phụ kiện khác</div>
        <div class="slot-content">
          <div class="slot-placeholder">Click to select</div>
        </div>
      </div>
    </div>
    
    <!-- Preview Area -->
    <div class="outfit-preview">
      <div class="preview-image">
        <canvas id="outfit-canvas"></canvas>
      </div>
      <div class="preview-actions">
        <button class="btn-outline">Download</button>
        <button class="btn-primary">Add to Cart</button>
        <button class="btn-outline">Share Link</button>
      </div>
    </div>
  </div>
</section>
```

---

## **7. Animation & Interactions**

### **7.1. Micro-animations**
```css
/* Hover Effects */
.product-card {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.product-card:hover {
  transform: translateY(-4px);
}

/* Button Animations */
.btn-primary {
  transition: all 0.2s ease;
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(212, 165, 165, 0.3);
}

/* Loading States */
.loading {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
```

### **7.2. Page Transitions**
```css
/* Page Enter Animation */
.page-enter {
  opacity: 0;
  transform: translateY(20px);
}

.page-enter-active {
  opacity: 1;
  transform: translateY(0);
  transition: all 0.3s ease-out;
}

/* Modal Animations */
.modal-enter {
  opacity: 0;
  transform: scale(0.9);
}

.modal-enter-active {
  opacity: 1;
  transform: scale(1);
  transition: all 0.2s ease-out;
}
```

---

## **8. Responsive Design**

### **8.1. Breakpoints**
```css
/* Mobile First Approach */
/* xs: 0px - 639px (Mobile) */
/* sm: 640px - 767px (Large Mobile) */
/* md: 768px - 1023px (Tablet) */
/* lg: 1024px - 1279px (Desktop) */
/* xl: 1280px+ (Large Desktop) */
```

### **8.2. Mobile Optimizations**
- **Touch-friendly**: Buttons tối thiểu 44px
- **Thumb-zone**: Navigation ở bottom trên mobile
- **Swipe gestures**: Product carousel, image gallery
- **Sticky elements**: Cart, search bar
- **Simplified navigation**: Hamburger menu

### **8.3. Desktop Enhancements**
- **Hover states**: Rich hover effects
- **Keyboard navigation**: Tab support
- **Multi-column layouts**: Utilize screen space
- **Advanced filters**: Sidebar filters
- **Quick actions**: Bulk operations

---

*Thiết kế này đảm bảo trải nghiệm nhất quán, thân thiện và chuyên nghiệp cho thương hiệu Kaydence & Kaiser.*
