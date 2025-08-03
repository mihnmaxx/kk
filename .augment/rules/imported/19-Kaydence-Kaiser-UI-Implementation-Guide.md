---
type: "agent_requested"
description: "Example description"
---
# **Kaydence & Kaiser UI Implementation Guide**

---

## **1. Design System Overview**

### **1.1. Brand Analysis**
Kaydence & Kaiser là thương hiệu thời trang trẻ em cao cấp với những đặc điểm chính:
- **Premium Positioning**: Sản phẩm organic, chất lượng cao
- **Aesthetic**: Minimalist, elegant, warm tones
- **Target Audience**: Parents seeking premium children's clothing
- **Price Range**: $20-$50 USD per item

### **1.2. Key Design Principles**
- **Simplicity**: Clean, uncluttered layouts
- **Warmth**: Soft, natural color palette
- **Quality**: High-resolution imagery, premium feel
- **Accessibility**: Easy navigation, clear hierarchy
- **Mobile-First**: Responsive design optimized for all devices

---

## **2. Color System Implementation**

### **2.1. CSS Custom Properties**
```css
:root {
  /* Primary Colors */
  --color-brand-white: #FFFFFF;
  --color-soft-cream: #FDF8F3;
  --color-warm-beige: #F5F1EB;
  --color-light-gray: #F8F9FA;
  --color-brand-brown: #CCA590;

  /* Accent Colors */
  --color-soft-pink: #F4E6E1;
  --color-pale-khaki: #E8E2D5;
  --color-dusty-rose: #D4A5A5;
  --color-sage-green: #B8C5B8;
  --color-lavender: #E1D5E7;
  --color-sunshine-yellow: #F9E79F;
  --color-warm-terracotta: #D4A574;
  --color-muted-gold: #E6C79C;

  /* Text Colors */
  --color-text-primary: #2C2C2C;
  --color-text-secondary: #666666;
  --color-text-muted: #999999;
  --color-link: #CCA590;
  --color-link-hover: #B8956F;
  --color-brand-text: #CCA590;
  
  /* UI Colors */
  --color-border-light: #E5E5E5;
  --color-border-medium: #CCCCCC;
  --color-success: #28A745;
  --color-warning: #FFC107;
  --color-error: #DC3545;
}
```

### **2.2. Color Usage Guidelines**
```css
/* Background Colors */
.bg-primary { background-color: var(--color-brand-white); }
.bg-soft { background-color: var(--color-soft-cream); }
.bg-warm { background-color: var(--color-warm-beige); }

/* Text Colors */
.text-primary { color: var(--color-text-primary); }
.text-secondary { color: var(--color-text-secondary); }
.text-muted { color: var(--color-text-muted); }

/* Accent Colors for Collections */
.accent-pink { background-color: var(--color-soft-pink); }
.accent-khaki { background-color: var(--color-pale-khaki); }
.accent-rose { background-color: var(--color-dusty-rose); }
```

---

## **3. Typography System**

### **3.1. Font Stack**
```css
:root {
  --font-primary: 'TT Jenevers Trl', 'Helvetica Neue', Arial, sans-serif;
  --font-secondary: Georgia, serif;
  --font-body: system-ui, -apple-system, sans-serif;
  --font-logo: 'TT Jenevers Trl', serif;
  
  /* Font Sizes */
  --text-xs: 0.75rem;    /* 12px */
  --text-sm: 0.875rem;   /* 14px */
  --text-base: 1rem;     /* 16px */
  --text-lg: 1.125rem;   /* 18px */
  --text-xl: 1.25rem;    /* 20px */
  --text-2xl: 1.5rem;    /* 24px */
  --text-3xl: 2rem;      /* 32px */
  --text-4xl: 2.5rem;    /* 40px */
  
  /* Font Weights */
  --font-light: 300;
  --font-regular: 400;
  --font-medium: 500;
  --font-semibold: 600;
  --font-bold: 700;
  
  /* Line Heights */
  --leading-tight: 1.2;
  --leading-normal: 1.5;
  --leading-relaxed: 1.75;
}
```

