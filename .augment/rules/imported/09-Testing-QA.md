---
type: "agent_requested"
description: "Example description"
---
# **Testing & Quality Assurance - Kaydence & Kaiser**

---

## **1. Testing Strategy Overview**

### **1.1. Testing Pyramid**
```
                    ┌─────────────────┐
                    │   E2E Tests     │ ← 10%
                    │  (Playwright)   │
                ┌───┴─────────────────┴───┐
                │   Integration Tests     │ ← 20%
                │   (API + Database)      │
            ┌───┴─────────────────────────┴───┐
            │        Unit Tests               │ ← 70%
            │  (Jest, Pytest, React Testing) │
            └─────────────────────────────────┘
```

### **1.2. Testing Scope**
- **Unit Tests**: Components, functions, models
- **Integration Tests**: API endpoints, database operations
- **E2E Tests**: Critical user journeys
- **Performance Tests**: Load testing, stress testing
- **Security Tests**: Vulnerability scanning, penetration testing

---

## **2. Frontend Testing**

### **2.1. Unit Testing Setup**
```javascript
// jest.config.js
const nextJest = require('next/jest')

const createJestConfig = nextJest({
  dir: './',
})

const customJestConfig = {
  setupFilesAfterEnv: ['<rootDir>/jest.setup.js'],
  moduleNameMapping: {
    '^@/components/(.*)$': '<rootDir>/components/$1',
    '^@/pages/(.*)$': '<rootDir>/pages/$1',
    '^@/utils/(.*)$': '<rootDir>/utils/$1',
  },
  testEnvironment: 'jest-environment-jsdom',
  collectCoverageFrom: [
    'components/**/*.{js,jsx,ts,tsx}',
    'pages/**/*.{js,jsx,ts,tsx}',
    'utils/**/*.{js,jsx,ts,tsx}',
    '!**/*.d.ts',
    '!**/node_modules/**',
  ],
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80,
    },
  },
}

module.exports = createJestConfig(customJestConfig)
```

### **2.2. Component Testing Examples**
```javascript
// __tests__/components/ProductCard.test.tsx
import { render, screen, fireEvent } from '@testing-library/react'
import { ProductCard } from '@/components/ProductCard'

const mockProduct = {
  id: '1',
  name: 'Organic Cotton Dress',
  price: 350000,
  image: '/images/dress-001.jpg',
  slug: 'organic-cotton-dress'
}

describe('ProductCard', () => {
  it('renders product information correctly', () => {
    render(<ProductCard product={mockProduct} />)
    
    expect(screen.getByText('Organic Cotton Dress')).toBeInTheDocument()
    expect(screen.getByText('350,000đ')).toBeInTheDocument()
    expect(screen.getByAltText('Organic Cotton Dress')).toBeInTheDocument()
  })

  it('handles add to cart click', () => {
    const mockAddToCart = jest.fn()
    render(<ProductCard product={mockProduct} onAddToCart={mockAddToCart} />)
    
    fireEvent.click(screen.getByText('Add to Cart'))
    expect(mockAddToCart).toHaveBeenCalledWith(mockProduct)
  })

  it('handles add to gift box click', () => {
    const mockAddToGiftBox = jest.fn()
    render(<ProductCard product={mockProduct} onAddToGiftBox={mockAddToGiftBox} />)
    
    fireEvent.click(screen.getByText('Add to Gift Box'))
    expect(mockAddToGiftBox).toHaveBeenCalledWith(mockProduct)
  })
})
```

### **2.3. Outfit Builder Testing**
```javascript
// __tests__/components/OutfitBuilder.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { OutfitBuilder } from '@/components/OutfitBuilder'
import { OutfitProvider } from '@/contexts/OutfitContext'

const renderWithProvider = (component) => {
  return render(
    <OutfitProvider>
      {component}
    </OutfitProvider>
  )
}

describe('OutfitBuilder', () => {
  it('renders age group tabs', () => {
    renderWithProvider(<OutfitBuilder />)
    
    expect(screen.getByText('Baby')).toBeInTheDocument()
    expect(screen.getByText('Girls')).toBeInTheDocument()
    expect(screen.getByText('Boys')).toBeInTheDocument()
  })

  it('switches age group and updates slots', async () => {
    renderWithProvider(<OutfitBuilder />)
    
    fireEvent.click(screen.getByText('Girls'))
    
    await waitFor(() => {
      expect(screen.getByText('Phụ kiện đầu')).toBeInTheDocument()
      expect(screen.getByText('Quần áo chính')).toBeInTheDocument()
      expect(screen.getByText('Phụ kiện khác')).toBeInTheDocument()
    })
  })

  it('adds product to slot and updates preview', async () => {
    const mockProduct = {
      id: '1',
      name: 'Headband',
      image: '/images/headband.jpg',
      price: 25000
    }

    renderWithProvider(<OutfitBuilder />)
    
    // Mock API call
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ data: [mockProduct] })
    })

    fireEvent.click(screen.getByText('Girls'))
    fireEvent.click(screen.getByTestId('slot-1'))
    
    await waitFor(() => {
      expect(screen.getByText('Headbands')).toBeInTheDocument()
    })

    fireEvent.click(screen.getByText('Headbands'))
    
    await waitFor(() => {
      expect(screen.getByText('Headband')).toBeInTheDocument()
    })
  })
})
```

