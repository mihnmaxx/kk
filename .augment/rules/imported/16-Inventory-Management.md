---
type: "agent_requested"
description: "Example description"
---
# **Inventory Management System - Kaydence & Kaiser**

---

## **1. Inventory Architecture Overview**

### **1.1. Multi-Channel Inventory**
```
Inventory Sources:
├── KiotViet POS System (Primary)
│   ├── Physical Store Inventory
│   ├── Warehouse Stock
│   └── Reserved Stock
├── Website Inventory (Secondary)
│   ├── Available for Sale
│   ├── Reserved in Carts
│   └── Pending Orders
└── Integration Layer
    ├── Real-time Sync
    ├── Conflict Resolution
    └── Stock Allocation
```

### **1.2. Stock Management Principles**
- **Single Source of Truth**: KiotViet là master inventory
- **Real-time Sync**: Đồng bộ mỗi 5 phút hoặc real-time webhooks
- **Safety Stock**: Dự trữ an toàn cho từng sản phẩm
- **Automatic Reordering**: Tự động đặt hàng khi dưới ngưỡng
- **Multi-location Support**: Quản lý kho ở nhiều địa điểm

---

## **2. Database Schema**

### **2.1. Inventory Models**
```python
# inventory/models.py
from django.db import models
from django.utils import timezone
from decimal import Decimal

class Warehouse(models.Model):
    """Kho hàng/địa điểm lưu trữ"""
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    address = models.TextField()
    is_active = models.BooleanField(default=True)
    is_primary = models.BooleanField(default=False)
    kiotviet_branch_id = models.CharField(max_length=100, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.name} ({self.code})"

class ProductStock(models.Model):
    """Tồn kho sản phẩm theo từng kho"""
    product_variant = models.ForeignKey('products.ProductVariant', on_delete=models.CASCADE)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    
    # Stock levels
    quantity_on_hand = models.PositiveIntegerField(default=0)
    quantity_reserved = models.PositiveIntegerField(default=0)  # Đã đặt nhưng chưa ship
    quantity_available = models.PositiveIntegerField(default=0)  # Có thể bán
    
    # Thresholds
    reorder_point = models.PositiveIntegerField(default=5)
    maximum_stock = models.PositiveIntegerField(default=100)
    safety_stock = models.PositiveIntegerField(default=2)
    
    # Cost tracking
    average_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    last_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # KiotViet sync
    kiotviet_inventory_id = models.CharField(max_length=100, blank=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    sync_status = models.CharField(max_length=20, default='pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['product_variant', 'warehouse']
    
    def save(self, *args, **kwargs):
        # Calculate available quantity
        self.quantity_available = max(0, self.quantity_on_hand - self.quantity_reserved)
        super().save(*args, **kwargs)
    
    @property
    def is_low_stock(self):
        return self.quantity_available <= self.reorder_point
    
    @property
    def is_out_of_stock(self):
        return self.quantity_available <= 0
    
    @property
    def needs_reorder(self):
        return self.quantity_available <= self.reorder_point

class StockMovement(models.Model):
    """Lịch sử biến động tồn kho"""
    MOVEMENT_TYPES = [
        ('purchase', 'Nhập hàng'),
        ('sale', 'Bán hàng'),
        ('adjustment', 'Điều chỉnh'),
        ('transfer', 'Chuyển kho'),
        ('return', 'Trả hàng'),
        ('damage', 'Hư hỏng'),
        ('reservation', 'Đặt trước'),
        ('release', 'Hủy đặt trước'),
    ]
    
    product_stock = models.ForeignKey(ProductStock, on_delete=models.CASCADE)
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    
    # Quantity changes
    quantity_before = models.IntegerField()
    quantity_change = models.IntegerField()  # Có thể âm
    quantity_after = models.IntegerField()
    
    # Reference information
    reference_type = models.CharField(max_length=50, blank=True)  # order, adjustment, etc.
    reference_id = models.CharField(max_length=100, blank=True)
    
    # Cost information
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # KiotViet sync
    kiotviet_transaction_id = models.CharField(max_length=100, blank=True)

class StockAlert(models.Model):
    """Cảnh báo tồn kho"""
    ALERT_TYPES = [
        ('low_stock', 'Sắp hết hàng'),
        ('out_of_stock', 'Hết hàng'),
        ('overstock', 'Tồn kho quá nhiều'),
        ('negative_stock', 'Tồn kho âm'),
        ('sync_error', 'Lỗi đồng bộ'),
    ]
    
    PRIORITY_LEVELS = [
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
        ('critical', 'Khẩn cấp'),
    ]
    
    product_stock = models.ForeignKey(ProductStock, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS)
    
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Auto-resolution
    auto_resolve = models.BooleanField(default=False)
    threshold_value = models.IntegerField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

---

## **3. KiotViet Integration**

### **3.1. Sync Service**
```python
# services/kiotviet_sync.py
import requests
from django.conf import settings
from django.utils import timezone
from .models import ProductStock, StockMovement, Warehouse