### **3.2. Typography Classes**
```css
/* Headings */
.heading-1 {
  font-family: var(--font-primary);
  font-size: var(--text-4xl);
  font-weight: var(--font-light);
  line-height: var(--leading-tight);
  color: var(--color-text-primary);
}

.heading-2 {
  font-family: var(--font-primary);
  font-size: var(--text-3xl);
  font-weight: var(--font-regular);
  line-height: var(--leading-tight);
  color: var(--color-text-primary);
}

.heading-3 {
  font-family: var(--font-primary);
  font-size: var(--text-2xl);
  font-weight: var(--font-medium);
  line-height: var(--leading-normal);
  color: var(--color-text-primary);
}

/* Body Text */
.body-large {
  font-family: var(--font-body);
  font-size: var(--text-lg);
  font-weight: var(--font-regular);
  line-height: var(--leading-relaxed);
  color: var(--color-text-primary);
}

.body-regular {
  font-family: var(--font-body);
  font-size: var(--text-base);
  font-weight: var(--font-regular);
  line-height: var(--leading-normal);
  color: var(--color-text-primary);
}

.body-small {
  font-family: var(--font-body);
  font-size: var(--text-sm);
  font-weight: var(--font-regular);
  line-height: var(--leading-normal);
  color: var(--color-text-secondary);
}

/* Product Names */
.product-title {
  font-family: var(--font-primary);
  font-size: var(--text-base);
  font-weight: var(--font-medium);
  line-height: var(--leading-normal);
  color: var(--color-text-primary);
  text-transform: none;
}

.product-price {
  font-family: var(--font-primary);
  font-size: var(--text-base);
  font-weight: var(--font-regular);
  color: var(--color-text-secondary);
}
```

---

## **4. Component Library**

### **4.1. Button Components**
```css
/* Base Button */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 12px 24px;
  border: none;
  border-radius: 0;
  font-family: var(--font-primary);
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.3s ease;
  min-height: 48px;
}

/* Primary Button */
.btn-primary {
  background-color: var(--color-brand-brown);
  color: var(--color-brand-white);
}

.btn-primary:hover {
  background-color: var(--color-link-hover);
  transform: translateY(-1px);
}

/* Secondary Button */
.btn-secondary {
  background-color: transparent;
  color: var(--color-brand-brown);
  border: 1px solid var(--color-brand-brown);
}

.btn-secondary:hover {
  background-color: var(--color-brand-brown);
  color: var(--color-brand-white);
}

/* Ghost Button */
.btn-ghost {
  background-color: transparent;
  color: var(--color-text-secondary);
  text-decoration: underline;
  padding: 8px 0;
}

.btn-ghost:hover {
  color: var(--color-text-primary);
}
```

### **4.2. Product Card Component**
```css
.product-card {
  background: var(--color-brand-white);
  border: none;
  border-radius: 0;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.product-card__image {
  position: relative;
  aspect-ratio: 1 / 1;
  overflow: hidden;
}

.product-card__image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.product-card:hover .product-card__image img {
  transform: scale(1.05);
}

.product-card__content {
  padding: 16px 0;
}

.product-card__title {
  font-family: var(--font-primary);
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  color: var(--color-text-primary);
  margin-bottom: 8px;
  line-height: var(--leading-normal);
}

.product-card__price {
  font-family: var(--font-primary);
  font-size: var(--text-sm);
  font-weight: var(--font-regular);
  color: var(--color-text-secondary);
}

.product-card__badge {
  position: absolute;
  top: 12px;
  left: 12px;
  background: var(--color-brand-white);
  color: var(--color-text-primary);
  padding: 4px 8px;
  font-size: var(--text-xs);
  font-weight: var(--font-medium);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
```