---

## **3. Backend Testing**

### **3.1. Django Test Configuration**
```python
# backend/settings/test.py
from .base import *

# Test database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'test_kaydence_kaiser',
        'USER': 'postgres',
        'PASSWORD': 'postgres',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# Disable migrations for faster tests
class DisableMigrations:
    def __contains__(self, item):
        return True
    
    def __getitem__(self, item):
        return None

MIGRATION_MODULES = DisableMigrations()

# Test settings
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
```

### **3.2. Model Testing**
```python
# tests/test_models.py
from django.test import TestCase
from django.core.exceptions import ValidationError
from decimal import Decimal

from products.models import Product, Category
from gift_boxes.models import GiftBox, GiftBoxTemplate

class ProductModelTest(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Baby Dresses',
            slug='baby-dresses',
            age_group='0-3',
            gender='girl'
        )

    def test_product_creation(self):
        product = Product.objects.create(
            name='Organic Cotton Dress',
            slug='organic-cotton-dress',
            sku='DRESS_001',
            price=Decimal('350000.00'),
            category=self.category,
            age_group='0-3',
            gender='girl'
        )
        
        self.assertEqual(product.name, 'Organic Cotton Dress')
        self.assertEqual(product.price, Decimal('350000.00'))
        self.assertTrue(product.is_active)

    def test_product_slug_uniqueness(self):
        Product.objects.create(
            name='Dress 1',
            slug='organic-dress',
            sku='DRESS_001',
            price=Decimal('350000.00'),
            category=self.category
        )
        
        with self.assertRaises(ValidationError):
            Product.objects.create(
                name='Dress 2',
                slug='organic-dress',  # Duplicate slug
                sku='DRESS_002',
                price=Decimal('400000.00'),
                category=self.category
            )

class GiftBoxModelTest(TestCase):
    def setUp(self):
        self.template = GiftBoxTemplate.objects.create(
            name='Basic Gift Box',
            base_price=Decimal('200000.00')
        )

    def test_gift_box_price_calculation(self):
        gift_box = GiftBox.objects.create(
            template=self.template,
            base_price=Decimal('200000.00'),
            variant_price=Decimal('90000.00'),  # seal + box + card
            total_price=Decimal('290000.00')
        )
        
        self.assertEqual(gift_box.total_price, Decimal('290000.00'))
        self.assertEqual(
            gift_box.base_price + gift_box.variant_price,
            gift_box.total_price
        )
```

### **3.3. API Testing**
```python
# tests/test_api.py
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.urls import reverse

from products.models import Product, Category

User = get_user_model()

class ProductAPITest(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Baby Dresses',
            slug='baby-dresses'
        )
        
        self.product = Product.objects.create(
            name='Organic Cotton Dress',
            slug='organic-cotton-dress',
            sku='DRESS_001',
            price=350000,
            category=self.category
        )

    def test_get_products_list(self):
        url = reverse('product-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['data']), 1)
        self.assertEqual(response.data['data'][0]['name'], 'Organic Cotton Dress')

    def test_get_product_detail(self):
        url = reverse('product-detail', kwargs={'pk': self.product.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['data']['name'], 'Organic Cotton Dress')

    def test_search_products(self):
        url = reverse('product-search')
        response = self.client.get(url, {'q': 'cotton'})
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['data']), 1)

class OutfitBuilderAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_create_outfit(self):
        url = reverse('outfit-create')
        data = {
            'category': 'girls',
            'slots': {
                'slot_1': {'product_id': str(self.product.id)},
                'slot_2': None,
                'slot_3': None
            }
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['category'], 'girls')

class CartAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)

    def test_add_product_to_cart(self):
        url = reverse('cart-add')
        data = {
            'type': 'individual_product',
            'product_id': str(self.product.id),
            'quantity': 1
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['data']['item_count'], 1)
```

---

## **4. End-to-End Testing**

