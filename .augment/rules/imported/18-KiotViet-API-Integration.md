---
type: "agent_requested"
description: "Example description"
---
# **KiotViet API Integration - Kaydence & Kaiser**

---

## **1. KiotViet API Overview**

### **1.1. API Information**
- **Base URL**: `https://public.kiotapi.com`
- **Authentication**: OAuth 2.0 với Client Credentials
- **Token Endpoint**: `https://id.kiotviet.vn/connect/token`
- **Rate Limit**: 5000 requests/hour cho GET methods
- **Data Format**: JSON
- **Encoding**: UTF-8

### **1.2. Core Features**
KiotViet Public API hỗ trợ các chức năng chính:
- **Products (Hàng hóa)**: CRUD operations, inventory management, product attributes
- **Categories (Nhóm hàng)**: Category hierarchy management (3 levels max)
- **Orders (Đặt hàng)**: Order creation and management
- **Invoices (Hóa đơn)**: Invoice processing, payment tracking
- **Customers (Khách hàng)**: Customer data management, customer groups
- **Inventory (Tồn kho)**: Stock level tracking, stock adjustments
- **Branches (Chi nhánh)**: Multi-branch support
- **Users (Người dùng)**: User management
- **Bank Accounts (Tài khoản ngân hàng)**: Payment account management
- **Other Receipts (Thu khác)**: Additional revenue tracking
- **Purchase Orders (Nhập hàng)**: Inventory purchasing
- **Transfers (Chuyển hàng)**: Inter-branch transfers
- **Price Lists (Bảng giá)**: Dynamic pricing management
- **Sales Channels (Kênh bán hàng)**: Multi-channel sales
- **Returns (Trả hàng)**: Return processing
- **Purchase Requests (Đặt hàng nhập)**: Purchase order requests
- **Locations**: Geographic data
- **Store Settings (Thiết lập cửa hàng)**: Configuration management
- **Coupons**: Discount management
- **Vouchers**: Voucher system
- **Brands (Thương hiệu)**: Brand management
- **Suppliers (Nhà cung cấp)**: Supplier management
- **Webhooks**: Real-time event notifications

---

## **2. Authentication Setup**

### **2.1. Getting API Credentials**
1. Đăng nhập KiotViet với tài khoản admin
2. Vào **Thiết lập cửa hàng** → **Thiết lập kết nối API**
3. Lấy thông tin:
   - **Client ID**: `83a5bcbe-3c39-458c-bdd9-128112cef3f7`
   - **Client Secret**: `3B52F3A9DDE194966DAE2CE0A478B2DEC15254D6`
   - **Retailer**: Tên cửa hàng (ví dụ: `kaydencekaiser`)

### **2.2. Django Settings Configuration**
```python
# settings/base.py
KIOTVIET_CONFIG = {
    'CLIENT_ID': env('KIOTVIET_CLIENT_ID'),
    'CLIENT_SECRET': env('KIOTVIET_CLIENT_SECRET'),
    'RETAILER': env('KIOTVIET_RETAILER'),
    'BASE_URL': 'https://public.kiotapi.com',
    'TOKEN_URL': 'https://id.kiotviet.vn/connect/token',
    'SCOPE': 'PublicApi.Access',
    'GRANT_TYPE': 'client_credentials'
}

# .env file
KIOTVIET_CLIENT_ID=83a5bcbe-3c39-458c-bdd9-128112cef3f7
KIOTVIET_CLIENT_SECRET=3B52F3A9DDE194966DAE2CE0A478B2DEC15254D6
KIOTVIET_RETAILER=kaydencekaiser
```

### **2.3. Authentication Service**
```python
# services/kiotviet_auth.py
import requests
from django.conf import settings
from django.core.cache import cache
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class KiotVietAuthService:
    def __init__(self):
        self.config = settings.KIOTVIET_CONFIG
        self.token_cache_key = 'kiotviet_access_token'
    
    def get_access_token(self):
        """Lấy access token từ cache hoặc request mới"""
        # Kiểm tra cache trước
        cached_token = cache.get(self.token_cache_key)
        if cached_token:
            return cached_token
        
        # Request token mới
        return self._request_new_token()
    
    def _request_new_token(self):
        """Request access token mới từ KiotViet"""
        try:
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {
                'scopes': self.config['SCOPE'],
                'grant_type': self.config['GRANT_TYPE'],
                'client_id': self.config['CLIENT_ID'],
                'client_secret': self.config['CLIENT_SECRET']
            }
            
            response = requests.post(
                self.config['TOKEN_URL'],
                headers=headers,
                data=data,
                timeout=30
            )
            
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data['access_token']
                expires_in = token_data.get('expires_in', 86400)  # Default 24h
                
                # Cache token với thời gian hết hạn
                cache.set(
                    self.token_cache_key,
                    access_token,
                    timeout=expires_in - 300  # Trừ 5 phút để tránh expired
                )
                
                logger.info("KiotViet access token refreshed successfully")
                return access_token
            else:
                logger.error(f"Failed to get KiotViet token: {response.status_code} - {response.text}")
                raise Exception(f"KiotViet authentication failed: {response.text}")
                
        except requests.RequestException as e:
            logger.error(f"KiotViet token request error: {str(e)}")
            raise Exception(f"KiotViet connection error: {str(e)}")
    
    def get_headers(self):
        """Lấy headers chuẩn cho KiotViet API calls"""
        access_token = self.get_access_token()
        return {
            'Authorization': f'Bearer {access_token}',
            'Retailer': self.config['RETAILER'],
            'Content-Type': 'application/json'
        }
    
    def refresh_token(self):
        """Force refresh token"""
        cache.delete(self.token_cache_key)
        return self._request_new_token()
```

---

## **3. Core API Services**

### **3.1. Base API Service**
```python
# services/kiotviet_base.py
import requests
from django.conf import settings
from .kiotviet_auth import KiotVietAuthService
import logging
import time

logger = logging.getLogger(__name__)

class KiotVietBaseService:
    def __init__(self):
        self.auth_service = KiotVietAuthService()
        self.base_url = settings.KIOTVIET_CONFIG['BASE_URL']
        self.max_retries = 3
        self.retry_delay = 1  # seconds
    
    def _make_request(self, method, endpoint, data=None, params=None, retry_count=0):
        """Make HTTP request với retry logic"""
        try:
            headers = self.auth_service.get_headers()
            url = f"{self.base_url}/{endpoint.lstrip('/')}"
            
            response = requests.request(
                method=method,
                url=url,
                headers=headers,
                json=data if method in ['POST', 'PUT', 'PATCH'] else None,
                params=params,
                timeout=30
            )
            
            # Handle rate limiting
            if response.status_code == 429:
                if retry_count < self.max_retries:
                    wait_time = self.retry_delay * (2 ** retry_count)
                    logger.warning(f"Rate limited, waiting {wait_time}s before retry")
                    time.sleep(wait_time)
                    return self._make_request(method, endpoint, data, params, retry_count + 1)
                else:
                    raise Exception("Rate limit exceeded, max retries reached")
            
            # Handle token expiration
            if response.status_code == 401:
                if retry_count < self.max_retries:
                    logger.info("Token expired, refreshing...")
                    self.auth_service.refresh_token()
                    return self._make_request(method, endpoint, data, params, retry_count + 1)
                else:
                    raise Exception("Authentication failed after token refresh")
            
            # Handle success responses
            if 200 <= response.status_code < 300:
                return response.json() if response.content else {}
            
            # Handle other errors
            logger.error(f"KiotViet API error: {response.status_code} - {response.text}")
            raise Exception(f"KiotViet API error: {response.status_code} - {response.text}")
            
        except requests.RequestException as e:
            logger.error(f"KiotViet request error: {str(e)}")
            raise Exception(f"KiotViet connection error: {str(e)}")
    
    def get(self, endpoint, params=None):
        """GET request"""
        return self._make_request('GET', endpoint, params=params)
    
    def post(self, endpoint, data=None):
        """POST request"""
        return self._make_request('POST', endpoint, data=data)
    
    def put(self, endpoint, data=None):
        """PUT request"""
        return self._make_request('PUT', endpoint, data=data)
    
    def delete(self, endpoint):
        """DELETE request"""
        return self._make_request('DELETE', endpoint)
```