### **4.3. Form Elements**
```css
.form-input {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid var(--color-border-medium);
  border-radius: 0;
  font-family: var(--font-body);
  font-size: var(--text-base);
  background: var(--color-brand-white);
  transition: border-color 0.3s ease, box-shadow 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: var(--color-brand-brown);
  box-shadow: 0 0 0 2px rgba(204, 165, 144, 0.1);
}

.form-select {
  width: 100%;
  padding: 12px 16px;
  border: 1px solid var(--color-border-medium);
  border-radius: 0;
  font-family: var(--font-body);
  font-size: var(--text-base);
  background: var(--color-brand-white);
  appearance: none;
  background-image: url("data:image/svg+xml;charset=UTF-8,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3e%3cpolyline points='6,9 12,15 18,9'%3e%3c/polyline%3e%3c/svg%3e");
  background-repeat: no-repeat;
  background-position: right 12px center;
  background-size: 16px;
}
```

---

## **5. Layout System**

### **5.1. Grid System**
```css
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.grid {
  display: grid;
  gap: 20px;
}

.grid-cols-1 { grid-template-columns: repeat(1, 1fr); }
.grid-cols-2 { grid-template-columns: repeat(2, 1fr); }
.grid-cols-3 { grid-template-columns: repeat(3, 1fr); }
.grid-cols-4 { grid-template-columns: repeat(4, 1fr); }

/* Responsive Grid */
@media (min-width: 768px) {
  .md\:grid-cols-2 { grid-template-columns: repeat(2, 1fr); }
  .md\:grid-cols-3 { grid-template-columns: repeat(3, 1fr); }
  .md\:grid-cols-4 { grid-template-columns: repeat(4, 1fr); }
}

@media (min-width: 1024px) {
  .lg\:grid-cols-3 { grid-template-columns: repeat(3, 1fr); }
  .lg\:grid-cols-4 { grid-template-columns: repeat(4, 1fr); }
  .lg\:grid-cols-5 { grid-template-columns: repeat(5, 1fr); }
}
```

### **5.2. Spacing System**
```css
:root {
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 32px;
  --space-2xl: 48px;
  --space-3xl: 64px;
  --space-4xl: 96px;
}

/* Margin Classes */
.m-0 { margin: 0; }
.m-xs { margin: var(--space-xs); }
.m-sm { margin: var(--space-sm); }
.m-md { margin: var(--space-md); }
.m-lg { margin: var(--space-lg); }
.m-xl { margin: var(--space-xl); }

/* Padding Classes */
.p-0 { padding: 0; }
.p-xs { padding: var(--space-xs); }
.p-sm { padding: var(--space-sm); }
.p-md { padding: var(--space-md); }
.p-lg { padding: var(--space-lg); }
.p-xl { padding: var(--space-xl); }
```

---

## **6. Header & Navigation Implementation**

### **6.1. Announcement Bar**
```html
<div class="announcement-bar">
  <div class="announcement-bar__slider">
    <div class="announcement-bar__item">
      <span>Sale on now: Get up to 50% off on 340+ items 💫</span>
    </div>
    <div class="announcement-bar__item">
      <span>Shop the New Willow Collection 🌸</span>
    </div>
    <div class="announcement-bar__item">
      <span>Free Shipping over $100! 📦</span>
    </div>
  </div>
</div>
```

```css
.announcement-bar {
  background: var(--color-text-primary);
  color: var(--color-brand-white);
  height: 40px;
  overflow: hidden;
  position: relative;
}

.announcement-bar__slider {
  display: flex;
  animation: scroll-horizontal 20s linear infinite;
}

.announcement-bar__item {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 100vw;
  height: 40px;
  font-size: var(--text-sm);
  font-weight: var(--font-regular);
}

@keyframes scroll-horizontal {
  0% { transform: translateX(0); }
  100% { transform: translateX(-100%); }
}
```