class KiotVietSyncService:
    def __init__(self):
        self.base_url = settings.KIOTVIET_API_URL
        self.client_id = settings.KIOTVIET_CLIENT_ID
        self.client_secret = settings.KIOTVIET_CLIENT_SECRET
        self.access_token = self.get_access_token()
    
    def get_access_token(self):
        """Lấy access token từ KiotViet"""
        url = f"{self.base_url}/oauth/token"
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'PublicApi.Access'
        }
        
        response = requests.post(url, data=data)
        if response.status_code == 200:
            return response.json()['access_token']
        else:
            raise Exception(f"Failed to get KiotViet token: {response.text}")
    
    def sync_inventory_from_kiotviet(self):
        """Đồng bộ tồn kho từ KiotViet về website"""
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Retailer': settings.KIOTVIET_RETAILER
        }
        
        # Lấy danh sách sản phẩm từ KiotViet
        url = f"{self.base_url}/products"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            products = response.json()['data']
            
            for kv_product in products:
                self.sync_product_inventory(kv_product, headers)
        else:
            raise Exception(f"Failed to fetch KiotViet products: {response.text}")
    
    def sync_product_inventory(self, kv_product, headers):
        """Đồng bộ tồn kho cho một sản phẩm"""
        try:
            # Tìm sản phẩm trong hệ thống
            from products.models import Product, ProductVariant
            
            product = Product.objects.filter(
                kiotviet_id=kv_product['id']
            ).first()
            
            if not product:
                return
            
            # Lấy thông tin tồn kho từ KiotViet
            inventory_url = f"{self.base_url}/products/{kv_product['id']}/inventories"
            inventory_response = requests.get(inventory_url, headers=headers)
            
            if inventory_response.status_code == 200:
                inventories = inventory_response.json()['data']
                
                for inventory in inventories:
                    self.update_product_stock(product, inventory)
            
        except Exception as e:
            print(f"Error syncing product {kv_product['id']}: {str(e)}")
    
    def update_product_stock(self, product, kv_inventory):
        """Cập nhật tồn kho cho sản phẩm"""
        try:
            # Tìm warehouse tương ứng
            warehouse = Warehouse.objects.filter(
                kiotviet_branch_id=kv_inventory['branchId']
            ).first()
            
            if not warehouse:
                warehouse = Warehouse.objects.filter(is_primary=True).first()
            
            # Tìm variant (nếu có)
            variant = product.variants.first()  # Simplified
            
            if variant and warehouse:
                stock, created = ProductStock.objects.get_or_create(
                    product_variant=variant,
                    warehouse=warehouse,
                    defaults={
                        'kiotviet_inventory_id': kv_inventory['id']
                    }
                )
                
                # Cập nhật số lượng
                old_quantity = stock.quantity_on_hand
                new_quantity = kv_inventory['onHand']
                
                if old_quantity != new_quantity:
                    # Tạo stock movement
                    StockMovement.objects.create(
                        product_stock=stock,
                        movement_type='adjustment',
                        quantity_before=old_quantity,
                        quantity_change=new_quantity - old_quantity,
                        quantity_after=new_quantity,
                        reference_type='kiotviet_sync',
                        reference_id=kv_inventory['id'],
                        notes=f"Sync from KiotViet at {timezone.now()}",
                        kiotviet_transaction_id=kv_inventory.get('lastTransactionId')
                    )
                
                # Cập nhật stock
                stock.quantity_on_hand = new_quantity
                stock.last_synced_at = timezone.now()
                stock.sync_status = 'success'
                stock.save()
                
                # Kiểm tra alerts
                self.check_stock_alerts(stock)
        
        except Exception as e:
            print(f"Error updating stock: {str(e)}")
    
    def sync_order_to_kiotviet(self, order):
        """Đồng bộ đơn hàng từ website lên KiotViet"""
        headers = {
            'Authorization': f'Bearer {self.access_token}',
            'Retailer': settings.KIOTVIET_RETAILER,
            'Content-Type': 'application/json'
        }
        
        # Tạo invoice data
        invoice_data = {
            'branchId': settings.KIOTVIET_DEFAULT_BRANCH,
            'customerId': self.get_or_create_kiotviet_customer(order.user),
            'invoiceDetails': [],
            'payments': [{
                'method': 'Card',  # Simplified
                'amount': float(order.total_amount)
            }],
            'description': f"Website order #{order.id}"
        }
        
        # Thêm items
        for item in order.items.all():
            if item.product_id:
                product = item.product
                if product.kiotviet_id:
                    invoice_data['invoiceDetails'].append({
                        'productId': product.kiotviet_id,
                        'quantity': item.quantity,
                        'price': float(item.unit_price)
                    })
        
        # Gửi lên KiotViet
        url = f"{self.base_url}/invoices"
        response = requests.post(url, headers=headers, json=invoice_data)
        
        if response.status_code == 200:
            kv_invoice = response.json()
            order.kiotviet_id = kv_invoice['id']
            order.save()
            return True
        else:
            print(f"Failed to sync order to KiotViet: {response.text}")
            return False
    
    def check_stock_alerts(self, stock):
        """Kiểm tra và tạo alerts cho stock"""
        from .models import StockAlert
        
        # Low stock alert
        if stock.is_low_stock and not stock.is_out_of_stock:
            StockAlert.objects.get_or_create(
                product_stock=stock,
                alert_type='low_stock',
                is_resolved=False,
                defaults={
                    'priority': 'medium',
                    'message': f"Sản phẩm {stock.product_variant.product.name} sắp hết hàng (còn {stock.quantity_available})",
                    'threshold_value': stock.reorder_point,
                    'auto_resolve': True
                }
            )
        
        # Out of stock alert
        if stock.is_out_of_stock:
            StockAlert.objects.get_or_create(
                product_stock=stock,
                alert_type='out_of_stock',
                is_resolved=False,
                defaults={
                    'priority': 'high',
                    'message': f"Sản phẩm {stock.product_variant.product.name} đã hết hàng",
                    'threshold_value': 0,
                    'auto_resolve': True
                }
            )