### **3.2. Product Sync Service**
```python
# services/kiotviet_products.py
from .kiotviet_base import KiotVietBaseService
from products.models import Product, ProductVariant, Category
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietProductService(KiotVietBaseService):
    
    def sync_categories(self):
        """Đồng bộ danh mục từ KiotViet"""
        try:
            # Lấy danh sách categories với hierarchical data
            response = self.get('categories', params={
                'hierachicalData': True,
                'pageSize': 100
            })
            
            categories_data = response.get('data', [])
            self._process_categories(categories_data)
            
            logger.info(f"Synced {len(categories_data)} categories from KiotViet")
            return True
            
        except Exception as e:
            logger.error(f"Category sync failed: {str(e)}")
            return False
    
    def _process_categories(self, categories_data, parent=None):
        """Xử lý categories theo hierarchy"""
        for cat_data in categories_data:
            category, created = Category.objects.update_or_create(
                kiotviet_id=cat_data['categoryId'],
                defaults={
                    'name': cat_data['categoryName'],
                    'parent': parent,
                    'is_active': True,
                    'last_synced_at': timezone.now()
                }
            )
            
            # Xử lý children categories
            if cat_data.get('children'):
                self._process_categories(cat_data['children'], parent=category)
    
    def sync_products(self, last_modified_from=None):
        """Đồng bộ sản phẩm từ KiotViet"""
        try:
            params = {
                'pageSize': 100,
                'currentItem': 0
            }
            
            if last_modified_from:
                params['lastModifiedFrom'] = last_modified_from.isoformat()
            
            all_products = []
            
            while True:
                response = self.get('products', params=params)
                products_data = response.get('data', [])
                
                if not products_data:
                    break
                
                all_products.extend(products_data)
                
                # Check if there are more pages
                if len(products_data) < params['pageSize']:
                    break
                
                params['currentItem'] += params['pageSize']
            
            # Process products
            synced_count = 0
            for product_data in all_products:
                if self._sync_single_product(product_data):
                    synced_count += 1
            
            logger.info(f"Synced {synced_count} products from KiotViet")
            return synced_count
            
        except Exception as e:
            logger.error(f"Product sync failed: {str(e)}")
            return 0
    
    def _sync_single_product(self, product_data):
        """Đồng bộ một sản phẩm"""
        try:
            # Tìm category
            category = None
            if product_data.get('categoryId'):
                category = Category.objects.filter(
                    kiotviet_id=product_data['categoryId']
                ).first()
            
            # Update hoặc create product
            product, created = Product.objects.update_or_create(
                kiotviet_id=product_data['id'],
                defaults={
                    'name': product_data['name'],
                    'sku': product_data.get('code', ''),
                    'description': product_data.get('description', ''),
                    'price': product_data.get('basePrice', 0),
                    'category': category,
                    'is_active': product_data.get('isActive', True),
                    'last_synced_at': timezone.now()
                }
            )
            
            # Sync inventory if available
            if product_data.get('inventories'):
                self._sync_product_inventory(product, product_data['inventories'])
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to sync product {product_data.get('id')}: {str(e)}")
            return False
    
    def _sync_product_inventory(self, product, inventories_data):
        """Đồng bộ tồn kho sản phẩm"""
        for inventory_data in inventories_data:
            # Tìm hoặc tạo variant
            variant, created = ProductVariant.objects.get_or_create(
                product=product,
                kiotviet_id=inventory_data.get('id'),
                defaults={
                    'name': product.name,
                    'sku': product.sku,
                    'price': product.price
                }
            )
            
            # Update stock
            from inventory.models import ProductStock, Warehouse
            
            warehouse = Warehouse.objects.filter(
                kiotviet_branch_id=inventory_data.get('branchId')
            ).first()
            
            if not warehouse:
                warehouse = Warehouse.objects.filter(is_primary=True).first()
            
            if warehouse:
                stock, created = ProductStock.objects.update_or_create(
                    product_variant=variant,
                    warehouse=warehouse,
                    defaults={
                        'quantity_on_hand': inventory_data.get('onHand', 0),
                        'last_synced_at': timezone.now(),
                        'sync_status': 'success'
                    }
                )
    
    def push_product_to_kiotviet(self, product):
        """Đẩy sản phẩm từ website lên KiotViet"""
        try:
            product_data = {
                'name': product.name,
                'code': product.sku,
                'description': product.description or '',
                'basePrice': float(product.price),
                'categoryId': product.category.kiotviet_id if product.category and product.category.kiotviet_id else None,
                'isActive': product.is_active
            }
            
            if product.kiotviet_id:
                # Update existing product
                response = self.put(f'products/{product.kiotviet_id}', data=product_data)
            else:
                # Create new product
                response = self.post('products', data=product_data)
                if response.get('id'):
                    product.kiotviet_id = response['id']
                    product.save()
            
            logger.info(f"Successfully pushed product {product.name} to KiotViet")
            return True
            
        except Exception as e:
            logger.error(f"Failed to push product {product.name} to KiotViet: {str(e)}")
            return False
```

---

## **4. Order Integration**

### **4.1. Order Sync Service**
```python
# services/kiotviet_orders.py
from .kiotviet_base import KiotVietBaseService
from orders.models import Order, OrderItem
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietOrderService(KiotVietBaseService):
    
    def push_order_to_kiotviet(self, order):
        """Đẩy đơn hàng từ website lên KiotViet"""
        try:
            # Tạo customer trước nếu chưa có
            customer_id = self._get_or_create_customer(order)
            
            # Chuẩn bị dữ liệu đơn hàng
            order_data = {
                'customerId': customer_id,
                'branchId': self._get_default_branch_id(),
                'orderDetails': [],
                'description': f'Website order #{order.id}',
                'orderDate': order.created_at.isoformat(),
                'status': 1  # Pending status
            }
            
            # Thêm items
            for item in order.items.all():
                if item.product and item.product.kiotviet_id:
                    order_data['orderDetails'].append({
                        'productId': item.product.kiotviet_id,
                        'quantity': item.quantity,
                        'price': float(item.unit_price),
                        'discount': 0
                    })
            
            # Gửi lên KiotViet
            response = self.post('orders', data=order_data)
            
            if response.get('id'):
                order.kiotviet_id = response['id']
                order.save()
                
                logger.info(f"Successfully pushed order {order.id} to KiotViet")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to push order {order.id} to KiotViet: {str(e)}")
            return False
    
    def _get_or_create_customer(self, order):
        """Tạo hoặc lấy customer ID từ KiotViet"""
        try:
            # Tìm customer theo email hoặc phone
            customers_response = self.get('customers', params={
                'pageSize': 10
            })
            
            # Tìm customer existing
            for customer in customers_response.get('data', []):
                if (customer.get('email') == order.email or 
                    customer.get('mobile') == order.shipping_phone):
                    return customer['id']
            
            # Tạo customer mới
            customer_data = {
                'name': order.shipping_name,
                'email': order.email if hasattr(order, 'email') else '',
                'mobile': order.shipping_phone,
                'address': order.shipping_address,
                'locationName': order.shipping_city
            }
            
            response = self.post('customers', data=customer_data)
            return response.get('id')
            
        except Exception as e:
            logger.error(f"Failed to create customer for order {order.id}: {str(e)}")
            return None
    
    def _get_default_branch_id(self):
        """Lấy branch ID mặc định"""
        try:
            branches_response = self.get('branches')
            branches = branches_response.get('data', [])
            
            # Tìm branch chính
            for branch in branches:
                if branch.get('isDefault') or branch.get('isPrimary'):
                    return branch['id']
            
            # Fallback: lấy branch đầu tiên
            if branches:
                return branches[0]['id']
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get default branch: {str(e)}")
            return None
    
    def create_invoice_from_order(self, order):
        """Tạo hóa đơn từ đơn hàng khi thanh toán thành công"""
        try:
            if not order.kiotviet_id:
                # Push order first if not exists
                if not self.push_order_to_kiotviet(order):
                    return False
            
            # Tạo invoice data
            invoice_data = {
                'customerId': self._get_or_create_customer(order),
                'branchId': self._get_default_branch_id(),
                'invoiceDetails': [],
                'payments': [{
                    'method': 'Card',  # Simplified payment method
                    'amount': float(order.total_amount)
                }],
                'description': f'Website order #{order.id} - Paid'
            }
            
            # Thêm invoice details
            for item in order.items.all():
                if item.product and item.product.kiotviet_id:
                    invoice_data['invoiceDetails'].append({
                        'productId': item.product.kiotviet_id,
                        'quantity': item.quantity,
                        'price': float(item.unit_price),
                        'discount': 0
                    })
            
            # Tạo invoice
            response = self.post('invoices', data=invoice_data)
            
            if response.get('id'):
                # Lưu invoice ID vào order
                order.kiotviet_invoice_id = response['id']
                order.save()
                
                logger.info(f"Successfully created invoice for order {order.id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to create invoice for order {order.id}: {str(e)}")
            return False
```

---

## **5. Webhook Integration**

### **5.1. Webhook Registration**
```python
# services/kiotviet_webhooks.py
from .kiotviet_base import KiotVietBaseService
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class KiotVietWebhookService(KiotVietBaseService):
    
    def register_webhooks(self):
        """Đăng ký tất cả webhooks cần thiết"""
        webhook_configs = [
            {
                'type': 'product.updated',
                'url': f"{settings.SITE_URL}/api/webhooks/kiotviet/product-updated/",
                'events': ['product.updated', 'product.created', 'product.deleted']
            },
            {
                'type': 'inventory.updated',
                'url': f"{settings.SITE_URL}/api/webhooks/kiotviet/inventory-updated/",
                'events': ['inventory.updated']
            },
            {
                'type': 'order.updated',
                'url': f"{settings.SITE_URL}/api/webhooks/kiotviet/order-updated/",
                'events': ['order.updated', 'order.created']
            }
        ]
        
        registered_count = 0
        for config in webhook_configs:
            if self._register_single_webhook(config):
                registered_count += 1
        
        logger.info(f"Registered {registered_count} webhooks with KiotViet")
        return registered_count
    
    def _register_single_webhook(self, config):
        """Đăng ký một webhook"""
        try:
            webhook_data = {
                'url': config['url'],
                'events': config['events'],
                'isActive': True
            }
            
            response = self.post('webhooks', data=webhook_data)
            
            if response.get('id'):
                logger.info(f"Registered webhook: {config['type']}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to register webhook {config['type']}: {str(e)}")
            return False
    
    def list_webhooks(self):
        """Lấy danh sách webhooks đã đăng ký"""
        try:
            response = self.get('webhooks')
            return response.get('data', [])
        except Exception as e:
            logger.error(f"Failed to list webhooks: {str(e)}")
            return []
    
    def unregister_webhook(self, webhook_id):
        """Hủy đăng ký webhook"""
        try:
            response = self.delete(f'webhooks/{webhook_id}')
            logger.info(f"Unregistered webhook: {webhook_id}")
            return True
        except Exception as e:
            logger.error(f"Failed to unregister webhook {webhook_id}: {str(e)}")
            return False
```

