---
type: "agent_requested"
description: "Example description"
---
# **Authentication Strategy - Kaydence & Kaiser**
## **Tối ưu UX với Guest Shopping & Long-term Sessions**

---

## **1. Authentication Philosophy**

### **1.1. Nguyên tắc thiết kế**
- **Guest-First Shopping**: Khách hàng có thể mua sắm hoàn toàn không cần đăng nhập
- **Lazy Authentication**: Chỉ yêu cầu đăng nhập khi thực sự cần thiết
- **Long-term Sessions**: Token lưu trữ lâu dài, tự động refresh
- **Seamless Experience**: Chuyển đổi mượt mà từ guest sang authenticated user

### **1.2. Khi nào cần đăng nhập?**
```
✅ KHÔNG cần đăng nhập:
- Browse sản phẩm
- Tìm kiếm, filter
- Xem chi tiết sản phẩm
- Thêm vào giỏ hàng
- Tạo outfit
- Tạo gift box
- Thanh toán và đặt hàng
- Đọc blog

❗ CẦN đăng nhập:
- Xem lịch sử đơn hàng
- Tracking đơn hàng chi tiết
- Loyalty program (tích điểm, đổi quà)
- Lưu outfit/gift box
- Wishlist
- Review sản phẩm
- Newsletter preferences
```

---

## **2. Guest Shopping Flow**

### **2.1. Guest Checkout Process**
```
Guest User Journey:
1. Browse products → 2. Add to cart → 3. Checkout form → 4. Payment → 5. Order confirmation
                                           ↓
                                    Email + Phone required
                                    (No password needed)
```

### **2.2. Guest Order Management**
```python
# models.py
class GuestOrder(models.Model):
    """Đơn hàng cho khách không đăng nhập"""
    order_id = models.CharField(max_length=50, unique=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    verification_token = models.CharField(max_length=100, unique=True)
    
    # Order details
    shipping_name = models.CharField(max_length=255)
    shipping_address = models.TextField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, default='pending')
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def generate_tracking_url(self):
        """Tạo URL tracking không cần đăng nhập"""
        return f"/track-order/{self.order_id}/?token={self.verification_token}"

# Guest order tracking
class GuestOrderTracking:
    @staticmethod
    def send_tracking_info(order):
        """Gửi link tracking qua email/SMS"""
        tracking_url = order.generate_tracking_url()
        
        # Email
        send_email(
            to=order.email,
            subject=f"Đơn hàng #{order.order_id} - Thông tin vận chuyển",
            template="emails/guest_order_tracking.html",
            context={
                'order': order,
                'tracking_url': tracking_url
            }
        )
        
        # SMS
        send_sms(
            phone=order.phone,
            message=f"Đơn hàng #{order.order_id} đang được xử lý. "
                   f"Theo dõi tại: {tracking_url}"
        )
```

### **2.3. Guest to User Conversion**
```python
# services/auth.py
class GuestConversionService:
    @staticmethod
    def convert_guest_to_user(email, phone, password=None):
        """Chuyển đổi guest thành user khi cần thiết"""
        
        # Tìm các đơn hàng guest
        guest_orders = GuestOrder.objects.filter(
            email=email, phone=phone
        )
        
        if guest_orders.exists():
            # Tạo user account
            user = User.objects.create_user(
                email=email,
                phone=phone,
                password=password or User.objects.make_random_password()
            )
            
            # Chuyển đổi guest orders thành user orders
            for guest_order in guest_orders:
                Order.objects.create(
                    user=user,
                    order_id=guest_order.order_id,
                    email=guest_order.email,
                    phone=guest_order.phone,
                    shipping_name=guest_order.shipping_name,
                    shipping_address=guest_order.shipping_address,
                    total_amount=guest_order.total_amount,
                    status=guest_order.status,
                    created_at=guest_order.created_at
                )
            
            # Xóa guest orders
            guest_orders.delete()
            
            return user
        
        return None
```

---

## **3. Long-term Token Strategy**