### **6.2. Main Header**
```html
<header class="header">
  <div class="container">
    <div class="header__content">
      <!-- Mobile Menu Toggle -->
      <button class="header__menu-toggle lg:hidden">
        <span></span>
        <span></span>
        <span></span>
      </button>

      <!-- Logo -->
      <div class="header__logo">
        <a href="/">
          <img src="/docs/Asset 1.svg" alt="Kaydence & Kaiser" width="200" height="82" />
        </a>
      </div>

      <!-- Desktop Navigation -->
      <nav class="header__nav hidden lg:flex">
        <ul class="nav-menu">
          <li class="nav-item">
            <a href="/new" class="nav-link">New</a>
          </li>
          <li class="nav-item has-dropdown">
            <a href="/collections" class="nav-link">Collections</a>
            <div class="dropdown-menu">
              <!-- Mega menu content -->
            </div>
          </li>
          <li class="nav-item has-dropdown">
            <a href="/baby" class="nav-link">Baby 0-3 Yrs</a>
          </li>
          <li class="nav-item has-dropdown">
            <a href="/girls" class="nav-link">Girls 2-10 Yrs</a>
          </li>
          <li class="nav-item has-dropdown">
            <a href="/boys" class="nav-link">Boys 2-10 Yrs</a>
          </li>
          <li class="nav-item">
            <a href="/sale" class="nav-link">Sale</a>
          </li>
        </ul>
      </nav>

      <!-- Header Actions -->
      <div class="header__actions">
        <button class="header__search">
          <svg><!-- Search icon --></svg>
        </button>
        <a href="/account" class="header__account">
          <svg><!-- Account icon --></svg>
        </a>
        <button class="header__cart">
          <svg><!-- Cart icon --></svg>
          <span class="cart-count">0</span>
        </button>
      </div>
    </div>
  </div>
</header>
```

```css
.header {
  background: var(--color-brand-white);
  border-bottom: 1px solid var(--color-border-light);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header__content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 80px;
}

.header__logo img {
  height: 40px;
  width: auto;
}

.nav-menu {
  display: flex;
  list-style: none;
  margin: 0;
  padding: 0;
  gap: 32px;
}

.nav-link {
  font-family: var(--font-primary);
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  color: var(--color-text-primary);
  text-decoration: none;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  transition: color 0.3s ease;
}

.nav-link:hover {
  color: var(--color-text-secondary);
}

.header__actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.header__search,
.header__account,
.header__cart {
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
  color: var(--color-text-primary);
  transition: color 0.3s ease;
}

.header__search:hover,
.header__account:hover,
.header__cart:hover {
  color: var(--color-text-secondary);
}
```

---

## **7. Product Grid & Cards**

### **7.1. Product Grid Layout**
```html
<section class="product-grid">
  <div class="container">
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
      <article class="product-card">
        <div class="product-card__image">
          <img src="/product-1.jpg" alt="Product Name" loading="lazy" />
          <div class="product-card__badge">New</div>
          <div class="product-card__actions">
            <button class="btn-icon wishlist-btn">
              <svg><!-- Heart icon --></svg>
            </button>
            <button class="btn-icon quick-view-btn">
              <svg><!-- Eye icon --></svg>
            </button>
          </div>
        </div>
        <div class="product-card__content">
          <h3 class="product-card__title">
            Organic Cotton Dahlia Dress - Penelope Rose Small
          </h3>
          <p class="product-card__price">$34.99 USD</p>
        </div>
      </article>
    </div>
  </div>
</section>
```

### **7.2. Product Card Hover Effects**
```css
.product-card__actions {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  opacity: 0;
  transform: translateY(-10px);
  transition: all 0.3s ease;
}

.product-card:hover .product-card__actions {
  opacity: 1;
  transform: translateY(0);
}

.btn-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--color-brand-white);
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.btn-icon:hover {
  background: var(--color-text-primary);
  color: var(--color-brand-white);
  transform: scale(1.1);
}
```

---

## **8. Mobile Responsive Design**