### **5.2. Enhanced Webhook Handlers**
```python
# views/kiotviet_webhooks.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
import json
import logging
import hmac
import hashlib
from django.conf import settings

logger = logging.getLogger(__name__)

def verify_webhook_signature(request):
    """Xác thực webhook signature từ KiotViet"""
    try:
        signature = request.headers.get('X-KiotViet-Signature')
        if not signature:
            return False

        # Tính toán expected signature
        secret = settings.KIOTVIET_CONFIG.get('WEBHOOK_SECRET', '')
        expected_signature = hmac.new(
            secret.encode('utf-8'),
            request.body,
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(signature, expected_signature)
    except Exception as e:
        logger.error(f"Webhook signature verification failed: {str(e)}")
        return False

@csrf_exempt
@require_http_methods(["POST"])
def product_updated_webhook(request):
    """Xử lý webhook khi sản phẩm được cập nhật"""
    if not verify_webhook_signature(request):
        return JsonResponse({'status': 'error', 'message': 'Invalid signature'}, status=401)

    try:
        payload = json.loads(request.body)

        # Xử lý event
        event_type = payload.get('eventType')
        data = payload.get('data', {})

        if event_type == 'product.updated':
            _handle_product_updated(data)
        elif event_type == 'product.created':
            _handle_product_created(data)
        elif event_type == 'product.deleted':
            _handle_product_deleted(data)

        return JsonResponse({'status': 'success'})

    except Exception as e:
        logger.error(f"Product webhook error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def inventory_updated_webhook(request):
    """Xử lý webhook khi tồn kho được cập nhật"""
    if not verify_webhook_signature(request):
        return JsonResponse({'status': 'error', 'message': 'Invalid signature'}, status=401)

    try:
        payload = json.loads(request.body)
        data = payload.get('data', {})

        _handle_inventory_updated(data)

        return JsonResponse({'status': 'success'})

    except Exception as e:
        logger.error(f"Inventory webhook error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def order_updated_webhook(request):
    """Xử lý webhook khi đơn hàng được cập nhật"""
    if not verify_webhook_signature(request):
        return JsonResponse({'status': 'error', 'message': 'Invalid signature'}, status=401)

    try:
        payload = json.loads(request.body)
        data = payload.get('data', {})

        _handle_order_updated(data)

        return JsonResponse({'status': 'success'})

    except Exception as e:
        logger.error(f"Order webhook error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def invoice_updated_webhook(request):
    """Xử lý webhook khi hóa đơn được cập nhật"""
    if not verify_webhook_signature(request):
        return JsonResponse({'status': 'error', 'message': 'Invalid signature'}, status=401)

    try:
        payload = json.loads(request.body)
        data = payload.get('data', {})

        _handle_invoice_updated(data)

        return JsonResponse({'status': 'success'})

    except Exception as e:
        logger.error(f"Invoice webhook error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def customer_updated_webhook(request):
    """Xử lý webhook khi khách hàng được cập nhật"""
    if not verify_webhook_signature(request):
        return JsonResponse({'status': 'error', 'message': 'Invalid signature'}, status=401)

    try:
        payload = json.loads(request.body)
        data = payload.get('data', {})

        _handle_customer_updated(data)

        return JsonResponse({'status': 'success'})

    except Exception as e:
        logger.error(f"Customer webhook error: {str(e)}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

# Event Handlers
def _handle_product_updated(data):
    """Xử lý khi sản phẩm được cập nhật"""
    from products.models import Product
    from services.kiotviet_products import KiotVietProductService

    product_id = data.get('id')
    if not product_id:
        return

    try:
        # Sync lại sản phẩm từ KiotViet
        service = KiotVietProductService()
        product_response = service.get(f'products/{product_id}')

        if product_response:
            service._sync_single_product(product_response)
            logger.info(f"Updated product {product_id} from webhook")

    except Exception as e:
        logger.error(f"Failed to handle product update webhook: {str(e)}")

def _handle_product_created(data):
    """Xử lý khi sản phẩm được tạo mới"""
    _handle_product_updated(data)  # Same logic

def _handle_product_deleted(data):
    """Xử lý khi sản phẩm được xóa"""
    from products.models import Product

    product_id = data.get('id')
    if not product_id:
        return

    try:
        product = Product.objects.filter(kiotviet_id=product_id).first()
        if product:
            product.is_active = False
            product.save()
            logger.info(f"Deactivated product {product_id} from webhook")

    except Exception as e:
        logger.error(f"Failed to handle product delete webhook: {str(e)}")

def _handle_inventory_updated(data):
    """Xử lý khi tồn kho được cập nhật"""
    from inventory.models import ProductStock, StockMovement
    from products.models import ProductVariant

    try:
        product_id = data.get('productId')
        branch_id = data.get('branchId')
        on_hand = data.get('onHand', 0)

        # Tìm variant và stock tương ứng
        variant = ProductVariant.objects.filter(
            product__kiotviet_id=product_id
        ).first()

        if variant:
            stock = ProductStock.objects.filter(
                product_variant=variant,
                warehouse__kiotviet_branch_id=branch_id
            ).first()

            if stock:
                old_quantity = stock.quantity_on_hand
                stock.quantity_on_hand = on_hand
                stock.save()

                # Tạo stock movement
                if old_quantity != on_hand:
                    StockMovement.objects.create(
                        product_stock=stock,
                        movement_type='adjustment',
                        quantity_before=old_quantity,
                        quantity_change=on_hand - old_quantity,
                        quantity_after=on_hand,
                        reference_type='kiotviet_webhook',
                        notes=f"Updated from KiotViet webhook"
                    )

                logger.info(f"Updated inventory for product {product_id}: {old_quantity} -> {on_hand}")

    except Exception as e:
        logger.error(f"Failed to handle inventory update webhook: {str(e)}")

def _handle_order_updated(data):
    """Xử lý khi đơn hàng được cập nhật"""
    from orders.models import Order

    order_id = data.get('id')
    status = data.get('status')

    try:
        order = Order.objects.filter(kiotviet_id=order_id).first()
        if order:
            # Map KiotViet status to local status
            status_mapping = {
                1: 'pending',
                2: 'confirmed',
                3: 'processing',
                4: 'completed',
                5: 'cancelled'
            }

            local_status = status_mapping.get(status, order.status)
            if order.status != local_status:
                order.status = local_status
                order.save()

                logger.info(f"Updated order {order_id} status to {local_status}")

    except Exception as e:
        logger.error(f"Failed to handle order update webhook: {str(e)}")

def _handle_invoice_updated(data):
    """Xử lý khi hóa đơn được cập nhật"""
    from orders.models import Order

    invoice_id = data.get('id')
    status = data.get('status')

    try:
        order = Order.objects.filter(kiotviet_invoice_id=invoice_id).first()
        if order and status == 4:  # Completed
            order.payment_status = 'paid'
            order.save()

            logger.info(f"Updated order payment status for invoice {invoice_id}")

    except Exception as e:
        logger.error(f"Failed to handle invoice update webhook: {str(e)}")

def _handle_customer_updated(data):
    """Xử lý khi khách hàng được cập nhật"""
    from customers.models import Customer
    from services.kiotviet_customers import KiotVietCustomerService

    customer_id = data.get('id')
    if not customer_id:
        return

    try:
        service = KiotVietCustomerService()
        customer_response = service.get(f'customers/{customer_id}')

        if customer_response:
            service._sync_single_customer(customer_response)
            logger.info(f"Updated customer {customer_id} from webhook")

    except Exception as e:
        logger.error(f"Failed to handle customer update webhook: {str(e)}")
```

---

## **6. Additional API Services**

### **6.1. Customer Management Service**
```python
# services/kiotviet_customers.py
from .kiotviet_base import KiotVietBaseService
from customers.models import Customer, CustomerGroup
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietCustomerService(KiotVietBaseService):

    def sync_customers(self, last_modified_from=None):
        """Đồng bộ khách hàng từ KiotViet"""
        try:
            params = {
                'pageSize': 100,
                'currentItem': 0
            }

            if last_modified_from:
                params['lastModifiedFrom'] = last_modified_from.isoformat()

            all_customers = []

            while True:
                response = self.get('customers', params=params)
                customers_data = response.get('data', [])

                if not customers_data:
                    break

                all_customers.extend(customers_data)

                if len(customers_data) < params['pageSize']:
                    break

                params['currentItem'] += params['pageSize']

            synced_count = 0
            for customer_data in all_customers:
                if self._sync_single_customer(customer_data):
                    synced_count += 1

            logger.info(f"Synced {synced_count} customers from KiotViet")
            return synced_count

        except Exception as e:
            logger.error(f"Customer sync failed: {str(e)}")
            return 0

    def _sync_single_customer(self, customer_data):
        """Đồng bộ một khách hàng"""
        try:
            # Tìm customer group
            customer_group = None
            if customer_data.get('customerGroupId'):
                customer_group = CustomerGroup.objects.filter(
                    kiotviet_id=customer_data['customerGroupId']
                ).first()

            customer, created = Customer.objects.update_or_create(
                kiotviet_id=customer_data['id'],
                defaults={
                    'name': customer_data.get('name', ''),
                    'email': customer_data.get('email', ''),
                    'phone': customer_data.get('mobile', ''),
                    'address': customer_data.get('address', ''),
                    'city': customer_data.get('locationName', ''),
                    'customer_group': customer_group,
                    'total_debt': customer_data.get('totalDebt', 0),
                    'total_revenue': customer_data.get('totalRevenue', 0),
                    'last_synced_at': timezone.now()
                }
            )

            return True

        except Exception as e:
            logger.error(f"Failed to sync customer {customer_data.get('id')}: {str(e)}")
            return False

    def push_customer_to_kiotviet(self, customer):
        """Đẩy khách hàng từ website lên KiotViet"""
        try:
            customer_data = {
                'name': customer.name,
                'email': customer.email or '',
                'mobile': customer.phone or '',
                'address': customer.address or '',
                'locationName': customer.city or ''
            }

            if customer.customer_group and customer.customer_group.kiotviet_id:
                customer_data['customerGroupId'] = customer.customer_group.kiotviet_id

            if customer.kiotviet_id:
                # Update existing customer
                response = self.put(f'customers/{customer.kiotviet_id}', data=customer_data)
            else:
                # Create new customer
                response = self.post('customers', data=customer_data)
                if response.get('id'):
                    customer.kiotviet_id = response['id']
                    customer.save()

            logger.info(f"Successfully pushed customer {customer.name} to KiotViet")
            return True

        except Exception as e:
            logger.error(f"Failed to push customer {customer.name} to KiotViet: {str(e)}")
            return False

    def sync_customer_groups(self):
        """Đồng bộ nhóm khách hàng từ KiotViet"""
        try:
            response = self.get('customerGroups')
            groups_data = response.get('data', [])

            for group_data in groups_data:
                CustomerGroup.objects.update_or_create(
                    kiotviet_id=group_data['id'],
                    defaults={
                        'name': group_data['name'],
                        'discount_percent': group_data.get('discount', 0),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(groups_data)} customer groups from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Customer groups sync failed: {str(e)}")
            return False
```