### **3.1. JWT Configuration**
```python
# settings.py
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=30),      # 30 ngày
    'REFRESH_TOKEN_LIFETIME': timedelta(days=365),    # 1 năm
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'UPDATE_LAST_LOGIN': True,
    
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUDIENCE': None,
    'ISSUER': 'kaydence-kaiser',
    
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
    
    'AUTH_TOKEN_CLASSES': ('rest_framework_simplejwt.tokens.AccessToken',),
    'TOKEN_TYPE_CLAIM': 'token_type',
    
    'SLIDING_TOKEN_REFRESH_EXP_CLAIM': 'refresh_exp',
    'SLIDING_TOKEN_LIFETIME': timedelta(days=30),
    'SLIDING_TOKEN_REFRESH_LIFETIME': timedelta(days=365),
}

# Custom token claims
SIMPLE_JWT['TOKEN_OBTAIN_SERIALIZER'] = 'auth.serializers.CustomTokenObtainPairSerializer'
```

### **3.2. Custom Token Serializer**
```python
# auth/serializers.py
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        
        # Add custom claims
        token['name'] = user.name
        token['email'] = user.email
        token['phone'] = user.phone
        token['loyalty_tier'] = user.profile.loyalty_tier if hasattr(user, 'profile') else 'bronze'
        token['loyalty_points'] = user.profile.loyalty_points if hasattr(user, 'profile') else 0
        
        return token
    
    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Add user info to response
        data['user'] = {
            'id': self.user.id,
            'name': self.user.name,
            'email': self.user.email,
            'phone': self.user.phone,
            'loyalty_tier': self.user.profile.loyalty_tier if hasattr(self.user, 'profile') else 'bronze',
            'loyalty_points': self.user.profile.loyalty_points if hasattr(self.user, 'profile') else 0,
        }
        
        return data
```

### **3.3. Frontend Token Management**
```javascript
// utils/auth.js
class AuthManager {
    constructor() {
        this.ACCESS_TOKEN_KEY = 'kk_access_token'
        this.REFRESH_TOKEN_KEY = 'kk_refresh_token'
        this.USER_KEY = 'kk_user'
    }
    
    // Lưu token với expiry dài
    setTokens(accessToken, refreshToken, user) {
        // Lưu vào localStorage (persistent)
        localStorage.setItem(this.ACCESS_TOKEN_KEY, accessToken)
        localStorage.setItem(this.REFRESH_TOKEN_KEY, refreshToken)
        localStorage.setItem(this.USER_KEY, JSON.stringify(user))
        
        // Set cookie backup (30 ngày)
        document.cookie = `${this.ACCESS_TOKEN_KEY}=${accessToken}; max-age=${30 * 24 * 60 * 60}; path=/; secure; samesite=strict`
    }
    
    // Lấy token từ storage
    getAccessToken() {
        return localStorage.getItem(this.ACCESS_TOKEN_KEY) || 
               this.getCookie(this.ACCESS_TOKEN_KEY)
    }
    
    getRefreshToken() {
        return localStorage.getItem(this.REFRESH_TOKEN_KEY)
    }
    
    // Auto refresh token
    async refreshTokenIfNeeded() {
        const accessToken = this.getAccessToken()
        const refreshToken = this.getRefreshToken()
        
        if (!accessToken || !refreshToken) return false
        
        // Check if token is about to expire (5 ngày trước khi hết hạn)
        const tokenData = this.parseJWT(accessToken)
        const now = Date.now() / 1000
        const timeUntilExpiry = tokenData.exp - now
        const fiveDays = 5 * 24 * 60 * 60
        
        if (timeUntilExpiry < fiveDays) {
            try {
                const response = await fetch('/api/v1/auth/refresh/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ refresh: refreshToken })
                })
                
                if (response.ok) {
                    const data = await response.json()
                    this.setTokens(data.access, data.refresh || refreshToken, data.user)
                    return true
                }
            } catch (error) {
                console.error('Token refresh failed:', error)
            }
        }
        
        return false
    }
    
    // Kiểm tra xem có cần đăng nhập không
    requiresAuth(action) {
        const authRequiredActions = [
            'view_order_history',
            'track_order_detailed',
            'loyalty_program',
            'save_outfit',
            'wishlist',
            'write_review'
        ]
        
        return authRequiredActions.includes(action)
    }
    
    // Lazy login prompt
    promptLoginIfNeeded(action, callback) {
        if (this.requiresAuth(action) && !this.isAuthenticated()) {
            this.showLoginModal({
                title: 'Đăng nhập để tiếp tục',
                message: this.getLoginMessage(action),
                onSuccess: callback
            })
            return false
        }
        return true
    }
    
    getLoginMessage(action) {
        const messages = {
            'view_order_history': 'Đăng nhập để xem lịch sử đơn hàng của bạn',
            'track_order_detailed': 'Đăng nhập để theo dõi chi tiết đơn hàng',
            'loyalty_program': 'Đăng nhập để tham gia chương trình tích điểm',
            'save_outfit': 'Đăng nhập để lưu outfit yêu thích',
            'wishlist': 'Đăng nhập để lưu sản phẩm yêu thích',
            'write_review': 'Đăng nhập để viết đánh giá sản phẩm'
        }
        return messages[action] || 'Vui lòng đăng nhập để tiếp tục'
    }
}

const authManager = new AuthManager()
export default authManager
```

