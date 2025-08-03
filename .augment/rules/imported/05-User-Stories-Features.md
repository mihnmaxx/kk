---
type: "agent_requested"
description: "Example description"
---
# **User Stories & Features - Kaydence & Kaiser**

---

## **1. User Personas**

### **1.1. Mẹ Lan - Mẹ bỉm sữa (28 tuổi)**
- **Mục tiêu**: Mua quần áo chất lượng, an toàn cho con
- **Thách thức**: Bận rộn, ít thời gian mua sắm
- **Thiết bị**: Chủ yếu dùng điện thoại
- **Hành vi**: Thích mua hàng online, quan tâm reviews

### **1.2. Chú Minh - Chú ruột (35 tuổi)**
- **Mục tiêu**: Tặng quà ý nghĩa cho cháu
- **Thách thức**: Không biết chọn gì phù hợp
- **Thiết bị**: Laptop và điện thoại
- **Hành vi**: Thích tính năng gợi ý, hộp quà có sẵn

### **1.3. Cô Hoa - Nhân viên HR (32 tuổi)**
- **Mục tiêu**: Mua số lượng lớn cho chương trình tri ân
- **Thách thức**: Cần giá tốt, giao hàng đúng hạn
- **Thiết bị**: Chủ yếu laptop
- **Hành vi**: So sánh giá, cần hóa đơn VAT

---

## **2. Epic 1: E-Commerce Foundation**

### **2.1. Browsing & Discovery**

#### **US-001: Xem danh mục sản phẩm**
**Là** khách hàng  
**Tôi muốn** xem sản phẩm theo danh mục (Baby/Girls/Boys)  
**Để** dễ dàng tìm đồ phù hợp với con mình  

**Acceptance Criteria:**
- [ ] Hiển thị 3 danh mục chính: Baby (0-3), Girls (2-10), Boys (2-10)
- [ ] Mỗi danh mục có sub-categories: Quần áo, Phụ kiện, Đồ chơi
- [ ] Grid layout: 2 cột mobile, 3 cột tablet, 4 cột desktop
- [ ] Lazy loading cho performance
- [ ] Filter theo giá, size, màu sắc

#### **US-002: Tìm kiếm sản phẩm**
**Là** khách hàng  
**Tôi muốn** tìm kiếm sản phẩm theo từ khóa  
**Để** nhanh chóng tìm thấy món đồ cần mua  

**Acceptance Criteria:**
- [ ] Search bar ở header, luôn hiển thị
- [ ] Auto-suggest khi gõ (debounce 300ms)
- [ ] Tìm theo tên, mô tả, SKU
- [ ] Highlight từ khóa trong kết quả
- [ ] Lưu lịch sử tìm kiếm

#### **US-003: Xem chi tiết sản phẩm**
**Là** khách hàng  
**Tôi muốn** xem thông tin chi tiết sản phẩm  
**Để** đưa ra quyết định mua hàng  

**Acceptance Criteria:**
- [ ] Image gallery với zoom, swipe
- [ ] Thông tin: tên, giá, mô tả, chất liệu
- [ ] Size guide interactive
- [ ] Reviews từ khách hàng khác
- [ ] 2 nút: "Mua ngay" và "Thêm vào hộp quà"
- [ ] Related products

### **2.2. Shopping Cart**

#### **US-004: Quản lý giỏ hàng thống nhất**
**Là** khách hàng  
**Tôi muốn** có một giỏ hàng chứa tất cả items  
**Để** thanh toán một lần cho mọi thứ  

**Acceptance Criteria:**
- [ ] Hiển thị 3 loại items: Sản phẩm riêng, Hộp quà, Outfit
- [ ] Tính tổng tiền tự động
- [ ] Cập nhật số lượng real-time
- [ ] Xóa items dễ dàng
- [ ] Lưu cart khi chưa đăng nhập (localStorage)
- [ ] Sync cart khi đăng nhập