### **6.2. Branch & User Management Service**
```python
# services/kiotviet_branches.py
from .kiotviet_base import KiotVietBaseService
from inventory.models import Warehouse
from users.models import User, UserProfile
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietBranchService(KiotVietBaseService):

    def sync_branches(self):
        """Đồng bộ chi nhánh từ KiotViet"""
        try:
            response = self.get('branches')
            branches_data = response.get('data', [])

            for branch_data in branches_data:
                warehouse, created = Warehouse.objects.update_or_create(
                    kiotviet_branch_id=branch_data['id'],
                    defaults={
                        'name': branch_data['branchName'],
                        'code': branch_data.get('code', f"KV_{branch_data['id']}"),
                        'address': branch_data.get('address', ''),
                        'is_active': branch_data.get('isActive', True),
                        'is_primary': branch_data.get('isDefault', False),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(branches_data)} branches from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Branch sync failed: {str(e)}")
            return False

    def sync_users(self):
        """Đồng bộ người dùng từ KiotViet"""
        try:
            response = self.get('users')
            users_data = response.get('data', [])

            for user_data in users_data:
                # Chỉ sync users có email
                if not user_data.get('email'):
                    continue

                user, created = User.objects.update_or_create(
                    email=user_data['email'],
                    defaults={
                        'username': user_data.get('userName', user_data['email']),
                        'first_name': user_data.get('givenName', ''),
                        'last_name': user_data.get('familyName', ''),
                        'is_active': user_data.get('isActive', True)
                    }
                )

                # Update profile
                profile, created = UserProfile.objects.update_or_create(
                    user=user,
                    defaults={
                        'kiotviet_id': user_data['id'],
                        'phone': user_data.get('mobile', ''),
                        'role': user_data.get('role', 'staff'),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(users_data)} users from KiotViet")
            return True

        except Exception as e:
            logger.error(f"User sync failed: {str(e)}")
            return False

    def get_bank_accounts(self):
        """Lấy danh sách tài khoản ngân hàng"""
        try:
            response = self.get('bankAccounts')
            return response.get('data', [])
        except Exception as e:
            logger.error(f"Failed to get bank accounts: {str(e)}")
            return []
```

### **6.3. Purchase Order & Transfer Service**
```python
# services/kiotviet_purchase.py
from .kiotviet_base import KiotVietBaseService
from inventory.models import PurchaseOrder, PurchaseOrderItem, StockTransfer
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietPurchaseService(KiotVietBaseService):

    def sync_purchase_orders(self, last_modified_from=None):
        """Đồng bộ phiếu nhập hàng từ KiotViet"""
        try:
            params = {
                'pageSize': 100,
                'currentItem': 0
            }

            if last_modified_from:
                params['lastModifiedFrom'] = last_modified_from.isoformat()

            response = self.get('purchaseOrders', params=params)
            orders_data = response.get('data', [])

            synced_count = 0
            for order_data in orders_data:
                if self._sync_single_purchase_order(order_data):
                    synced_count += 1

            logger.info(f"Synced {synced_count} purchase orders from KiotViet")
            return synced_count

        except Exception as e:
            logger.error(f"Purchase order sync failed: {str(e)}")
            return 0

    def _sync_single_purchase_order(self, order_data):
        """Đồng bộ một phiếu nhập hàng"""
        try:
            from suppliers.models import Supplier

            # Tìm supplier
            supplier = None
            if order_data.get('supplierId'):
                supplier = Supplier.objects.filter(
                    kiotviet_id=order_data['supplierId']
                ).first()

            # Tìm warehouse
            warehouse = None
            if order_data.get('branchId'):
                warehouse = Warehouse.objects.filter(
                    kiotviet_branch_id=order_data['branchId']
                ).first()

            purchase_order, created = PurchaseOrder.objects.update_or_create(
                kiotviet_id=order_data['id'],
                defaults={
                    'po_number': order_data.get('code', ''),
                    'supplier': supplier,
                    'warehouse': warehouse,
                    'status': self._map_purchase_status(order_data.get('status')),
                    'order_date': timezone.datetime.fromisoformat(
                        order_data['createdDate'].replace('Z', '+00:00')
                    ).date(),
                    'total_amount': order_data.get('total', 0),
                    'notes': order_data.get('description', ''),
                    'last_synced_at': timezone.now()
                }
            )

            # Sync purchase order items
            if order_data.get('purchaseOrderDetails'):
                self._sync_purchase_order_items(purchase_order, order_data['purchaseOrderDetails'])

            return True

        except Exception as e:
            logger.error(f"Failed to sync purchase order {order_data.get('id')}: {str(e)}")
            return False

    def _map_purchase_status(self, kiotviet_status):
        """Map KiotViet status to local status"""
        status_mapping = {
            1: 'draft',
            2: 'confirmed',
            3: 'partial',
            4: 'completed',
            5: 'cancelled'
        }
        return status_mapping.get(kiotviet_status, 'draft')

    def sync_transfers(self, last_modified_from=None):
        """Đồng bộ phiếu chuyển hàng từ KiotViet"""
        try:
            params = {
                'pageSize': 100,
                'currentItem': 0
            }

            if last_modified_from:
                params['lastModifiedFrom'] = last_modified_from.isoformat()

            response = self.get('transfers', params=params)
            transfers_data = response.get('data', [])

            synced_count = 0
            for transfer_data in transfers_data:
                if self._sync_single_transfer(transfer_data):
                    synced_count += 1

            logger.info(f"Synced {synced_count} transfers from KiotViet")
            return synced_count

        except Exception as e:
            logger.error(f"Transfer sync failed: {str(e)}")
            return 0

    def _sync_single_transfer(self, transfer_data):
        """Đồng bộ một phiếu chuyển hàng"""
        try:
            # Tìm source và destination warehouses
            source_warehouse = Warehouse.objects.filter(
                kiotviet_branch_id=transfer_data.get('fromBranchId')
            ).first()

            destination_warehouse = Warehouse.objects.filter(
                kiotviet_branch_id=transfer_data.get('toBranchId')
            ).first()

            if not source_warehouse or not destination_warehouse:
                return False

            transfer, created = StockTransfer.objects.update_or_create(
                kiotviet_id=transfer_data['id'],
                defaults={
                    'transfer_number': transfer_data.get('code', ''),
                    'source_warehouse': source_warehouse,
                    'destination_warehouse': destination_warehouse,
                    'status': self._map_transfer_status(transfer_data.get('status')),
                    'transfer_date': timezone.datetime.fromisoformat(
                        transfer_data['createdDate'].replace('Z', '+00:00')
                    ).date(),
                    'notes': transfer_data.get('description', ''),
                    'last_synced_at': timezone.now()
                }
            )

            return True

        except Exception as e:
            logger.error(f"Failed to sync transfer {transfer_data.get('id')}: {str(e)}")
            return False

    def _map_transfer_status(self, kiotviet_status):
        """Map KiotViet transfer status to local status"""
        status_mapping = {
            1: 'draft',
            2: 'confirmed',
            3: 'in_transit',
            4: 'completed',
            5: 'cancelled'
        }
        return status_mapping.get(kiotviet_status, 'draft')
```

---

### **6.4. Price List & Sales Channel Service**
```python
# services/kiotviet_pricing.py
from .kiotviet_base import KiotVietBaseService
from products.models import Product, ProductVariant, PriceList, SalesChannel
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietPricingService(KiotVietBaseService):

    def sync_price_lists(self):
        """Đồng bộ bảng giá từ KiotViet"""
        try:
            response = self.get('priceLists')
            price_lists_data = response.get('data', [])

            for price_list_data in price_lists_data:
                price_list, created = PriceList.objects.update_or_create(
                    kiotviet_id=price_list_data['id'],
                    defaults={
                        'name': price_list_data['name'],
                        'is_active': price_list_data.get('isActive', True),
                        'is_default': price_list_data.get('isDefault', False),
                        'last_synced_at': timezone.now()
                    }
                )

                # Sync price list details
                if price_list_data.get('priceListDetails'):
                    self._sync_price_list_details(price_list, price_list_data['priceListDetails'])

            logger.info(f"Synced {len(price_lists_data)} price lists from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Price list sync failed: {str(e)}")
            return False

    def _sync_price_list_details(self, price_list, details_data):
        """Đồng bộ chi tiết bảng giá"""
        for detail_data in details_data:
            try:
                # Tìm product variant
                variant = ProductVariant.objects.filter(
                    product__kiotviet_id=detail_data.get('productId')
                ).first()

                if variant:
                    # Update variant price for this price list
                    variant.price_lists.update_or_create(
                        price_list=price_list,
                        defaults={
                            'price': detail_data.get('price', 0),
                            'last_updated': timezone.now()
                        }
                    )
            except Exception as e:
                logger.error(f"Failed to sync price detail: {str(e)}")

    def sync_sales_channels(self):
        """Đồng bộ kênh bán hàng từ KiotViet"""
        try:
            response = self.get('salesChannels')
            channels_data = response.get('data', [])

            for channel_data in channels_data:
                SalesChannel.objects.update_or_create(
                    kiotviet_id=channel_data['id'],
                    defaults={
                        'name': channel_data['name'],
                        'code': channel_data.get('code', ''),
                        'is_active': channel_data.get('isActive', True),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(channels_data)} sales channels from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Sales channel sync failed: {str(e)}")
            return False
```