### **4.1. Playwright Configuration**
```javascript
// playwright.config.js
import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
    {
      name: 'Mobile Chrome',
      use: { ...devices['Pixel 5'] },
    },
    {
      name: 'Mobile Safari',
      use: { ...devices['iPhone 12'] },
    },
  ],

  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
  },
})
```

### **4.2. E2E Test Examples**
```javascript
// e2e/shopping-flow.spec.js
import { test, expect } from '@playwright/test'

test.describe('Shopping Flow', () => {
  test('complete purchase flow', async ({ page }) => {
    // Navigate to homepage
    await page.goto('/')
    await expect(page).toHaveTitle(/Kaydence & Kaiser/)

    // Browse products
    await page.click('text=Baby 0-3 Yrs')
    await page.click('text=Dresses')
    
    // Select a product
    await page.click('[data-testid="product-card"]:first-child')
    await expect(page.locator('h1')).toContainText('Organic Cotton')

    // Add to cart
    await page.click('text=Add to Cart')
    await expect(page.locator('[data-testid="cart-count"]')).toHaveText('1')

    // Go to cart
    await page.click('[data-testid="cart-button"]')
    await expect(page.locator('h1')).toContainText('Your Cart')

    // Proceed to checkout
    await page.click('text=Checkout')
    
    // Fill shipping information
    await page.fill('[name="name"]', 'Nguyen Van A')
    await page.fill('[name="phone"]', '0901234567')
    await page.fill('[name="address"]', '123 Nguyen Trai')
    await page.fill('[name="city"]', 'Ho Chi Minh City')

    // Select payment method
    await page.click('text=PayOS/VietQR')
    
    // Place order
    await page.click('text=Place Order')
    
    // Verify order confirmation
    await expect(page.locator('h1')).toContainText('Order Confirmed')
    await expect(page.locator('[data-testid="qr-code"]')).toBeVisible()
  })
})

// e2e/outfit-builder.spec.js
test.describe('Outfit Builder', () => {
  test('create and share outfit', async ({ page }) => {
    await page.goto('/create-outfit')
    
    // Select age group
    await page.click('text=Girls')
    
    // Select products for each slot
    await page.click('[data-testid="slot-1"]')
    await page.click('text=Headbands')
    await page.click('[data-testid="product-item"]:first-child')
    
    await page.click('[data-testid="slot-2"]')
    await page.click('text=Dresses')
    await page.click('[data-testid="product-item"]:first-child')
    
    // Verify preview updates
    await expect(page.locator('[data-testid="outfit-preview"]')).toBeVisible()
    
    // Add to cart
    await page.click('text=Add to Cart')
    await expect(page.locator('[data-testid="cart-count"]')).toHaveText('1')
    
    // Share outfit
    await page.click('text=Share Link')
    await expect(page.locator('[data-testid="share-modal"]')).toBeVisible()
  })
})

// e2e/gift-box.spec.js
test.describe('Gift Box Creation', () => {
  test('create custom gift box', async ({ page }) => {
    await page.goto('/products')
    
    // Add product to cart first
    await page.click('[data-testid="product-card"]:first-child')
    await page.click('text=Add to Cart')
    
    // Go to cart and convert to gift box
    await page.click('[data-testid="cart-button"]')
    await page.click('text=Convert to Gift Box')
    
    // Select gift box variants
    await page.click('[data-testid="seal-premium"]')
    await page.click('[data-testid="box-wood"]')
    await page.click('[data-testid="card-premium"]')
    
    // Add custom message
    await page.fill('[name="custom_message"]', 'Happy Birthday!')
    
    // Add more products
    await page.click('text=Add More Products')
    await page.click('[data-testid="suggested-product"]:first-child')
    
    // Preview gift box
    await page.click('text=Preview Gift Box')
    await expect(page.locator('[data-testid="gift-box-preview"]')).toBeVisible()
    
    // Confirm gift box
    await page.click('text=Confirm Gift Box')
    await expect(page.locator('text=Gift box created successfully')).toBeVisible()
  })
})
```

---

## **5. Performance Testing**

### **5.1. Load Testing with Artillery**
```yaml
# artillery/load-test.yml
config:
  target: 'https://api.kaydencekaiser.com'
  phases:
    - duration: 60
      arrivalRate: 10
      name: "Warm up"
    - duration: 120
      arrivalRate: 50
      name: "Ramp up load"
    - duration: 300
      arrivalRate: 100
      name: "Sustained load"

scenarios:
  - name: "Browse products"
    weight: 40
    flow:
      - get:
          url: "/api/v1/products"
      - get:
          url: "/api/v1/products/{{ $randomString() }}"

  - name: "Search products"
    weight: 30
    flow:
      - get:
          url: "/api/v1/products/search"
          qs:
            q: "dress"

  - name: "Create outfit"
    weight: 20
    flow:
      - post:
          url: "/api/v1/auth/login"
          json:
            email: "test@example.com"
            password: "testpass123"
          capture:
            - json: "$.data.tokens.access"
              as: "token"
      - post:
          url: "/api/v1/outfit-builder/create"
          headers:
            Authorization: "Bearer {{ token }}"
          json:
            category: "girls"
            slots:
              slot_1:
                product_id: "{{ $randomString() }}"

  - name: "Add to cart"
    weight: 10
    flow:
      - post:
          url: "/api/v1/cart/add"
          json:
            type: "individual_product"
            product_id: "{{ $randomString() }}"
            quantity: 1
```