```

---

## **4. Stock Management Services**

### **4.1. Stock Reservation System**
```python
# services/stock_service.py
from django.db import transaction
from django.core.exceptions import ValidationError
from .models import ProductStock, StockMovement

class StockService:
    @staticmethod
    @transaction.atomic
    def reserve_stock(product_variant, warehouse, quantity, reference_type='cart', reference_id=None):
        """Đặt trước stock cho cart hoặc order"""
        try:
            stock = ProductStock.objects.select_for_update().get(
                product_variant=product_variant,
                warehouse=warehouse
            )
            
            if stock.quantity_available < quantity:
                raise ValidationError(
                    f"Không đủ hàng. Còn lại: {stock.quantity_available}, yêu cầu: {quantity}"
                )
            
            # Cập nhật reserved quantity
            stock.quantity_reserved += quantity
            stock.save()
            
            # Tạo movement record
            StockMovement.objects.create(
                product_stock=stock,
                movement_type='reservation',
                quantity_before=stock.quantity_on_hand,
                quantity_change=-quantity,
                quantity_after=stock.quantity_on_hand,
                reference_type=reference_type,
                reference_id=reference_id,
                notes=f"Reserved {quantity} units for {reference_type}"
            )
            
            return True
            
        except ProductStock.DoesNotExist:
            raise ValidationError("Sản phẩm không có trong kho")
    
    @staticmethod
    @transaction.atomic
    def release_reservation(product_variant, warehouse, quantity, reference_type='cart', reference_id=None):
        """Hủy đặt trước stock"""
        try:
            stock = ProductStock.objects.select_for_update().get(
                product_variant=product_variant,
                warehouse=warehouse
            )
            
            # Giảm reserved quantity
            stock.quantity_reserved = max(0, stock.quantity_reserved - quantity)
            stock.save()
            
            # Tạo movement record
            StockMovement.objects.create(
                product_stock=stock,
                movement_type='release',
                quantity_before=stock.quantity_on_hand,
                quantity_change=quantity,
                quantity_after=stock.quantity_on_hand,
                reference_type=reference_type,
                reference_id=reference_id,
                notes=f"Released {quantity} units from {reference_type}"
            )
            
            return True
            
        except ProductStock.DoesNotExist:
            return False
    
    @staticmethod
    @transaction.atomic
    def fulfill_order(order):
        """Thực hiện order - chuyển từ reserved sang sold"""
        for item in order.items.all():
            if item.product_variant:
                try:
                    stock = ProductStock.objects.select_for_update().get(
                        product_variant=item.product_variant,
                        warehouse__is_primary=True
                    )
                    
                    # Giảm cả on_hand và reserved
                    stock.quantity_on_hand -= item.quantity
                    stock.quantity_reserved = max(0, stock.quantity_reserved - item.quantity)
                    stock.save()
                    
                    # Tạo movement record
                    StockMovement.objects.create(
                        product_stock=stock,
                        movement_type='sale',
                        quantity_before=stock.quantity_on_hand + item.quantity,
                        quantity_change=-item.quantity,
                        quantity_after=stock.quantity_on_hand,
                        reference_type='order',
                        reference_id=order.id,
                        unit_cost=stock.average_cost,
                        total_cost=stock.average_cost * item.quantity,
                        notes=f"Sold {item.quantity} units for order #{order.id}"
                    )
                    
                except ProductStock.DoesNotExist:
                    continue
    
    @staticmethod
    def check_availability(product_variant, warehouse, quantity):
        """Kiểm tra tình trạng có hàng"""
        try:
            stock = ProductStock.objects.get(
                product_variant=product_variant,
                warehouse=warehouse
            )
            return stock.quantity_available >= quantity
        except ProductStock.DoesNotExist:
            return False
    
    @staticmethod
    def get_available_quantity(product_variant, warehouse=None):
        """Lấy số lượng có thể bán"""
        if warehouse:
            try:
                stock = ProductStock.objects.get(
                    product_variant=product_variant,
                    warehouse=warehouse
                )
                return stock.quantity_available
            except ProductStock.DoesNotExist:
                return 0
        else:
            # Tổng từ tất cả warehouses
            total = ProductStock.objects.filter(
                product_variant=product_variant,
                warehouse__is_active=True
            ).aggregate(
                total=models.Sum('quantity_available')
            )['total'] or 0
            
            return total