### **6.5. Voucher & Coupon Service**
```python
# services/kiotviet_promotions.py
from .kiotviet_base import KiotVietBaseService
from promotions.models import Voucher, VoucherBatch, Coupon
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietPromotionService(KiotVietBaseService):

    def sync_voucher_batches(self):
        """Đồng bộ đợt phát hành voucher từ KiotViet"""
        try:
            response = self.get('voucherBatches')
            batches_data = response.get('data', [])

            for batch_data in batches_data:
                batch, created = VoucherBatch.objects.update_or_create(
                    kiotviet_id=batch_data['id'],
                    defaults={
                        'name': batch_data['name'],
                        'description': batch_data.get('description', ''),
                        'start_date': timezone.datetime.fromisoformat(
                            batch_data['startDate'].replace('Z', '+00:00')
                        ).date() if batch_data.get('startDate') else None,
                        'end_date': timezone.datetime.fromisoformat(
                            batch_data['endDate'].replace('Z', '+00:00')
                        ).date() if batch_data.get('endDate') else None,
                        'is_active': batch_data.get('isActive', True),
                        'last_synced_at': timezone.now()
                    }
                )

                # Sync vouchers in this batch
                self.sync_vouchers_in_batch(batch)

            logger.info(f"Synced {len(batches_data)} voucher batches from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Voucher batch sync failed: {str(e)}")
            return False

    def sync_vouchers_in_batch(self, batch):
        """Đồng bộ vouchers trong một batch"""
        try:
            response = self.get(f'voucherBatches/{batch.kiotviet_id}/vouchers')
            vouchers_data = response.get('data', [])

            for voucher_data in vouchers_data:
                Voucher.objects.update_or_create(
                    kiotviet_id=voucher_data['id'],
                    defaults={
                        'batch': batch,
                        'code': voucher_data['code'],
                        'value': voucher_data.get('value', 0),
                        'discount_type': self._map_discount_type(voucher_data.get('discountType')),
                        'min_order_value': voucher_data.get('minOrderValue', 0),
                        'max_discount': voucher_data.get('maxDiscount', 0),
                        'usage_limit': voucher_data.get('usageLimit', 1),
                        'used_count': voucher_data.get('usedCount', 0),
                        'is_active': voucher_data.get('isActive', True),
                        'last_synced_at': timezone.now()
                    }
                )

            return True

        except Exception as e:
            logger.error(f"Voucher sync failed for batch {batch.kiotviet_id}: {str(e)}")
            return False

    def _map_discount_type(self, kiotviet_type):
        """Map KiotViet discount type to local type"""
        type_mapping = {
            1: 'percentage',
            2: 'fixed_amount'
        }
        return type_mapping.get(kiotviet_type, 'percentage')

    def create_voucher_in_kiotviet(self, voucher):
        """Tạo voucher trong KiotViet"""
        try:
            voucher_data = {
                'batchId': voucher.batch.kiotviet_id,
                'code': voucher.code,
                'value': float(voucher.value),
                'discountType': 1 if voucher.discount_type == 'percentage' else 2,
                'minOrderValue': float(voucher.min_order_value),
                'maxDiscount': float(voucher.max_discount),
                'usageLimit': voucher.usage_limit,
                'isActive': voucher.is_active
            }

            response = self.post('vouchers', data=voucher_data)

            if response.get('id'):
                voucher.kiotviet_id = response['id']
                voucher.save()

                logger.info(f"Created voucher {voucher.code} in KiotViet")
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to create voucher {voucher.code} in KiotViet: {str(e)}")
            return False

    def update_coupon_status(self, coupon_code, status):
        """Cập nhật trạng thái coupon trong KiotViet"""
        try:
            # Tìm coupon trong KiotViet
            response = self.get('coupons', params={'code': coupon_code})
            coupons = response.get('data', [])

            if not coupons:
                return False

            coupon_id = coupons[0]['id']

            # Cập nhật status
            update_data = {
                'status': status  # 1: active, 2: used, 3: expired, 4: cancelled
            }

            response = self.put(f'coupons/{coupon_id}/status', data=update_data)

            logger.info(f"Updated coupon {coupon_code} status to {status}")
            return True

        except Exception as e:
            logger.error(f"Failed to update coupon {coupon_code} status: {str(e)}")
            return False
```

### **6.6. Supplier & Brand Service**
```python
# services/kiotviet_suppliers.py
from .kiotviet_base import KiotVietBaseService
from suppliers.models import Supplier, Brand
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietSupplierService(KiotVietBaseService):

    def sync_suppliers(self):
        """Đồng bộ nhà cung cấp từ KiotViet"""
        try:
            response = self.get('suppliers')
            suppliers_data = response.get('data', [])

            for supplier_data in suppliers_data:
                Supplier.objects.update_or_create(
                    kiotviet_id=supplier_data['id'],
                    defaults={
                        'name': supplier_data['name'],
                        'code': supplier_data.get('code', ''),
                        'email': supplier_data.get('email', ''),
                        'phone': supplier_data.get('mobile', ''),
                        'address': supplier_data.get('address', ''),
                        'city': supplier_data.get('locationName', ''),
                        'tax_code': supplier_data.get('taxCode', ''),
                        'contact_person': supplier_data.get('contactPerson', ''),
                        'total_debt': supplier_data.get('totalDebt', 0),
                        'is_active': supplier_data.get('isActive', True),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(suppliers_data)} suppliers from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Supplier sync failed: {str(e)}")
            return False

    def sync_brands(self):
        """Đồng bộ thương hiệu từ KiotViet"""
        try:
            response = self.get('brands')
            brands_data = response.get('data', [])

            for brand_data in brands_data:
                Brand.objects.update_or_create(
                    kiotviet_id=brand_data['id'],
                    defaults={
                        'name': brand_data['name'],
                        'description': brand_data.get('description', ''),
                        'is_active': brand_data.get('isActive', True),
                        'last_synced_at': timezone.now()
                    }
                )

            logger.info(f"Synced {len(brands_data)} brands from KiotViet")
            return True

        except Exception as e:
            logger.error(f"Brand sync failed: {str(e)}")
            return False

    def push_supplier_to_kiotviet(self, supplier):
        """Đẩy nhà cung cấp từ website lên KiotViet"""
        try:
            supplier_data = {
                'name': supplier.name,
                'code': supplier.code or '',
                'email': supplier.email or '',
                'mobile': supplier.phone or '',
                'address': supplier.address or '',
                'locationName': supplier.city or '',
                'taxCode': supplier.tax_code or '',
                'contactPerson': supplier.contact_person or ''
            }

            if supplier.kiotviet_id:
                # Update existing supplier
                response = self.put(f'suppliers/{supplier.kiotviet_id}', data=supplier_data)
            else:
                # Create new supplier
                response = self.post('suppliers', data=supplier_data)
                if response.get('id'):
                    supplier.kiotviet_id = response['id']
                    supplier.save()

            logger.info(f"Successfully pushed supplier {supplier.name} to KiotViet")
            return True

        except Exception as e:
            logger.error(f"Failed to push supplier {supplier.name} to KiotViet: {str(e)}")
            return False
```

---

## **7. Inventory Sync Management**

### **7.1. Real-time Inventory Sync**
```python
# services/kiotviet_inventory.py
from .kiotviet_base import KiotVietBaseService
from inventory.models import ProductStock, StockMovement, Warehouse
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

class KiotVietInventoryService(KiotVietBaseService):

    def sync_all_inventory(self):
        """Đồng bộ toàn bộ tồn kho từ KiotViet"""
        try:
            # Lấy danh sách tất cả sản phẩm có inventory
            response = self.get('products', params={
                'pageSize': 100,
                'includeInventory': True
            })

            products_data = response.get('data', [])
            synced_count = 0

            for product_data in products_data:
                if product_data.get('inventories'):
                    if self._sync_product_inventory(product_data):
                        synced_count += 1

            logger.info(f"Synced inventory for {synced_count} products")
            return synced_count

        except Exception as e:
            logger.error(f"Inventory sync failed: {str(e)}")
            return 0

    def _sync_product_inventory(self, product_data):
        """Đồng bộ tồn kho cho một sản phẩm"""
        try:
            from products.models import Product, ProductVariant

            # Tìm product trong hệ thống
            product = Product.objects.filter(
                kiotviet_id=product_data['id']
            ).first()

            if not product:
                return False

            # Lấy variant chính
            variant = product.variants.first()
            if not variant:
                variant = ProductVariant.objects.create(
                    product=product,
                    name=product.name,
                    sku=product.sku,
                    price=product.price
                )

            # Sync inventory cho từng branch
            for inventory_data in product_data['inventories']:
                self._update_stock_from_kiotviet(variant, inventory_data)

            return True

        except Exception as e:
            logger.error(f"Failed to sync inventory for product {product_data.get('id')}: {str(e)}")
            return False

    def _update_stock_from_kiotviet(self, variant, inventory_data):
        """Cập nhật stock từ KiotViet inventory data"""
        try:
            # Tìm warehouse tương ứng
            warehouse = Warehouse.objects.filter(
                kiotviet_branch_id=inventory_data.get('branchId')
            ).first()

            if not warehouse:
                # Tạo warehouse mới nếu chưa có
                warehouse = Warehouse.objects.create(
                    name=f"KiotViet Branch {inventory_data.get('branchId')}",
                    code=f"KV_{inventory_data.get('branchId')}",
                    kiotviet_branch_id=inventory_data.get('branchId'),
                    is_active=True
                )

            # Lấy stock hiện tại
            stock, created = ProductStock.objects.get_or_create(
                product_variant=variant,
                warehouse=warehouse,
                defaults={
                    'quantity_on_hand': 0,
                    'quantity_reserved': 0,
                    'reorder_point': 5,
                    'maximum_stock': 100
                }
            )

            # Cập nhật quantity
            old_quantity = stock.quantity_on_hand
            new_quantity = inventory_data.get('onHand', 0)

            if old_quantity != new_quantity:
                # Tạo stock movement
                StockMovement.objects.create(
                    product_stock=stock,
                    movement_type='adjustment',
                    quantity_before=old_quantity,
                    quantity_change=new_quantity - old_quantity,
                    quantity_after=new_quantity,
                    reference_type='kiotviet_sync',
                    reference_id=inventory_data.get('id'),
                    notes=f"Synced from KiotViet at {timezone.now()}",
                    kiotviet_transaction_id=inventory_data.get('lastTransactionId')
                )

                # Cập nhật stock
                stock.quantity_on_hand = new_quantity
                stock.last_synced_at = timezone.now()
                stock.sync_status = 'success'
                stock.save()

                logger.info(f"Updated stock for {variant.product.name}: {old_quantity} -> {new_quantity}")

        except Exception as e:
            logger.error(f"Failed to update stock: {str(e)}")

    def push_stock_adjustment_to_kiotviet(self, stock_movement):
        """Đẩy điều chỉnh tồn kho lên KiotViet"""
        try:
            if stock_movement.movement_type not in ['adjustment', 'purchase', 'sale']:
                return False

            # Chuẩn bị dữ liệu
            adjustment_data = {
                'branchId': stock_movement.product_stock.warehouse.kiotviet_branch_id,
                'description': stock_movement.notes or f'Stock adjustment from website',
                'stockAdjustmentDetails': [{
                    'productId': stock_movement.product_stock.product_variant.product.kiotviet_id,
                    'adjustQuantity': stock_movement.quantity_change,
                    'reason': 'Website sync'
                }]
            }

            # Gửi lên KiotViet
            response = self.post('stock-adjustments', data=adjustment_data)

            if response.get('id'):
                stock_movement.kiotviet_transaction_id = response['id']
                stock_movement.save()

                logger.info(f"Pushed stock adjustment to KiotViet: {response['id']}")
                return True

            return False

        except Exception as e:
            logger.error(f"Failed to push stock adjustment: {str(e)}")
            return False
```