#### **US-005: Chuyển đổi sản phẩm thành hộp quà**
**Là** khách hàng  
**Tôi muốn** chuyển sản phẩm riêng lẻ thành hộp quà  
**Để** tạo món quà đặc biệt hơn  

**Acceptance Criteria:**
- [ ] Nút "Chuyển thành hộp quà" trong cart
- [ ] Wizard hướng dẫn từng bước
- [ ] Chọn variants: seal, hộp, thiệp
- [ ] Gợi ý sản phẩm bổ sung
- [ ] Preview hộp quà trước khi confirm
- [ ] Cập nhật giá real-time

---

## **3. Epic 2: Create Your Own Outfit**

### **3.1. Outfit Builder Interface**

#### **US-006: Chọn độ tuổi cho outfit**
**Là** khách hàng  
**Tôi muốn** chọn độ tuổi phù hợp  
**Để** thấy sản phẩm phù hợp với con mình  

**Acceptance Criteria:**
- [ ] 3 tabs: Baby (0-3), Girls (2-10), Boys (2-10)
- [ ] Thay đổi sản phẩm khi switch tab
- [ ] URL update theo selection
- [ ] Responsive trên mobile

#### **US-007: Tạo outfit với 3 slots**
**Là** khách hàng  
**Tôi muốn** phối đồ với 3 slot khác nhau  
**Để** tạo outfit hoàn chỉnh cho bé  

**Acceptance Criteria:**
- [ ] Slot 1: Phụ kiện đầu (Headbands, Hats, Hair Bows)
- [ ] Slot 2: Quần áo chính (Dresses, Tops, Onepieces)
- [ ] Slot 3: Phụ kiện khác (Shoes, Socks, Accessories)
- [ ] Click slot → dropdown categories
- [ ] Product carousel trong mỗi category
- [ ] Preview real-time khi chọn

#### **US-008: Preview và chia sẻ outfit**
**Là** khách hàng  
**Tôi muốn** xem trước và chia sẻ outfit  
**Để** lưu lại hoặc khoe với bạn bè  

**Acceptance Criteria:**
- [ ] Canvas render outfit image
- [ ] Download PNG/JPG
- [ ] Generate shareable URL
- [ ] Social sharing (Facebook, Instagram)
- [ ] Save outfit to account (nếu đăng nhập)

### **3.2. Outfit Management**

#### **US-009: Thêm outfit vào giỏ hàng**
**Là** khách hàng  
**Tôi muốn** mua toàn bộ outfit  
**Để** có bộ đồ hoàn chỉnh cho bé  

**Acceptance Criteria:**
- [ ] Nút "Add to Cart" khi đã chọn đủ items
- [ ] Hiển thị tổng giá trước khi add
- [ ] Thêm cả 3 items cùng lúc
- [ ] Hiển thị trong cart như "Outfit"
- [ ] Có thể edit outfit từ cart

---

## **4. Epic 3: Gift Box System**

### **4.1. Gift Box Creation**

#### **US-010: Tạo hộp quà từ đầu**
**Là** khách hàng  
**Tôi muốn** tạo hộp quà tùy chỉnh  
**Để** tặng món quà độc đáo cho bé  

**Acceptance Criteria:**
- [ ] Wizard 7 bước rõ ràng
- [ ] Chọn base gift box (size/capacity)
- [ ] Chọn variants: seal (+30k-50k), hộp gỗ (+50k-100k), thiệp (+20k-40k)
- [ ] Chọn sản phẩm: Quần áo (bắt buộc), Phụ kiện, Đồ chơi
- [ ] Tính giá real-time
- [ ] Progress indicator

#### **US-011: Hệ thống gợi ý thông minh**
**Là** khách hàng  
**Tôi muốn** được gợi ý sản phẩm phù hợp  
**Để** tạo hộp quà hoàn hảo mà không cần suy nghĩ nhiều  

**Acceptance Criteria:**
- [ ] Gợi ý theo độ tuổi đã chọn
- [ ] Gợi ý theo giới tính
- [ ] "Khách hàng thường chọn thêm..."
- [ ] "Phù hợp với độ tuổi của bé"
- [ ] "Bé nhà bạn sẽ thích thêm món này!"
- [ ] Có thể bỏ qua gợi ý