---

## **4. Seamless UX Implementation**

### **4.1. Smart Login Prompts**
```jsx
// components/SmartLoginPrompt.jsx
import { useState } from 'react'
import { useRouter } from 'next/router'
import authManager from '@/utils/auth'

export function SmartLoginPrompt({ action, onSuccess, children }) {
    const [showModal, setShowModal] = useState(false)
    const router = useRouter()
    
    const handleClick = () => {
        if (authManager.promptLoginIfNeeded(action, onSuccess)) {
            // User is authenticated, proceed
            onSuccess?.()
        } else {
            // Show login modal
            setShowModal(true)
        }
    }
    
    return (
        <>
            <div onClick={handleClick}>
                {children}
            </div>
            
            {showModal && (
                <LoginModal
                    isOpen={showModal}
                    onClose={() => setShowModal(false)}
                    title="Đăng nhập để tiếp tục"
                    message={authManager.getLoginMessage(action)}
                    onSuccess={() => {
                        setShowModal(false)
                        onSuccess?.()
                    }}
                />
            )}
        </>
    )
}

// Usage examples
export function OrderHistoryButton() {
    return (
        <SmartLoginPrompt 
            action="view_order_history"
            onSuccess={() => router.push('/account/orders')}
        >
            <button className="btn-primary">
                Xem lịch sử đơn hàng
            </button>
        </SmartLoginPrompt>
    )
}

export function LoyaltyButton() {
    return (
        <SmartLoginPrompt 
            action="loyalty_program"
            onSuccess={() => router.push('/loyalty')}
        >
            <button className="btn-secondary">
                Chương trình tích điểm
            </button>
        </SmartLoginPrompt>
    )
}
```

### **4.2. Auto-login After Checkout**
```javascript
// services/checkout.js
class CheckoutService {
    async completeGuestCheckout(orderData) {
        try {
            // Complete guest order
            const response = await fetch('/api/v1/orders/guest-checkout/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(orderData)
            })
            
            const result = await response.json()
            
            if (result.success) {
                // Suggest account creation after successful order
                this.suggestAccountCreation(orderData.email, orderData.phone, result.data.order_id)
            }
            
            return result
        } catch (error) {
            console.error('Checkout failed:', error)
            throw error
        }
    }
    
    suggestAccountCreation(email, phone, orderId) {
        // Show modal suggesting account creation
        const modal = document.createElement('div')
        modal.innerHTML = `
            <div class="modal-overlay">
                <div class="modal-content">
                    <h3>Tạo tài khoản để theo dõi đơn hàng?</h3>
                    <p>Tạo tài khoản để dễ dàng theo dõi đơn hàng #${orderId} và tham gia chương trình tích điểm.</p>
                    <div class="modal-actions">
                        <button id="create-account" class="btn-primary">Tạo tài khoản</button>
                        <button id="skip" class="btn-secondary">Bỏ qua</button>
                    </div>
                </div>
            </div>
        `
        
        document.body.appendChild(modal)
        
        // Handle account creation
        modal.querySelector('#create-account').onclick = () => {
            this.createAccountFromGuest(email, phone)
            modal.remove()
        }
        
        modal.querySelector('#skip').onclick = () => {
            modal.remove()
        }
    }
    
    async createAccountFromGuest(email, phone) {
        try {
            const response = await fetch('/api/v1/auth/create-from-guest/', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, phone })
            })
            
            const result = await response.json()
            
            if (result.success) {
                // Auto login
                authManager.setTokens(
                    result.data.access_token,
                    result.data.refresh_token,
                    result.data.user
                )
                
                // Show success message
                showToast('Tài khoản đã được tạo thành công! Bạn có thể theo dõi đơn hàng trong mục "Tài khoản".')
            }
        } catch (error) {
            console.error('Account creation failed:', error)
        }
    }
}
```