### **6.2. Scheduled Sync Tasks**
```python
# tasks/kiotviet_sync.py
from celery import shared_task
from services.kiotviet_products import KiotVietProductService
from services.kiotviet_inventory import KiotVietInventoryService
from services.kiotviet_orders import KiotVietOrderService
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3)
def sync_products_from_kiotviet(self, last_modified_hours=24):
    """Đồng bộ sản phẩm từ KiotViet (chạy hàng ngày)"""
    try:
        service = KiotVietProductService()

        # Sync từ 24 giờ trước
        last_modified_from = timezone.now() - timedelta(hours=last_modified_hours)

        synced_count = service.sync_products(last_modified_from)

        logger.info(f"Synced {synced_count} products from KiotViet")
        return {'status': 'success', 'synced_count': synced_count}

    except Exception as e:
        logger.error(f"Product sync task failed: {str(e)}")

        # Retry with exponential backoff
        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        return {'status': 'failed', 'error': str(e)}

@shared_task(bind=True, max_retries=3)
def sync_inventory_from_kiotviet(self):
    """Đồng bộ tồn kho từ KiotViet (chạy mỗi 30 phút)"""
    try:
        service = KiotVietInventoryService()
        synced_count = service.sync_all_inventory()

        logger.info(f"Synced inventory for {synced_count} products")
        return {'status': 'success', 'synced_count': synced_count}

    except Exception as e:
        logger.error(f"Inventory sync task failed: {str(e)}")

        if self.request.retries < self.max_retries:
            raise self.retry(countdown=30 * (2 ** self.request.retries))

        return {'status': 'failed', 'error': str(e)}

@shared_task
def push_pending_orders_to_kiotviet():
    """Đẩy các đơn hàng chưa sync lên KiotViet"""
    try:
        from orders.models import Order

        # Lấy các đơn hàng chưa có kiotviet_id
        pending_orders = Order.objects.filter(
            kiotviet_id__isnull=True,
            status__in=['confirmed', 'processing'],
            created_at__gte=timezone.now() - timedelta(days=7)
        )

        service = KiotVietOrderService()
        pushed_count = 0

        for order in pending_orders:
            if service.push_order_to_kiotviet(order):
                pushed_count += 1

        logger.info(f"Pushed {pushed_count} orders to KiotViet")
        return {'status': 'success', 'pushed_count': pushed_count}

    except Exception as e:
        logger.error(f"Order push task failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}

# Comprehensive Sync Tasks
@shared_task(bind=True, max_retries=3)
def sync_customers_from_kiotviet(self, last_modified_hours=24):
    """Đồng bộ khách hàng từ KiotViet"""
    try:
        from services.kiotviet_customers import KiotVietCustomerService

        service = KiotVietCustomerService()
        last_modified_from = timezone.now() - timedelta(hours=last_modified_hours)

        synced_count = service.sync_customers(last_modified_from)

        logger.info(f"Synced {synced_count} customers from KiotViet")
        return {'status': 'success', 'synced_count': synced_count}

    except Exception as e:
        logger.error(f"Customer sync task failed: {str(e)}")

        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        return {'status': 'failed', 'error': str(e)}

@shared_task(bind=True, max_retries=3)
def sync_purchase_orders_from_kiotviet(self, last_modified_hours=24):
    """Đồng bộ phiếu nhập hàng từ KiotViet"""
    try:
        from services.kiotviet_purchase import KiotVietPurchaseService

        service = KiotVietPurchaseService()
        last_modified_from = timezone.now() - timedelta(hours=last_modified_hours)

        synced_count = service.sync_purchase_orders(last_modified_from)

        logger.info(f"Synced {synced_count} purchase orders from KiotViet")
        return {'status': 'success', 'synced_count': synced_count}

    except Exception as e:
        logger.error(f"Purchase order sync task failed: {str(e)}")

        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        return {'status': 'failed', 'error': str(e)}

@shared_task(bind=True, max_retries=3)
def sync_suppliers_and_brands(self):
    """Đồng bộ nhà cung cấp và thương hiệu từ KiotViet"""
    try:
        from services.kiotviet_suppliers import KiotVietSupplierService

        service = KiotVietSupplierService()

        suppliers_synced = service.sync_suppliers()
        brands_synced = service.sync_brands()

        logger.info(f"Synced suppliers and brands from KiotViet")
        return {
            'status': 'success',
            'suppliers_synced': suppliers_synced,
            'brands_synced': brands_synced
        }

    except Exception as e:
        logger.error(f"Supplier/brand sync task failed: {str(e)}")

        if self.request.retries < self.max_retries:
            raise self.retry(countdown=60 * (2 ** self.request.retries))

        return {'status': 'failed', 'error': str(e)}

@shared_task
def create_invoices_for_paid_orders():
    """Tạo hóa đơn cho các đơn hàng đã thanh toán"""
    try:
        from orders.models import Order
        from services.kiotviet_orders import KiotVietOrderService

        # Lấy các đơn hàng đã thanh toán nhưng chưa có invoice
        paid_orders = Order.objects.filter(
            payment_status='paid',
            kiotviet_invoice_id__isnull=True,
            created_at__gte=timezone.now() - timedelta(days=7)
        )

        service = KiotVietOrderService()
        created_count = 0

        for order in paid_orders:
            if service.create_invoice_from_order(order):
                created_count += 1

        logger.info(f"Created {created_count} invoices in KiotViet")
        return {'status': 'success', 'created_count': created_count}

    except Exception as e:
        logger.error(f"Invoice creation task failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}

# Enhanced Celery Beat Schedule
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    # Core sync tasks
    'sync-products-daily': {
        'task': 'tasks.kiotviet_sync.sync_products_from_kiotviet',
        'schedule': crontab(hour=2, minute=0),  # 2:00 AM daily
    },
    'sync-inventory-30min': {
        'task': 'tasks.kiotviet_sync.sync_inventory_from_kiotviet',
        'schedule': crontab(minute='*/30'),  # Every 30 minutes
    },
    'push-orders-hourly': {
        'task': 'tasks.kiotviet_sync.push_pending_orders_to_kiotviet',
        'schedule': crontab(minute=0),  # Every hour
    },

    # Additional sync tasks
    'sync-customers-daily': {
        'task': 'tasks.kiotviet_sync.sync_customers_from_kiotviet',
        'schedule': crontab(hour=3, minute=0),  # 3:00 AM daily
    },
    'sync-purchase-orders-daily': {
        'task': 'tasks.kiotviet_sync.sync_purchase_orders_from_kiotviet',
        'schedule': crontab(hour=4, minute=0),  # 4:00 AM daily
    },
    'sync-suppliers-weekly': {
        'task': 'tasks.kiotviet_sync.sync_suppliers_and_brands',
        'schedule': crontab(hour=1, minute=0, day_of_week=1),  # Monday 1:00 AM
    },
    'create-invoices-hourly': {
        'task': 'tasks.kiotviet_sync.create_invoices_for_paid_orders',
        'schedule': crontab(minute=15),  # Every hour at 15 minutes
    },

    # Health monitoring
    'kiotviet-health-check': {
        'task': 'tasks.kiotviet_sync.health_check_task',
        'schedule': crontab(minute='*/15'),  # Every 15 minutes
    },
}

@shared_task
def health_check_task():
    """Kiểm tra tình trạng sync định kỳ"""
    try:
        from services.kiotviet_monitor import KiotVietMonitorService

        health_report = KiotVietMonitorService.check_sync_health()

        # Log critical issues
        if health_report['avg_success_rate'] < 80:
            logger.warning(f"KiotViet sync health degraded: {health_report['avg_success_rate']:.1f}%")

        if len(health_report['critical_errors']) > 5:
            logger.error(f"KiotViet has {len(health_report['critical_errors'])} critical errors")

        return health_report

    except Exception as e:
        logger.error(f"Health check task failed: {str(e)}")
        return {'status': 'failed', 'error': str(e)}
```

---

## **7. Error Handling & Monitoring**

### **7.1. Sync Status Tracking**
```python
# models/kiotviet_sync.py
from django.db import models
from django.utils import timezone

class KiotVietSyncLog(models.Model):
    SYNC_TYPES = [
        ('products', 'Products'),
        ('inventory', 'Inventory'),
        ('orders', 'Orders'),
        ('customers', 'Customers'),
    ]

    SYNC_STATUS = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('partial', 'Partial Success'),
    ]

    sync_type = models.CharField(max_length=20, choices=SYNC_TYPES)
    status = models.CharField(max_length=20, choices=SYNC_STATUS, default='pending')

    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    total_items = models.PositiveIntegerField(default=0)
    processed_items = models.PositiveIntegerField(default=0)
    failed_items = models.PositiveIntegerField(default=0)

    error_message = models.TextField(blank=True)
    details = models.JSONField(default=dict)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def mark_completed(self, status='success'):
        self.status = status
        self.completed_at = timezone.now()
        self.save()

    @property
    def duration(self):
        if self.completed_at and self.started_at:
            return self.completed_at - self.started_at
        return None

    @property
    def success_rate(self):
        if self.total_items > 0:
            return (self.processed_items / self.total_items) * 100
        return 0

class KiotVietSyncError(models.Model):
    sync_log = models.ForeignKey(KiotVietSyncLog, on_delete=models.CASCADE, related_name='errors')

    item_type = models.CharField(max_length=50)  # product, order, etc.
    item_id = models.CharField(max_length=100)   # local ID
    kiotviet_id = models.CharField(max_length=100, blank=True)  # KiotViet ID

    error_code = models.CharField(max_length=50, blank=True)
    error_message = models.TextField()
    request_data = models.JSONField(default=dict)
    response_data = models.JSONField(default=dict)

    retry_count = models.PositiveIntegerField(default=0)
    resolved = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
```