#### **US-012: Preview hộp quà 2D**
**Là** khách hàng  
**Tôi muốn** xem trước hộp quà  
**Để** biết nó sẽ trông như thế nào  

**Acceptance Criteria:**
- [ ] Render hình ảnh 2D theo seal đã chọn
- [ ] Hiển thị danh sách sản phẩm bên trong
- [ ] Tổng giá rõ ràng
- [ ] Có thể quay lại edit
- [ ] Lưu preview image

### **4.2. Gift Box Presets**

#### **US-013: Chọn hộp quà có sẵn**
**Là** khách hàng bận rộn  
**Tôi muốn** chọn hộp quà đã chuẩn bị sẵn  
**Để** mua nhanh mà không cần tùy chỉnh  

**Acceptance Criteria:**
- [ ] Hộp quà sinh nhật theo độ tuổi
- [ ] Hộp quà newborn (0-6 tháng)
- [ ] Hộp quà theo mùa (xuân hè, thu đông)
- [ ] Hộp quà theo giới tính
- [ ] Preview trước khi mua
- [ ] Giá cố định, rõ ràng

---

## **5. Epic 4: Payment & Checkout**

### **5.1. Checkout Process**

#### **US-014: Thanh toán đơn giản**
**Là** khách hàng  
**Tôi muốn** thanh toán nhanh chóng  
**Để** hoàn tất đơn hàng mà không mất thời gian  

**Acceptance Criteria:**
- [ ] Form thông tin giao hàng đơn giản
- [ ] Chọn hình thức: Giao hàng thường/Gửi quà
- [ ] 3 phương thức: PayOS/VietQR, MoMo, QR tĩnh
- [ ] Generate QR code tự động
- [ ] Countdown timer cho QR code

#### **US-015: Xác nhận thanh toán tự động**
**Là** khách hàng  
**Tôi muốn** được xác nhận ngay khi thanh toán  
**Để** biết đơn hàng đã thành công  

**Acceptance Criteria:**
- [ ] Webhook xử lý payment real-time
- [ ] SMS xác nhận ngay lập tức
- [ ] Email confirmation với chi tiết đơn hàng
- [ ] Cập nhật trạng thái đơn hàng
- [ ] Redirect đến trang success

---

## **6. Epic 5: Guest Shopping & Smart Authentication**

### **6.1. Guest Shopping Experience**

#### **US-016: Mua hàng không cần đăng nhập**
**Là** khách hàng mới
**Tôi muốn** mua hàng mà không cần tạo tài khoản
**Để** tiết kiệm thời gian và tránh rườm rà

**Acceptance Criteria:**
- [ ] Browse và add to cart không cần đăng nhập
- [ ] Checkout chỉ cần email + phone
- [ ] Tạo guest order với verification token
- [ ] Gửi tracking link qua email/SMS
- [ ] Lưu cart trong localStorage/session

#### **US-017: Tracking đơn hàng guest**
**Là** khách hàng guest
**Tôi muốn** theo dõi đơn hàng qua link trong email/SMS
**Để** biết tình trạng giao hàng mà không cần đăng nhập

**Acceptance Criteria:**
- [ ] URL tracking với token: /track-order/{order_id}/?token={token}
- [ ] Hiển thị chi tiết đơn hàng và trạng thái
- [ ] Timeline tracking steps
- [ ] Không cần authentication
- [ ] Mobile-friendly tracking page

### **6.2. Smart Authentication**

#### **US-018: Đăng nhập khi cần thiết**
**Là** khách hàng
**Tôi muốn** được nhắc đăng nhập chỉ khi thực sự cần
**Để** có trải nghiệm mượt mà nhất

**Acceptance Criteria:**
- [ ] Prompt đăng nhập cho: loyalty, order history, save outfit
- [ ] Modal đăng nhập với context message
- [ ] Google OAuth + email/password options
- [ ] Auto-redirect sau khi đăng nhập thành công
- [ ] Long-term token (30 ngày access, 1 năm refresh)