### **8.1. Mobile Navigation**
```css
/* Mobile Menu Toggle */
.header__menu-toggle {
  display: flex;
  flex-direction: column;
  gap: 4px;
  background: none;
  border: none;
  padding: 8px;
  cursor: pointer;
}

.header__menu-toggle span {
  width: 24px;
  height: 2px;
  background: var(--color-text-primary);
  transition: all 0.3s ease;
}

/* Mobile Menu Overlay */
.mobile-menu {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100vh;
  background: var(--color-brand-white);
  z-index: 200;
  transform: translateX(-100%);
  transition: transform 0.3s ease;
}

.mobile-menu.is-open {
  transform: translateX(0);
}

.mobile-menu__content {
  padding: 80px 20px 20px;
  height: 100%;
  overflow-y: auto;
}

.mobile-nav {
  list-style: none;
  margin: 0;
  padding: 0;
}

.mobile-nav__item {
  border-bottom: 1px solid var(--color-border-light);
}

.mobile-nav__link {
  display: block;
  padding: 16px 0;
  font-family: var(--font-primary);
  font-size: var(--text-lg);
  font-weight: var(--font-medium);
  color: var(--color-text-primary);
  text-decoration: none;
}
```

### **8.2. Mobile Product Grid**
```css
@media (max-width: 767px) {
  .product-grid .grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
  }

  .product-card__title {
    font-size: var(--text-xs);
    line-height: 1.3;
  }

  .product-card__price {
    font-size: var(--text-xs);
  }

  .product-card__content {
    padding: 12px 0;
  }

  .product-card__actions {
    display: none; /* Hide on mobile for better UX */
  }
}
```

---

## **9. Animation & Interactions**

### **9.1. Page Transitions**
```css
.page-transition {
  opacity: 0;
  transform: translateY(20px);
  transition: all 0.3s ease;
}

.page-transition.is-loaded {
  opacity: 1;
  transform: translateY(0);
}
```

### **9.2. Loading States**
```css
.skeleton {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: loading 1.5s infinite;
}

@keyframes loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.skeleton-text {
  height: 16px;
  border-radius: 4px;
  margin-bottom: 8px;
}

.skeleton-image {
  aspect-ratio: 1 / 1;
  border-radius: 0;
}
```

### **9.3. Micro Interactions**
```css
.add-to-cart-btn {
  position: relative;
  overflow: hidden;
}

.add-to-cart-btn.success {
  background: var(--color-success);
}

.add-to-cart-btn.success::after {
  content: '✓ Added';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--color-success);
  color: white;
  animation: slideInFromTop 0.3s ease;
}

@keyframes slideInFromTop {
  from {
    transform: translateY(-100%);
  }
  to {
    transform: translateY(0);
  }
}
```

---

## **10. Performance Optimization**

### **10.1. Image Optimization**
```html
<!-- Responsive Images -->
<picture>
  <source
    media="(min-width: 1024px)"
    srcset="/product-large.webp 1x, /product-large@2x.webp 2x"
    type="image/webp"
  />
  <source
    media="(min-width: 768px)"
    srcset="/product-medium.webp 1x, /product-medium@2x.webp 2x"
    type="image/webp"
  />
  <source
    srcset="/product-small.webp 1x, /product-small@2x.webp 2x"
    type="image/webp"
  />
  <img
    src="/product-medium.jpg"
    alt="Product Name"
    loading="lazy"
    decoding="async"
  />
</picture>
```

### **10.2. Critical CSS**
```css
/* Critical CSS - Above the fold */
.header,
.announcement-bar,
.hero-section,
.container,
.grid,
.btn-primary {
  /* Include only essential styles for above-the-fold content */
}
```

### **10.3. Lazy Loading Implementation**
```javascript
// Intersection Observer for lazy loading
const imageObserver = new IntersectionObserver((entries, observer) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      const img = entry.target;
      img.src = img.dataset.src;
      img.classList.remove('lazy');
      observer.unobserve(img);
    }
  });
});

document.querySelectorAll('img[data-src]').forEach(img => {
  imageObserver.observe(img);
});
```

---

*Jamie Kay UI Implementation Guide này cung cấp foundation hoàn chỉnh để xây dựng website Kaydence & Kaiser với style tương tự Jamie Kay, bao gồm responsive design, animations, và performance optimization.*