### **7.2. Enhanced Error Handling**
```python
# services/kiotviet_monitor.py
from .kiotviet_base import KiotVietBaseService
from .models import KiotVietSyncLog, KiotVietSyncError
from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class KiotVietMonitorService:

    @staticmethod
    def create_sync_log(sync_type, total_items=0):
        """Tạo sync log mới"""
        return KiotVietSyncLog.objects.create(
            sync_type=sync_type,
            status='running',
            total_items=total_items
        )

    @staticmethod
    def log_sync_error(sync_log, item_type, item_id, error_message,
                      request_data=None, response_data=None, kiotviet_id=None):
        """Ghi log lỗi sync"""
        KiotVietSyncError.objects.create(
            sync_log=sync_log,
            item_type=item_type,
            item_id=str(item_id),
            kiotviet_id=kiotviet_id or '',
            error_message=error_message,
            request_data=request_data or {},
            response_data=response_data or {}
        )

    @staticmethod
    def check_sync_health():
        """Kiểm tra tình trạng sync"""
        from datetime import timedelta
        from django.utils import timezone

        # Kiểm tra sync trong 24h qua
        last_24h = timezone.now() - timedelta(hours=24)

        recent_syncs = KiotVietSyncLog.objects.filter(
            started_at__gte=last_24h
        )

        health_report = {
            'total_syncs': recent_syncs.count(),
            'successful_syncs': recent_syncs.filter(status='success').count(),
            'failed_syncs': recent_syncs.filter(status='failed').count(),
            'partial_syncs': recent_syncs.filter(status='partial').count(),
            'avg_success_rate': 0,
            'critical_errors': []
        }

        # Tính success rate trung bình
        if recent_syncs.exists():
            total_success_rate = sum(sync.success_rate for sync in recent_syncs)
            health_report['avg_success_rate'] = total_success_rate / recent_syncs.count()

        # Tìm lỗi nghiêm trọng
        critical_errors = KiotVietSyncError.objects.filter(
            sync_log__started_at__gte=last_24h,
            resolved=False,
            retry_count__gte=3
        )

        health_report['critical_errors'] = [
            {
                'item_type': error.item_type,
                'item_id': error.item_id,
                'error_message': error.error_message,
                'retry_count': error.retry_count
            }
            for error in critical_errors[:10]
        ]

        # Gửi alert nếu có vấn đề
        if health_report['avg_success_rate'] < 80 or len(health_report['critical_errors']) > 5:
            KiotVietMonitorService._send_health_alert(health_report)

        return health_report

    @staticmethod
    def _send_health_alert(health_report):
        """Gửi cảnh báo về tình trạng sync"""
        try:
            subject = 'KiotViet Sync Health Alert - Kaydence & Kaiser'

            message = f"""
            KiotViet Sync Health Report (Last 24h):

            Total Syncs: {health_report['total_syncs']}
            Successful: {health_report['successful_syncs']}
            Failed: {health_report['failed_syncs']}
            Average Success Rate: {health_report['avg_success_rate']:.1f}%

            Critical Errors: {len(health_report['critical_errors'])}

            Please check the admin panel for detailed error logs.
            """

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ADMIN_EMAIL],
                fail_silently=False
            )

        except Exception as e:
            logger.error(f"Failed to send health alert: {str(e)}")

# Admin Integration
from django.contrib import admin

@admin.register(KiotVietSyncLog)
class KiotVietSyncLogAdmin(admin.ModelAdmin):
    list_display = [
        'sync_type', 'status', 'started_at', 'duration',
        'total_items', 'processed_items', 'success_rate'
    ]
    list_filter = ['sync_type', 'status', 'started_at']
    readonly_fields = ['started_at', 'completed_at', 'duration', 'success_rate']

    def duration(self, obj):
        return obj.duration
    duration.short_description = 'Duration'

    def success_rate(self, obj):
        return f"{obj.success_rate:.1f}%"
    success_rate.short_description = 'Success Rate'

@admin.register(KiotVietSyncError)
class KiotVietSyncErrorAdmin(admin.ModelAdmin):
    list_display = [
        'item_type', 'item_id', 'error_message_short',
        'retry_count', 'resolved', 'created_at'
    ]
    list_filter = ['item_type', 'resolved', 'created_at']
    readonly_fields = ['created_at']

    def error_message_short(self, obj):
        return obj.error_message[:100] + '...' if len(obj.error_message) > 100 else obj.error_message
    error_message_short.short_description = 'Error Message'
```

---

## **8. Django Integration & URLs**

### **8.1. URL Configuration**
```python
# urls.py
from django.urls import path, include
from . import views

app_name = 'kiotviet'

urlpatterns = [
    # Webhook endpoints
    path('webhooks/', include([
        path('product-updated/', views.product_updated_webhook, name='product_updated_webhook'),
        path('inventory-updated/', views.inventory_updated_webhook, name='inventory_updated_webhook'),
        path('order-updated/', views.order_updated_webhook, name='order_updated_webhook'),
    ])),

    # Admin sync endpoints
    path('admin/', include([
        path('sync-products/', views.admin_sync_products, name='admin_sync_products'),
        path('sync-inventory/', views.admin_sync_inventory, name='admin_sync_inventory'),
        path('sync-status/', views.admin_sync_status, name='admin_sync_status'),
        path('health-check/', views.admin_health_check, name='admin_health_check'),
    ])),
]
```

### **8.2. Management Commands**
```python
# management/commands/kiotviet_setup.py
from django.core.management.base import BaseCommand
from services.kiotviet_webhooks import KiotVietWebhookService
from services.kiotviet_products import KiotVietProductService
from services.kiotviet_customers import KiotVietCustomerService
from services.kiotviet_branches import KiotVietBranchService
from services.kiotviet_suppliers import KiotVietSupplierService
from services.kiotviet_pricing import KiotVietPricingService

class Command(BaseCommand):
    help = 'Setup KiotViet integration'

    def add_arguments(self, parser):
        parser.add_argument(
            '--register-webhooks',
            action='store_true',
            help='Register webhooks with KiotViet'
        )
        parser.add_argument(
            '--sync-categories',
            action='store_true',
            help='Sync categories from KiotViet'
        )
        parser.add_argument(
            '--sync-branches',
            action='store_true',
            help='Sync branches from KiotViet'
        )
        parser.add_argument(
            '--sync-suppliers',
            action='store_true',
            help='Sync suppliers from KiotViet'
        )
        parser.add_argument(
            '--sync-customers',
            action='store_true',
            help='Sync customers from KiotViet'
        )
        parser.add_argument(
            '--initial-sync',
            action='store_true',
            help='Perform initial full sync'
        )
        parser.add_argument(
            '--full-setup',
            action='store_true',
            help='Perform complete setup including webhooks and all data sync'
        )

    def handle(self, *args, **options):
        if options['full_setup']:
            self._perform_full_setup()
            return

        if options['register_webhooks']:
            self._register_webhooks()

        if options['sync_branches']:
            self._sync_branches()

        if options['sync_categories']:
            self._sync_categories()

        if options['sync_suppliers']:
            self._sync_suppliers()

        if options['sync_customers']:
            self._sync_customers()

        if options['initial_sync']:
            self._initial_sync()

    def _perform_full_setup(self):
        """Thực hiện setup đầy đủ"""
        self.stdout.write(self.style.SUCCESS('Starting full KiotViet setup...'))

        # 1. Sync branches first
        self._sync_branches()

        # 2. Sync categories
        self._sync_categories()

        # 3. Sync suppliers and brands
        self._sync_suppliers()

        # 4. Sync customers
        self._sync_customers()

        # 5. Sync products
        self._initial_sync()

        # 6. Register webhooks
        self._register_webhooks()

        # 7. Sync pricing
        self._sync_pricing()

        self.stdout.write(self.style.SUCCESS('Full KiotViet setup completed!'))

    def _register_webhooks(self):
        """Đăng ký webhooks"""
        self.stdout.write('Registering webhooks...')
        webhook_service = KiotVietWebhookService()
        count = webhook_service.register_webhooks()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully registered {count} webhooks')
        )

    def _sync_branches(self):
        """Đồng bộ chi nhánh"""
        self.stdout.write('Syncing branches...')
        branch_service = KiotVietBranchService()
        if branch_service.sync_branches():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced branches')
            )
        else:
            self.stdout.write(
                self.style.ERROR('Failed to sync branches')
            )

    def _sync_categories(self):
        """Đồng bộ danh mục"""
        self.stdout.write('Syncing categories...')
        product_service = KiotVietProductService()
        if product_service.sync_categories():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced categories')
            )
        else:
            self.stdout.write(
                self.style.ERROR('Failed to sync categories')
            )

    def _sync_suppliers(self):
        """Đồng bộ nhà cung cấp"""
        self.stdout.write('Syncing suppliers and brands...')
        supplier_service = KiotVietSupplierService()

        if supplier_service.sync_suppliers():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced suppliers')
            )

        if supplier_service.sync_brands():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced brands')
            )

    def _sync_customers(self):
        """Đồng bộ khách hàng"""
        self.stdout.write('Syncing customers...')
        customer_service = KiotVietCustomerService()

        # Sync customer groups first
        if customer_service.sync_customer_groups():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced customer groups')
            )

        # Then sync customers
        count = customer_service.sync_customers()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully synced {count} customers')
        )

    def _initial_sync(self):
        """Đồng bộ sản phẩm ban đầu"""
        self.stdout.write('Performing initial product sync...')
        product_service = KiotVietProductService()

        count = product_service.sync_products()
        self.stdout.write(
            self.style.SUCCESS(f'Successfully synced {count} products')
        )

    def _sync_pricing(self):
        """Đồng bộ bảng giá"""
        self.stdout.write('Syncing price lists and sales channels...')
        pricing_service = KiotVietPricingService()

        if pricing_service.sync_price_lists():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced price lists')
            )

        if pricing_service.sync_sales_channels():
            self.stdout.write(
                self.style.SUCCESS('Successfully synced sales channels')
            )

# management/commands/kiotviet_health_check.py
from django.core.management.base import BaseCommand
from services.kiotviet_monitor import KiotVietMonitorService

class Command(BaseCommand):
    help = 'Check KiotViet sync health'

    def handle(self, *args, **options):
        self.stdout.write('Checking KiotViet sync health...')

        health_report = KiotVietMonitorService.check_sync_health()

        self.stdout.write(f"Total syncs (24h): {health_report['total_syncs']}")
        self.stdout.write(f"Success rate: {health_report['avg_success_rate']:.1f}%")
        self.stdout.write(f"Critical errors: {len(health_report['critical_errors'])}")

        if health_report['avg_success_rate'] >= 95:
            self.stdout.write(self.style.SUCCESS('Sync health: EXCELLENT'))
        elif health_report['avg_success_rate'] >= 80:
            self.stdout.write(self.style.WARNING('Sync health: GOOD'))
        else:
            self.stdout.write(self.style.ERROR('Sync health: POOR'))
```