### **5.2. Frontend Performance Testing**
```javascript
// scripts/lighthouse-ci.js
const lighthouse = require('lighthouse')
const chromeLauncher = require('chrome-launcher')

async function runLighthouse(url) {
  const chrome = await chromeLauncher.launch({chromeFlags: ['--headless']})
  const options = {
    logLevel: 'info',
    output: 'html',
    onlyCategories: ['performance', 'accessibility', 'best-practices', 'seo'],
    port: chrome.port,
  }
  
  const runnerResult = await lighthouse(url, options)
  
  // Print scores
  const scores = runnerResult.lhr.categories
  console.log('Performance:', scores.performance.score * 100)
  console.log('Accessibility:', scores.accessibility.score * 100)
  console.log('Best Practices:', scores['best-practices'].score * 100)
  console.log('SEO:', scores.seo.score * 100)
  
  await chrome.kill()
}

// Test multiple pages
const pages = [
  'http://localhost:3000',
  'http://localhost:3000/products',
  'http://localhost:3000/create-outfit',
  'http://localhost:3000/products/organic-cotton-dress'
]

pages.forEach(runLighthouse)
```

---

## **6. Security Testing**

### **6.1. OWASP ZAP Integration**
```yaml
# .github/workflows/security-scan.yml
name: Security Scan

on:
  schedule:
    - cron: '0 2 * * 1'  # Weekly on Monday
  workflow_dispatch:

jobs:
  security-scan:
    runs-on: ubuntu-latest
    
    steps:
    - name: Checkout code
      uses: actions/checkout@v3
    
    - name: Run OWASP ZAP Scan
      uses: zaproxy/action-full-scan@v0.4.0
      with:
        target: 'https://staging.kaydencekaiser.com'
        rules_file_name: '.zap/rules.tsv'
        cmd_options: '-a'
    
    - name: Upload ZAP Report
      uses: actions/upload-artifact@v3
      with:
        name: zap-report
        path: report_html.html
```

### **6.2. Dependency Scanning**
```yaml
# .github/workflows/dependency-scan.yml
name: Dependency Scan

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  frontend-scan:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Run npm audit
      run: |
        cd frontend
        npm audit --audit-level high
    
    - name: Run Snyk
      uses: snyk/actions/node@master
      env:
        SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
      with:
        args: --severity-threshold=high

  backend-scan:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Run Safety
      run: |
        cd backend
        pip install safety
        safety check -r requirements.txt
    
    - name: Run Bandit
      run: |
        cd backend
        pip install bandit
        bandit -r . -f json -o bandit-report.json
```

---

## **7. Test Automation & CI Integration**

### **7.1. Test Pipeline**
```yaml
# .github/workflows/test.yml
name: Test Suite

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  frontend-tests:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-node@v3
      with:
        node-version: '18'
        cache: 'npm'
        cache-dependency-path: frontend/package-lock.json
    
    - name: Install dependencies
      run: |
        cd frontend
        npm ci
    
    - name: Run unit tests
      run: |
        cd frontend
        npm run test:coverage
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./frontend/coverage/lcov.info
        flags: frontend

  backend-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: test_db
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
    
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
        pip install coverage
    
    - name: Run tests with coverage
      env:
        DATABASE_URL: postgresql://postgres:postgres@localhost:5432/test_db
      run: |
        cd backend
        coverage run --source='.' manage.py test
        coverage xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./backend/coverage.xml
        flags: backend

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: npm ci
    
    - name: Install Playwright
      run: npx playwright install --with-deps
    
    - name: Start application
      run: |
        npm run build
        npm run start &
        sleep 10
    
    - name: Run E2E tests
      run: npx playwright test
    
    - name: Upload test results
      uses: actions/upload-artifact@v3
      if: always()
      with:
        name: playwright-report
        path: playwright-report/
```

---

*Testing strategy này đảm bảo chất lượng code và tính ổn định của hệ thống Kaydence & Kaiser qua tất cả các giai đoạn phát triển.*