#### **US-019: Chuyển đổi guest sang user**
**Là** khách hàng guest đã mua hàng
**Tôi muốn** tạo tài khoản để quản lý đơn hàng dễ hơn
**Để** theo dõi lịch sử và tham gia loyalty program

**Acceptance Criteria:**
- [ ] Suggest tạo tài khoản sau checkout thành công
- [ ] Merge guest orders vào user account
- [ ] Auto-login sau khi tạo tài khoản
- [ ] Tính toán loyalty points từ guest orders
- [ ] Email welcome với thông tin tài khoản

### **6.3. Order Management**

#### **US-020: Xem lịch sử đơn hàng (Authenticated)**
**Là** khách hàng đã đăng nhập
**Tôi muốn** xem tất cả đơn hàng của mình
**Để** theo dõi và mua lại nếu cần

**Acceptance Criteria:**
- [ ] List tất cả đơn hàng (bao gồm guest orders đã merge)
- [ ] Filter theo trạng thái, thời gian
- [ ] Chi tiết từng đơn hàng với tracking
- [ ] Reorder functionality
- [ ] Download invoice/receipt

---

## **7. Epic 6: Marketing & Engagement**

### **7.1. Email Marketing**

#### **US-018: Email tự động**
**Là** khách hàng  
**Tôi muốn** nhận thông tin hữu ích  
**Để** biết về sản phẩm mới và khuyến mãi  

**Acceptance Criteria:**
- [ ] Welcome email khi đăng ký
- [ ] Order confirmation email
- [ ] Abandoned cart reminder
- [ ] Birthday email với voucher
- [ ] New product announcements

### **7.2. Loyalty Program**

#### **US-019: Tích điểm thành viên**
**Là** khách hàng thường xuyên  
**Tôi muốn** được ưu đãi khi mua nhiều  
**Để** tiết kiệm chi phí và có trải nghiệm tốt hơn  

**Acceptance Criteria:**
- [ ] 4 hạng: Bronze, Silver, Gold, Platinum
- [ ] Tích điểm theo số tiền chi tiêu
- [ ] Đổi điểm lấy voucher
- [ ] Ưu đãi theo hạng thành viên
- [ ] Early access sản phẩm mới

---

## **8. Epic 7: Admin Dashboard**

### **8.1. Product Management**

#### **US-020: Quản lý sản phẩm**
**Là** admin  
**Tôi muốn** quản lý sản phẩm dễ dàng  
**Để** cập nhật catalog nhanh chóng  

**Acceptance Criteria:**
- [ ] CRUD operations cho products
- [ ] Bulk upload từ CSV
- [ ] Image management
- [ ] Inventory tracking
- [ ] KiotViet sync status

### **8.2. Order Management**

#### **US-021: Xử lý đơn hàng**
**Là** admin  
**Tôi muốn** xử lý đơn hàng hiệu quả  
**Để** đảm bảo giao hàng đúng hạn  

**Acceptance Criteria:**
- [ ] Dashboard tổng quan đơn hàng
- [ ] Filter theo trạng thái, ngày
- [ ] Bulk actions (confirm, ship, cancel)
- [ ] Print shipping labels
- [ ] Auto sync với KiotViet

---

## **9. Performance Requirements**

### **9.1. Technical Requirements**
- **Page Load Time**: < 3 giây
- **Mobile PageSpeed**: > 90 điểm
- **Uptime**: > 99.9%
- **Concurrent Users**: 1000+ users
- **Database Response**: < 100ms

### **9.2. Business Requirements**
- **Conversion Rate**: > 2.5%
- **Cart Abandonment**: < 60%
- **Mobile Traffic**: > 70%
- **Customer Satisfaction**: > 4.5/5
- **Return Customer Rate**: > 30%

---

*User stories này sẽ được chia thành các sprint 2-3 tuần để phát triển từng tính năng một cách có hệ thống.*