---

## **9. Complete API Endpoints Reference**

### **9.1. Core Endpoints**
```python
# KiotViet API Endpoints Reference
KIOTVIET_ENDPOINTS = {
    # Authentication
    'token': 'https://id.kiotviet.vn/connect/token',

    # Products & Categories
    'products': '/products',
    'product_detail': '/products/{id}',
    'categories': '/categories',
    'brands': '/brands',

    # Inventory
    'inventories': '/products/{productId}/inventories',
    'stock_adjustments': '/stock-adjustments',
    'transfers': '/transfers',

    # Orders & Invoices
    'orders': '/orders',
    'order_detail': '/orders/{id}',
    'invoices': '/invoices',
    'invoice_detail': '/invoices/{id}',

    # Customers
    'customers': '/customers',
    'customer_detail': '/customers/{id}',
    'customer_groups': '/customerGroups',

    # Suppliers & Purchase
    'suppliers': '/suppliers',
    'purchase_orders': '/purchaseOrders',
    'purchase_receipts': '/purchaseReceipts',

    # Branches & Users
    'branches': '/branches',
    'users': '/users',
    'bank_accounts': '/bankAccounts',

    # Pricing & Sales
    'price_lists': '/priceLists',
    'sales_channels': '/salesChannels',

    # Promotions
    'voucher_batches': '/voucherBatches',
    'vouchers': '/vouchers',
    'coupons': '/coupons',

    # Reports & Analytics
    'reports': '/reports',
    'dashboard': '/dashboard',

    # Webhooks
    'webhooks': '/webhooks',

    # Locations
    'locations': '/locations',
    'wards': '/locations/{locationId}/wards',

    # Other
    'other_receipts': '/otherReceipts',
    'returns': '/returns',
    'purchase_requests': '/purchaseRequests',
}
```

### **9.2. Request/Response Examples**
```python
# Example API Calls with Full Request/Response

# 1. Get Products with Inventory
GET /products?includeInventory=true&pageSize=50&currentItem=0
Headers:
  Authorization: Bearer {access_token}
  Retailer: {retailer_name}

Response:
{
  "data": [
    {
      "id": 12345,
      "code": "SP001",
      "name": "Áo thun trẻ em",
      "categoryId": 678,
      "basePrice": 150000,
      "isActive": true,
      "inventories": [
        {
          "id": 98765,
          "branchId": 1,
          "onHand": 50,
          "reserved": 5,
          "available": 45
        }
      ]
    }
  ],
  "pageSize": 50,
  "currentItem": 0,
  "total": 150
}

# 2. Create Order
POST /orders
Headers:
  Authorization: Bearer {access_token}
  Retailer: {retailer_name}
  Content-Type: application/json

Body:
{
  "customerId": 12345,
  "branchId": 1,
  "orderDetails": [
    {
      "productId": 12345,
      "quantity": 2,
      "price": 150000,
      "discount": 0
    }
  ],
  "description": "Website order #12345",
  "orderDate": "2025-01-15T10:30:00Z"
}

Response:
{
  "id": 67890,
  "code": "DH001",
  "customerId": 12345,
  "total": 300000,
  "status": 1,
  "createdDate": "2025-01-15T10:30:00Z"
}

# 3. Update Inventory
POST /stock-adjustments
Headers:
  Authorization: Bearer {access_token}
  Retailer: {retailer_name}
  Content-Type: application/json

Body:
{
  "branchId": 1,
  "description": "Website inventory adjustment",
  "stockAdjustmentDetails": [
    {
      "productId": 12345,
      "adjustQuantity": -2,
      "reason": "Website sale"
    }
  ]
}
```

---

## **10. Best Practices & Performance Optimization**

### **10.1. API Rate Limiting Best Practices**
```python
# Rate Limiting Strategy
class KiotVietRateLimiter:
    def __init__(self):
        self.request_counts = {}
        self.rate_limit = 5000  # requests per hour
        self.window_size = 3600  # 1 hour in seconds

    def can_make_request(self):
        """Check if we can make a request without hitting rate limit"""
        now = time.time()
        window_start = now - self.window_size

        # Clean old requests
        self.request_counts = {
            timestamp: count
            for timestamp, count in self.request_counts.items()
            if timestamp > window_start
        }

        # Count current requests
        total_requests = sum(self.request_counts.values())

        return total_requests < self.rate_limit

    def record_request(self):
        """Record a request"""
        now = time.time()
        minute_bucket = int(now // 60) * 60  # Round to minute

        if minute_bucket in self.request_counts:
            self.request_counts[minute_bucket] += 1
        else:
            self.request_counts[minute_bucket] = 1
```

### **10.2. Batch Processing Strategy**
```python
# Efficient Batch Processing
class KiotVietBatchProcessor:
    def __init__(self, batch_size=50):
        self.batch_size = batch_size

    def process_products_in_batches(self, products):
        """Process products in batches to avoid memory issues"""
        for i in range(0, len(products), self.batch_size):
            batch = products[i:i + self.batch_size]

            try:
                self._process_product_batch(batch)

                # Small delay between batches to respect rate limits
                time.sleep(1)

            except Exception as e:
                logger.error(f"Batch processing failed for batch {i//self.batch_size}: {str(e)}")
                continue

    def _process_product_batch(self, products_batch):
        """Process a single batch of products"""
        with transaction.atomic():
            for product_data in products_batch:
                try:
                    self._sync_single_product(product_data)
                except Exception as e:
                    logger.error(f"Failed to sync product {product_data.get('id')}: {str(e)}")
                    continue
```

### **10.3. Caching Strategy**
```python
# Intelligent Caching
from django.core.cache import cache
from django.conf import settings

class KiotVietCacheManager:
    def __init__(self):
        self.cache_timeout = getattr(settings, 'KIOTVIET_CACHE_TIMEOUT', 300)  # 5 minutes

    def get_cached_data(self, cache_key):
        """Get data from cache"""
        return cache.get(cache_key)

    def set_cached_data(self, cache_key, data, timeout=None):
        """Set data in cache"""
        timeout = timeout or self.cache_timeout
        cache.set(cache_key, data, timeout)

    def invalidate_product_cache(self, product_id):
        """Invalidate product-related cache"""
        cache_keys = [
            f'kiotviet_product_{product_id}',
            f'kiotviet_product_inventory_{product_id}',
            'kiotviet_products_list',
            'kiotviet_categories_list'
        ]

        cache.delete_many(cache_keys)

    def get_or_fetch_product(self, product_id, fetch_function):
        """Get product from cache or fetch from API"""
        cache_key = f'kiotviet_product_{product_id}'

        product_data = self.get_cached_data(cache_key)
        if product_data is None:
            product_data = fetch_function(product_id)
            if product_data:
                self.set_cached_data(cache_key, product_data)

        return product_data
```

### **10.4. Error Recovery Strategies**
```python
# Comprehensive Error Recovery
class KiotVietErrorRecovery:
    def __init__(self):
        self.max_retries = 3
        self.retry_delays = [1, 5, 15]  # seconds

    def execute_with_retry(self, operation, *args, **kwargs):
        """Execute operation with retry logic"""
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                return operation(*args, **kwargs)

            except requests.exceptions.ConnectionError as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    logger.warning(f"Connection error, retrying in {delay}s: {str(e)}")
                    time.sleep(delay)
                    continue

            except requests.exceptions.Timeout as e:
                last_exception = e
                if attempt < self.max_retries:
                    delay = self.retry_delays[min(attempt, len(self.retry_delays) - 1)]
                    logger.warning(f"Timeout error, retrying in {delay}s: {str(e)}")
                    time.sleep(delay)
                    continue

            except Exception as e:
                # Don't retry for other types of errors
                raise e

        # If we get here, all retries failed
        raise last_exception

    def handle_sync_failure(self, sync_type, item_id, error):
        """Handle sync failure with appropriate recovery action"""
        recovery_actions = {
            'products': self._recover_product_sync,
            'inventory': self._recover_inventory_sync,
            'orders': self._recover_order_sync,
            'customers': self._recover_customer_sync
        }

        recovery_action = recovery_actions.get(sync_type)
        if recovery_action:
            try:
                recovery_action(item_id, error)
            except Exception as recovery_error:
                logger.error(f"Recovery action failed for {sync_type} {item_id}: {str(recovery_error)}")

    def _recover_product_sync(self, product_id, error):
        """Recover from product sync failure"""
        # Mark product for manual review
        from products.models import Product

        try:
            product = Product.objects.get(kiotviet_id=product_id)
            product.sync_status = 'failed'
            product.sync_error = str(error)
            product.save()
        except Product.DoesNotExist:
            logger.warning(f"Product {product_id} not found for recovery")
```

### **10.5. Monitoring & Alerting**
```python
# Advanced Monitoring
class KiotVietMonitoring:
    def __init__(self):
        self.metrics = {
            'api_calls': 0,
            'successful_syncs': 0,
            'failed_syncs': 0,
            'avg_response_time': 0
        }

    def track_api_call(self, endpoint, response_time, success=True):
        """Track API call metrics"""
        self.metrics['api_calls'] += 1

        if success:
            self.metrics['successful_syncs'] += 1
        else:
            self.metrics['failed_syncs'] += 1

        # Update average response time
        current_avg = self.metrics['avg_response_time']
        total_calls = self.metrics['api_calls']

        self.metrics['avg_response_time'] = (
            (current_avg * (total_calls - 1) + response_time) / total_calls
        )

    def check_health_thresholds(self):
        """Check if metrics exceed health thresholds"""
        alerts = []

        # Check success rate
        total_syncs = self.metrics['successful_syncs'] + self.metrics['failed_syncs']
        if total_syncs > 0:
            success_rate = (self.metrics['successful_syncs'] / total_syncs) * 100
            if success_rate < 95:
                alerts.append(f"Low success rate: {success_rate:.1f}%")

        # Check response time
        if self.metrics['avg_response_time'] > 5000:  # 5 seconds
            alerts.append(f"High response time: {self.metrics['avg_response_time']:.0f}ms")

        return alerts
```

---

*KiotViet API Integration này cung cấp đồng bộ hai chiều hoàn chỉnh, monitoring và error handling mạnh mẽ giữa website Kaydence & Kaiser và hệ thống POS KiotViet với performance optimization và best practices.*