---

## **5. Order Tracking Without Login**

### **5.1. Guest Order Tracking**
```python
# views.py
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import GuestOrder, Order

def track_order_guest(request, order_id):
    """Tracking đơn hàng không cần đăng nhập"""
    token = request.GET.get('token')
    
    if not token:
        return render(request, 'orders/track_order_form.html')
    
    # Tìm guest order
    guest_order = get_object_or_404(
        GuestOrder, 
        order_id=order_id, 
        verification_token=token
    )
    
    # Hoặc tìm user order (nếu đã convert)
    user_order = Order.objects.filter(order_id=order_id).first()
    
    order = user_order or guest_order
    
    context = {
        'order': order,
        'is_guest': not user_order,
        'tracking_steps': get_tracking_steps(order)
    }
    
    return render(request, 'orders/track_order_detail.html', context)

def get_tracking_steps(order):
    """Lấy các bước tracking"""
    steps = [
        {'name': 'Đặt hàng', 'completed': True, 'date': order.created_at},
        {'name': 'Xác nhận', 'completed': order.status in ['confirmed', 'processing', 'shipped', 'delivered']},
        {'name': 'Đang chuẩn bị', 'completed': order.status in ['processing', 'shipped', 'delivered']},
        {'name': 'Đang giao', 'completed': order.status in ['shipped', 'delivered']},
        {'name': 'Hoàn thành', 'completed': order.status == 'delivered'},
    ]
    return steps
```

### **5.2. SMS/Email Tracking Links**
```python
# services/notification.py
class OrderNotificationService:
    @staticmethod
    def send_order_updates(order, status_change):
        """Gửi thông báo cập nhật đơn hàng"""
        
        # Tạo tracking URL
        if hasattr(order, 'verification_token'):  # Guest order
            tracking_url = f"{settings.SITE_URL}/track-order/{order.order_id}/?token={order.verification_token}"
        else:  # User order
            tracking_url = f"{settings.SITE_URL}/account/orders/{order.order_id}/"
        
        # Email notification
        send_email(
            to=order.email,
            subject=f"Cập nhật đơn hàng #{order.order_id}",
            template="emails/order_status_update.html",
            context={
                'order': order,
                'status_change': status_change,
                'tracking_url': tracking_url
            }
        )
        
        # SMS notification
        sms_message = f"Đơn hàng #{order.order_id} {status_change}. Theo dõi: {tracking_url}"
        send_sms(order.phone, sms_message)
```

---

## **6. Loyalty Program Integration**

### **6.1. Lazy Loyalty Enrollment**
```python
# loyalty/services.py
class LoyaltyService:
    @staticmethod
    def check_loyalty_eligibility(email, phone):
        """Kiểm tra điều kiện tham gia loyalty"""
        # Tính tổng đơn hàng (cả guest và user)
        guest_total = GuestOrder.objects.filter(
            email=email, phone=phone, status='completed'
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        user_total = 0
        user = User.objects.filter(email=email).first()
        if user:
            user_total = Order.objects.filter(
                user=user, status='completed'
            ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        total_spent = guest_total + user_total
        order_count = GuestOrder.objects.filter(email=email, phone=phone).count()
        
        return {
            'eligible': total_spent >= 500000 or order_count >= 2,  # 500k hoặc 2 đơn
            'total_spent': total_spent,
            'order_count': order_count,
            'points_earned': int(total_spent / 1000)  # 1 điểm / 1000đ
        }
    
    @staticmethod
    def auto_enroll_loyalty(user):
        """Tự động tham gia loyalty khi đăng nhập"""
        eligibility = LoyaltyService.check_loyalty_eligibility(
            user.email, user.phone
        )
        
        if eligibility['eligible']:
            profile, created = UserProfile.objects.get_or_create(user=user)
            profile.loyalty_points = eligibility['points_earned']
            profile.loyalty_tier = LoyaltyService.calculate_tier(eligibility['points_earned'])
            profile.save()
            
            return True
        return False
```

---

*Authentication Strategy này đảm bảo UX mượt mà với minimal friction, chỉ yêu cầu đăng nhập khi thực sự cần thiết.*