```

---

## **5. Automated Reordering**

### **5.1. Reorder Point Calculation**
```python
# services/reorder_service.py
from django.db.models import Avg, Sum
from datetime import timedelta
from django.utils import timezone

class ReorderService:
    @staticmethod
    def calculate_reorder_point(product_variant, warehouse, lead_time_days=7):
        """Tính toán điểm đặt hàng lại"""
        
        # Lấy dữ liệu bán hàng 90 ngày qua
        ninety_days_ago = timezone.now() - timedelta(days=90)
        
        sales_data = StockMovement.objects.filter(
            product_stock__product_variant=product_variant,
            product_stock__warehouse=warehouse,
            movement_type='sale',
            created_at__gte=ninety_days_ago
        ).aggregate(
            total_sold=Sum('quantity_change'),
            avg_daily_sales=Avg('quantity_change')
        )
        
        total_sold = abs(sales_data['total_sold'] or 0)
        avg_daily_sales = abs(sales_data['avg_daily_sales'] or 0)
        
        # Tính average daily sales
        if total_sold > 0:
            daily_sales = total_sold / 90
        else:
            daily_sales = avg_daily_sales or 1  # Default minimum
        
        # Reorder point = (Average daily sales × Lead time) + Safety stock
        lead_time_demand = daily_sales * lead_time_days
        safety_stock = daily_sales * 3  # 3 days safety stock
        
        reorder_point = int(lead_time_demand + safety_stock)
        
        return max(reorder_point, 2)  # Minimum 2 units
    
    @staticmethod
    def update_reorder_points():
        """Cập nhật reorder points cho tất cả sản phẩm"""
        stocks = ProductStock.objects.filter(
            warehouse__is_active=True,
            product_variant__product__is_active=True
        )
        
        updated_count = 0
        for stock in stocks:
            new_reorder_point = ReorderService.calculate_reorder_point(
                stock.product_variant,
                stock.warehouse
            )
            
            if stock.reorder_point != new_reorder_point:
                stock.reorder_point = new_reorder_point
                stock.save()
                updated_count += 1
        
        return updated_count
    
    @staticmethod
    def generate_purchase_orders():
        """Tạo đơn đặt hàng tự động cho sản phẩm cần reorder"""
        from .models import PurchaseOrder, PurchaseOrderItem
        
        # Tìm sản phẩm cần đặt hàng
        stocks_to_reorder = ProductStock.objects.filter(
            quantity_available__lte=models.F('reorder_point'),
            warehouse__is_active=True,
            product_variant__product__is_active=True
        )
        
        if not stocks_to_reorder.exists():
            return None
        
        # Tạo purchase order
        po = PurchaseOrder.objects.create(
            supplier=None,  # To be assigned
            status='draft',
            order_date=timezone.now().date(),
            notes='Auto-generated reorder'
        )
        
        for stock in stocks_to_reorder:
            # Tính quantity cần đặt
            quantity_to_order = stock.maximum_stock - stock.quantity_on_hand
            
            PurchaseOrderItem.objects.create(
                purchase_order=po,
                product_variant=stock.product_variant,
                quantity_ordered=quantity_to_order,
                unit_cost=stock.last_cost or stock.average_cost,
                notes=f'Reorder for {stock.warehouse.name}'
            )
        
        return po

class PurchaseOrder(models.Model):
    """Đơn đặt hàng từ nhà cung cấp"""
    STATUS_CHOICES = [
        ('draft', 'Bản nháp'),
        ('sent', 'Đã gửi'),
        ('confirmed', 'Đã xác nhận'),
        ('partial', 'Nhận một phần'),
        ('completed', 'Hoàn thành'),
        ('cancelled', 'Đã hủy'),
    ]
    
    po_number = models.CharField(max_length=50, unique=True)
    supplier = models.ForeignKey('Supplier', on_delete=models.CASCADE, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    order_date = models.DateField()
    expected_date = models.DateField(null=True, blank=True)
    received_date = models.DateField(null=True, blank=True)
    
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.po_number:
            self.po_number = f"PO-{timezone.now().strftime('%Y%m%d')}-{self.pk or '001'}"
        super().save(*args, **kwargs)
```

---

*Inventory Management System này đảm bảo kiểm soát tồn kho chính xác và tự động hóa các quy trình quản lý hàng hóa cho Kaydence & Kaiser.*
