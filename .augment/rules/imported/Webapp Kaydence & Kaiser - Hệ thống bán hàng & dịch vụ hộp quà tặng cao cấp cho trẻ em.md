---
type: "agent_requested"
description: "Example description"
---
# **Webapp Kaydence & Kaiser**

## Hệ thống bán hàng & dịch vụ hộp quà tặng cao cấp cho trẻ em

1. # **Tổng quan dự án**

   

**Kaydence & Kaiser** là một thương hiệu sản xuất đồ cao cấp, chuyên biệt dành cho trẻ em, tập trung vào việc bán quần áo, phụ kiện và tạo ra những hộp quà tặng độc đáo, được cá nhân hóa theo từng bé. Đây không chỉ là một website bán hàng và quản lý cho doanh nghiệp thông thường mà còn là nơi ba mẹ, người thân có thể tạo ra những món quà ý nghĩa với trải nghiệm mua sắm đặc biệt.

2. # **Chức năng chính của hệ thống**

## **1\. Landing Page & Blog System**

| Tính năng | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Landing Page** | Trang chủ marketing conversion-focused | *Hero section \+ product showcase \+ testimonials* |
| **SEO Optimization** | Meta tags, structured data, sitemap | *Next.js SSG \+ schema markup* |
| **Blog System** | Hệ thống blog với CMS | *Rich text editor \+ media management* |
| **Bài viết SEO** | Content marketing cho từ khóa target | *SEO-friendly URLs \+ meta optimization* |
| **Dynamic CTA** | Call-to-action components linh động | *Reusable CTA blocks trong content* |
| **Content API** | REST API cho quản lý nội dung | *Headless CMS architecture* |

## **2\. Trang bán hàng chính (E-Commerce)**

| Tính năng | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Danh mục sản phẩm** | Phân loại theo độ tuổi, giới tính và bộ sưu tập | *Phân loại: 0-2 tuổi, 3-6 tuổi, bé trai/gái* |
| **Sản phẩm chính** | Quần áo, phụ kiện, đồ chơi | *Khăn quấn, núm ti, yếm ăn dặm, bộ sưu tập quần áo cao cấp* |
| **Tìm kiếm nhanh** | Tìm kiếm theo từ khóa | *Elasticsearch hoặc Algolia integration* |
| **Bộ lọc thông minh** | Lọc theo giá, độ tuổi, danh mục, giới tính, bộ sưu tập | *Real-time filtering với Ajax* |
| **Trang chi tiết sản phẩm** | Hình ảnh zoom, mô tả, variants | *Image carousel \+ zoom effect* |
| **Tùy chọn đặc biệt** | "Thêm vào giỏ hàng" hoặc "Thêm vào hộp quà" | *Dual-mode purchase system* |

## **2.1\. Tính năng "Create Your Own K&K Outfit"**

| Tính năng | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Outfit Builder Interface** | Giao diện tạo outfit với 3 slot sản phẩm | *Interactive drag-and-drop or click-to-select interface* |
| **Phân loại theo độ tuổi** | Baby (0-3 tuổi), Girls (2-10 tuổi), Boys (2-10 tuổi) | *Age-based product filtering and categorization* |
| **3-Slot System** | Slot 1: Phụ kiện đầu, Slot 2: Quần áo chính, Slot 3: Phụ kiện khác | *Flexible slot system with category restrictions* |
| **Dropdown Menu Selection** | Click vào slot → Chọn danh mục → Xem carousel sản phẩm | *Dynamic dropdown with product carousel* |
| **Real-time Preview** | Hình ảnh outfit cập nhật ngay khi chọn sản phẩm | *Live outfit visualization with product images* |
| **URL State Management** | URL thay đổi theo lựa chọn để có thể bookmark/share | *Query parameters: ?col01=headbands&col02=dresses&col03=blank* |
| **Product Carousel** | Hiển thị sản phẩm trong từng danh mục với navigation | *Horizontal scrollable product gallery* |
| **Download Feature** | Tải hình ảnh outfit về máy dưới dạng PNG/JPG | *Canvas-based image generation and download* |
| **Add to Cart Integration** | Thêm toàn bộ outfit vào giỏ hàng với một click | *Bulk add to cart functionality* |
| **Share Link** | Chia sẻ outfit qua URL | *URL sharing functionality* |
| **Responsive Design** | Tối ưu cho mobile và desktop | *Touch-friendly interface for mobile users* |

### **2.1.1. Cấu trúc dữ liệu Outfit Builder**

```json
{
  "outfit_id": "uuid",
  "category": "girls|boys|baby",
  "slots": {
    "slot_1": {
      "category": "headbands|hats|hair_bows",
      "product_id": "uuid",
      "product_sku": "HEADBAND_001",
      "product_name": "Organic Cotton Headband - Pippa Pink",
      "product_image": "url",
      "product_price": 25000
    },
    "slot_2": {
      "category": "dresses|tops|bottoms",
      "product_id": "uuid",
      "product_sku": "DRESS_001",
      "product_name": "Organic Cotton Meadow Dress - Pippa Pink",
      "product_image": "url",
      "product_price": 350000
    },
    "slot_3": {
      "category": "blank|shoes|accessories",
      "product_id": null,
      "product_sku": null,
      "product_name": null,
      "product_image": null,
      "product_price": 0
    }
  },
  "total_price": 375000,
  "created_at": "2025-08-02T10:00:00Z",
  "share_url": "https://kaydencekaiser.com/outfit/abc123"
}
```

### **2.1.2. API Endpoints cho Outfit Builder**

| Endpoint | Method | Mô tả | Ghi chú |
| ----- | ----- | ----- | ----- |
| **GET /api/outfit-builder/categories** | GET | Lấy danh sách categories theo độ tuổi | *Age-based category filtering* |
| **GET /api/outfit-builder/products** | GET | Lấy sản phẩm theo category và slot | *?category=headbands&slot=1&age_group=girls* |
| **POST /api/outfit-builder/create** | POST | Tạo outfit mới | *Save outfit configuration* |
| **GET /api/outfit-builder/:id** | GET | Lấy thông tin outfit theo ID | *Load saved outfit* |
| **POST /api/outfit-builder/share** | POST | Tạo shareable link | *Generate public share URL* |
| **POST /api/outfit-builder/download** | POST | Tạo hình ảnh outfit để download | *Generate outfit image* |
| **POST /api/outfit-builder/add-to-cart** | POST | Thêm outfit vào giỏ hàng | *Bulk add products to cart* |

## **3\. Giỏ hàng & Thanh toán (Phiên bản mới - Unified Cart System)**

| Tính năng | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Giỏ hàng tổng (Unified Cart)** | Một giỏ hàng duy nhất chứa cả hộp quà và sản phẩm riêng lẻ | *Single cart with multiple item types* |
| **Phân loại hiển thị** | Hiển thị riêng biệt: "Hộp quà" và "Sản phẩm riêng lẻ" | *Categorized cart sections with visual separation* |
| **Hộp quà với variant pricing** | Mỗi hộp quà có giá cơ bản + phụ phí variant (seal, hộp gỗ, thiệp) | *Dynamic pricing calculation system* |
| **Sản phẩm trong hộp quà** | Sản phẩm được chọn vào hộp quà không áp dụng giá bán riêng | *Gift box products use bundle pricing* |
| **Chuyển đổi sản phẩm** | Chuyển sản phẩm riêng lẻ thành hộp quà ngay trong giỏ hàng | *Product-to-giftbox conversion feature* |
| **Hệ thống gợi ý** | AI gợi ý sản phẩm phù hợp cho hộp quà và cross-selling | *ML-based recommendation engine* |
| **Quản lý giỏ hàng** | Cộng gộp, sửa số lượng, xóa, chuyển đổi loại sản phẩm | *Advanced cart management with conversion* |
| **Tính toán giá tổng** | Tự động tính tổng tiền cho cả hộp quà và sản phẩm riêng lẻ | *Real-time total calculation* |
| **Thanh toán QR** | PayOS, Momo, QR CODE tĩnh cho toàn bộ giỏ hàng | *Webhook integration cho auto-confirm* |
| **Xác nhận tự động** | Chuyển trạng thái "Đã thanh toán \- không hoàn tiền" | *Payment webhook \+ status update* |

### **3.1. Cấu trúc Hộp quà với Variant Pricing**

| Component | Mô tả | Cách tính giá | Ghi chú kỹ thuật |
| ----- | ----- | ----- | ----- |
| **Giá cơ bản hộp quà** | Giá khởi điểm cho hộp quà (theo size/capacity) | Giá cố định theo loại hộp | *Base price configuration* |
| **Variant Seal** | Tùy chọn loại seal (thường, cao cấp, premium) | + Phụ phí theo loại seal | *Seal variant pricing* |
| **Variant Hộp gỗ** | Tùy chọn chất liệu hộp (carton, gỗ thường, gỗ cao cấp) | + Phụ phí theo chất liệu | *Box material pricing* |
| **Variant Thiệp** | Tùy chọn loại thiệp (không, thiệp thường, thiệp cao cấp) | + Phụ phí theo loại thiệp | *Card variant pricing* |
| **Sản phẩm trong hộp** | Quần áo, phụ kiện, đồ chơi được chọn vào hộp | Không tính giá riêng, đã bao gồm trong giá hộp | *Bundle pricing - no individual product pricing* |

### **3.2. Luồng chuyển đổi sản phẩm thành hộp quà**

| Bước | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Bước 1** | Người dùng chọn sản phẩm riêng lẻ trong giỏ hàng | *Product selection in cart* |
| **Bước 2** | Nhấn nút "Chuyển thành hộp quà" | *Conversion trigger button* |
| **Bước 3** | Hệ thống hiển thị wizard tạo hộp quà với sản phẩm đã chọn | *Gift box creation wizard* |
| **Bước 4** | Chọn variant (seal, hộp gỗ, thiệp) | *Variant selection interface* |
| **Bước 5** | Gợi ý thêm sản phẩm phù hợp vào hộp | *AI-powered product suggestions* |
| **Bước 6** | Xác nhận và cập nhật giỏ hàng | *Cart update with new gift box* |

**Về cổng thanh toán:**

| Cổng thanh toán | Hình thức hỗ trợ | Phí giao dịch | Thời gian chi trả | Hạn mức | Thủ tục cần chuẩn bị |
| ----- | ----- | ----- | ----- | ----- | ----- |
| **MoMo** | Ví, QR, redirect, link thanh toán | \~2.2–3.0% \+ VND3.650 Đối với các thẻ quốc tế; 2.500đ đối với xử lý giao dịch thường | Real-time kết quả | 1.000 – 50 triệu VND | Giấy phép, định danh, hợp đồng |
| **PayOS / VietQR** | QR code VietQR (ngân hàng Việt Nam) | (\*) | Real-time tiền về ngân hàng | Cao linh hoạt | Xác thực CCCD, tài khoản ngân hàng Hỗ trợ VietQR |
| **VNPay** | QR, thẻ, e-wallet, chuyển khoản | \~1.2–2% | T+1 / T+2 | Tùy hợp đồng | Giấy phép, hợp đồng VNPay \+ ngân hàng |
| **QR CODE tĩnh** | QR (Không hỗ trợ kiểm tra giao dịch tự động) | không tốn phí | ngay lập tức | Theo hạn mức tài khoản ngân hàng | Không cần thủ tục |

(\*) *Đang có chương trình miễn phí 100 lượt giao dịch mỗi tháng, có áp dụng cho tài khoản cá nhân \- Khi quá số lượng miễn phí/ tháng có thể cân nhắc mua gói lượt giao dịch theo năm với phí trên mỗi giao dịch là 1,990đ*

## **4\. Flow tùy chỉnh hộp quà (Gift Box Customizer) - Phiên bản mới**

### **4.1. Flow tạo hộp quà từ đầu**

| Bước | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Bước 1** | Chọn loại hộp quà (size/capacity) | *Base gift box selection với giá cơ bản* |
| **Bước 2** | Chọn variant Seal (thường/cao cấp/premium) | *Seal variant pricing calculation* |
| **Bước 3** | Chọn variant Hộp gỗ (carton/gỗ thường/gỗ cao cấp) | *Box material variant pricing* |
| **Bước 4** | Chọn variant Thiệp (không/thường/cao cấp) | *Card variant pricing* |
| **Bước 5** | Chọn sản phẩm: Quần áo (bắt buộc) | *Product selection - clothing category* |
| **Bước 6** | Chọn sản phẩm: Phụ kiện (tùy chọn) | *Product selection - accessories category* |
| **Bước 7** | Chọn sản phẩm: Đồ chơi (tùy chọn) | *Product selection - toys category* |
| **Bước 8** | Hệ thống gợi ý sản phẩm bổ sung | *AI-powered product recommendations* |
| **Bước 9** | Tùy chỉnh thiệp và lời chúc (nếu có chọn thiệp) | *Card template \+ custom text* |
| **Bước 10** | Preview tổng thể hộp quà | *Dynamic preview với Fabric.js* |
| **Bước 11** | Xác nhận và thêm vào giỏ hàng | *Add to unified cart* |

### **4.2. Flow chuyển đổi từ sản phẩm riêng lẻ**

| Bước | Mô tả chi tiết | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Bước 1** | Người dùng có sản phẩm riêng lẻ trong giỏ hàng | *Existing individual products in cart* |
| **Bước 2** | Nhấn "Chuyển thành hộp quà" | *Conversion trigger button* |
| **Bước 3** | Chọn loại hộp quà phù hợp | *Gift box size based on selected products* |
| **Bước 4** | Chọn variant (Seal, Hộp gỗ, Thiệp) | *Variant selection with pricing* |
| **Bước 5** | Hệ thống gợi ý sản phẩm bổ sung | *Smart recommendations based on existing selection* |
| **Bước 6** | Xác nhận chuyển đổi | *Convert individual products to gift box* |
| **Bước 7** | Cập nhật giỏ hàng | *Update cart with new gift box item* |

### **4.3. Hệ thống gợi ý sản phẩm thông minh**

| Loại gợi ý | Mô tả | Thuật toán | Ghi chú kỹ thuật |
| ----- | ----- | ----- | ----- |
| **Gợi ý theo độ tuổi** | Dựa trên độ tuổi của bé | *Age-based filtering* | *Product age compatibility matrix* |
| **Gợi ý theo giới tính** | Dựa trên giới tính của bé | *Gender-based recommendations* | *Product gender tagging system* |
| **Gợi ý theo danh mục** | Bổ sung sản phẩm từ danh mục còn thiếu | *Category completion logic* | *Ensure balanced gift box content* |
| **Gợi ý theo giá trị** | Tối ưu hóa giá trị hộp quà | *Value optimization algorithm* | *Maximize perceived value within budget* |
| **Gợi ý theo xu hướng** | Sản phẩm phổ biến, trending | *Popularity-based recommendations* | *Sales data and trend analysis* |
| **Gợi ý cross-selling** | Sản phẩm thường mua cùng | *Collaborative filtering* | *"Customers who bought this also bought"* |

## **5\. Hệ thống vận chuyển**

Tích hợp theo Kiotviet.

## **6\. Tích hợp KiotViet cho hệ thống hộp quà** [(chi tiết phần VI)](#vi.-tính-năng-nâng-cao-&-đồng-bộ-với-kiotviet-api-sdk)

| Tính năng | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Đồng bộ sản phẩm** | Sync danh mục từ KiotViet | *KiotViet API integration* |
| **Đồng bộ tồn kho** | Realtime hoặc định kỳ cho từng variant | *5-10 phút interval hoặc webhook* |
| **Quản lý SKU hộp quà** | Mỗi variant (seal, hộp gỗ, thiệp) là SKU riêng | *Separate SKU for each gift box variant* |
| **Quản lý SKU sản phẩm** | Sản phẩm trong hộp quà vẫn là SKU riêng | *Individual product SKUs maintained* |
| **Xử lý đơn hàng hộp quà** | Gửi về KiotViet với từng variant riêng biệt | *Detailed order breakdown* |
|  | \- Hộp quà: Gửi từng variant (seal, hộp gỗ, thiệp) | *Gift box variants as separate line items* |
|  | \- Sản phẩm: Gửi từng sản phẩm trong hộp | *Individual products as line items* |
|  | \- Hóa đơn website: Hiển thị tổng hợp | *Consolidated display on website invoice* |
|  | \- Hóa đơn KiotViet: Hiển thị chi tiết từng item | *Detailed breakdown in KiotViet invoice* |
| **Đồng bộ tồn kho thông minh** | Kiểm tra tồn kho từng variant và sản phẩm | *Smart inventory validation* |
| **Báo cáo tách biệt** | Báo cáo riêng cho hộp quà và sản phẩm riêng lẻ | *Separate analytics for gift boxes vs individual products* |

## **6.1. Cấu trúc dữ liệu cho hệ thống hộp quà mới**

### **Cart Structure (Unified Cart)**
```json
{
  "cart_id": "uuid",
  "user_id": "uuid",
  "items": [
    {
      "type": "gift_box",
      "gift_box_id": "uuid",
      "base_price": 500000,
      "variants": {
        "seal": {"type": "premium", "price": 50000, "sku": "SEAL_PREMIUM"},
        "box_material": {"type": "wood_premium", "price": 100000, "sku": "BOX_WOOD_PREMIUM"},
        "card": {"type": "premium", "price": 30000, "sku": "CARD_PREMIUM"}
      },
      "products": [
        {"product_id": "uuid", "sku": "SHIRT_001", "quantity": 1, "original_price": 200000, "gift_box_price": 0},
        {"product_id": "uuid", "sku": "TOY_001", "quantity": 1, "original_price": 150000, "gift_box_price": 0}
      ],
      "total_price": 680000,
      "quantity": 1
    },
    {
      "type": "individual_product",
      "product_id": "uuid",
      "sku": "PANTS_001",
      "price": 300000,
      "quantity": 2,
      "total_price": 600000
    }
  ],
  "total_amount": 1280000
}
```

### **API Endpoints mới**

| Endpoint | Method | Mô tả | Ghi chú |
| ----- | ----- | ----- | ----- |
| **POST /api/cart/convert-to-giftbox** | POST | Chuyển sản phẩm riêng lẻ thành hộp quà | *Product conversion API* |
| **GET /api/recommendations/giftbox** | GET | Gợi ý sản phẩm cho hộp quà | *AI-powered recommendations* |
| **POST /api/giftbox/calculate-price** | POST | Tính giá hộp quà với variants | *Dynamic pricing calculation* |
| **GET /api/giftbox/variants** | GET | Lấy danh sách variants có sẵn | *Variant configuration* |
| **POST /api/cart/unified** | POST | Thêm item vào giỏ hàng tổng | *Unified cart management* |

3. # **Hệ thống quản trị (Admin Dashboard)**

| Module | Chức năng | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Quản lý sản phẩm** | Tạo, sửa, xóa, liên kết KiotViet SKU | *CRUD operations \+ SKU mapping* |
| **Quản lý đơn hàng** | Lọc theo trạng thái | *Chờ xác nhận, đã thanh toán, đang giao… Đồng bộ theo Kiotviet* |
| **Quản lý mẫu hộp** | Tạo/xóa/cấu hình slot \+ preview | *Template management system. Đồng bộ theo Kiotviet* |
| **Quản lý Outfit Builder** | Cấu hình categories, slots, và product mapping | *Outfit Builder configuration management* |
|  | \- Quản lý categories theo độ tuổi | *Age-based category management* |
|  | \- Cấu hình slot restrictions | *Define which categories can go in which slots* |
|  | \- Analytics outfit phổ biến | *Popular outfit combinations tracking* |
|  | \- Quản lý shared outfits | *Manage public shared outfit links* |
| **Cấu hình hệ thống** | Mẫu bìa, thiệp, gợi ý sản phẩm | *Content management system. Đồng bộ theo Kiotviet*  |
| **Dashboard thống kê** | Doanh thu, tỷ lệ đơn hàng, top sản phẩm | *Analytics dashboard* |
|  | \- Doanh thu theo ngày/tuần/tháng | *Time-based revenue charts* |
|  | \- Tỷ lệ đơn hộp quà / đơn thường / outfit | *Order type analytics including outfits* |
|  | \- Top sản phẩm theo slot | *Product performance by slot* |
|  | \- Outfit combinations phổ biến | *Popular outfit combination analytics* |
|  | \- Conversion rate từ outfit builder | *Outfit builder to purchase conversion* |

4. # **Công nghệ đề xuất (Tech Stack)**

## **1\. Frontend**

| Công nghệ | Mục đích | Ghi chú |
| ----- | ----- | ----- |
| **Next.js** | Framework React | *SSR \+ SSG cho SEO* |
| **Tailwind CSS** | Styling | *Responsive design* |
| **Framer Motion** | Animation | *Smooth transitions* |
| **Headless UI** | Component library | *Accessible components* |
| **Zustand** | State management | *Lightweight state management* |
| **MDX** | Markdown with JSX | *Blog content with React components* |
| **React Query** | Data fetching | *API state management* |
| **Draft.js** | Rich text editor | *WYSIWYG blog editor* |
| **HTML5 Canvas** | Outfit image generation | *For outfit preview and download feature* |
| **React DnD** | Drag and drop | *Optional: Enhanced outfit builder UX* |
| **React Hook Form** | Form management | *Outfit builder form state* |
| **Swiper.js** | Product carousel | *Touch-friendly product carousel in outfit builder* |

**2\. Backend**

| Công nghệ | Mục đích | Ghi chú |
| ----- | ----- | ----- |
| **Django REST Framework** | API Backend | *Hoặc FastAPI* |
| **PostgreSQL** | Database | *Hoặc Supabase* |
| **Redis** | Caching | *Session \+ cache management* |
| **Celery** | Task queue | *Async processing* |
| **Elasticsearch** | Search engine | *Blog search \+ product search* |
| **Django CMS** | Content management | *Blog \+ landing page content* |

## **3\. Tích hợp & Dịch vụ**

| Dịch vụ | Mục đích | Ghi chú |
| ----- | ----- | ----- |
| **PayOS SDK** | Thanh toán QR | *QR code generation* |
| **Momo API (option)** | Thanh toán mobile | *Mobile payment integration* |
| **KiotViet API** | Quản lý tồn kho | *Inventory sync* |
| **Mailgun/Sendgrid** | Email service | *Transactional emails* |
| **Google Drive API** | File storage | *Preview image upload* |
| **Google OAuth** | Authentication | *Google login only* |
| **Google Analytics** | Web analytics | *Traffic \+ conversion tracking* |
| **Google Search Console** | SEO monitoring | *Search performance tracking* |
| **Sitemap generator** | SEO sitemap | *Auto-generated XML sitemap* |

# **V. Tính năng hỗ trợ**

## **1\. Landing Page & Marketing**

| Tính năng | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Hero Section** | Banner chính với CTA mạnh | *Animated hero với product showcase* |
| **Product Showcase** | Highlight sản phẩm nổi bật | *Dynamic product grid* |
| **Testimonials** | Đánh giá khách hàng | *Customer review carousel* |
| **About Section** | Giới thiệu thương hiệu | *Brand story \+ mission* |
| **CTA Sections** | Các khu vực call-to-action | *Conversion-optimized buttons* |
| **A/B Testing** | Test hiệu quả landing page | *Split testing framework* |

## **2\. Blog & Content System**

| Tính năng | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Rich Text Editor** | Editor WYSIWYG cho admin | *Draft.js với custom blocks* |
| **Media Management** | Upload và quản lý hình ảnh | *Image optimization \+ CDN* |
| **Category System** | Phân loại bài viết | *Hierarchical categories* |
| **Tag System** | Gắn tag cho bài viết | *Multi-tag support* |
| **SEO Optimization** | Tối ưu SEO cho từng bài | *Meta tags \+ schema markup* |
| **Comment System** | Hệ thống bình luận | *Moderation \+ spam protection* |
| **URL Sharing** | Chia sẻ qua link | *URL sharing functionality* |
| **Related Posts** | Bài viết liên quan | *Content recommendation engine* |

## **3\. Dynamic CTA Components**

| Component | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Product CTA** | Nút mua sản phẩm cụ thể | *Direct product link \+ tracking* |
| **Gift Box CTA** | Nút tạo hộp quà | *Link to gift customizer* |
| **Newsletter CTA** | Đăng ký newsletter | *Email capture form* |
| **Category CTA** | Nút xem danh mục | *Category page redirect* |
| **Discount CTA** | Nút áp dụng khuyến mãi | *Coupon code integration* |
| **Contact CTA** | Nút liên hệ | *Contact form popup* |
| **Review CTA** | Nút đánh giá sản phẩm | *Review system integration* |

## **4\. SEO Features**

| Tính năng | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Meta Tags** | Title, description, keywords | *Dynamic meta generation* |
| **Schema Markup** | Structured data | *Product, Article, Organization schema* |
| **XML Sitemap** | Sitemap tự động | *Auto-generated \+ submitted to GSC* |
| **Robots.txt** | Cấu hình crawler | *SEO-friendly crawling rules* |
| **Canonical URLs** | Tránh duplicate content | *Canonical link management* |
| **Meta Preview** | Link preview optimization | *Rich link previews* |
| **Page Speed** | Tối ưu tốc độ trang | *Image optimization \+ lazy loading* |
| **Mobile SEO** | SEO cho mobile | *Mobile-first indexing ready* |

## **5\. Content API**

| Endpoint | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **GET /api/posts** | Lấy danh sách bài viết | *Pagination \+ filtering* |
| **GET /api/posts/{id}** | Chi tiết bài viết | *Full content \+ metadata* |
| **POST /api/posts** | Tạo bài viết mới | *Admin authentication required* |
| **PUT /api/posts/{id}** | Cập nhật bài viết | *Version control \+ draft mode* |
| **DELETE /api/posts/{id}** | Xóa bài viết | *Soft delete \+ restore* |
| **GET /api/categories** | Lấy danh mục | *Hierarchical structure* |
| **GET /api/tags** | Lấy danh sách tags | *Tag cloud \+ usage count* |
| **POST /api/media** | Upload media | *Image optimization \+ CDN* |

## **6\. UI/UX**

| Đặc điểm | Mô tả | Ghi chú kỹ thuật |
| ----- | ----- | ----- |
| **Mobile-first** | Tối ưu cho mẹ bỉm sữa, phụ huynh trẻ | *Responsive breakpoints* |
| **Tông màu** | Pastel, layout step-by-step | *Color palette system* |
| **Typography** | Font lớn, ảnh minh họa rõ ràng | *Accessibility compliant* |
| **Animation** | Mềm mại, smooth transitions | *60fps animations* |

## 

## **7\. Email Marketing & Thông báo**

| Loại email | Trigger | Ghi chú |
| ----- | ----- | ----- |
| **Xác nhận đơn hàng** | Sau khi đặt hàng | *Order confirmation template* |
| **Xác nhận thanh toán** | Webhook payment success | *Payment confirmation* |
| **Nhắc sinh nhật** | Scheduled task | *Birthday reminder \+ product suggestions* |
| **Gợi ý sản phẩm** | Based on age | *Age-appropriate recommendations* |
| **Newsletter** | Blog post publication | *New content notification* |
| **Abandoned cart** | Cart không checkout | *Recovery email sequence* |

## **8\. Xác nhận thanh toán**

| Phương thức | Tính năng | Ghi chú |
| ----- | ----- | ----- |
| **VietQR** | QR code generation | *Universal QR standard* |
| **Momo** | Mobile wallet | *Popular in Vietnam* |
| **Webhook** | Auto verification | *Real-time payment confirmation* |
| **Status update** | Order processing | *Automatic status transition* |

# **VI. Tính năng nâng cao & đồng bộ với Kiotviet API-SDK** {#vi.-tính-năng-nâng-cao-&-đồng-bộ-với-kiotviet-api-sdk}

**1\. Tổng hợp kỹ thuật tích hợp Kiotviet cho hệ thống hộp quà mới**

| Module | Tính năng | API KiotViet liên quan | Chiều đồng bộ | Tần suất / Trigger | Ghi chú kỹ thuật |
| ----- | ----- | ----- | ----- | ----- | ----- |
| **Categories** | Đồng bộ nhóm hàng | GET /categories, POST /categories | Từ KiotViet → Webapp | Định kỳ 5–10 phút hoặc webhook | Dùng để phân loại sản phẩm trên Webapp |
| **Products** | Đồng bộ sản phẩm | GET /products, POST /products | 2 chiều | Định kỳ hoặc khi tạo/sửa sản phẩm | Mapping SKU & category ID cần khớp |
|  | Đồng bộ tồn kho | GET /inventories | Từ KiotViet → Webapp | Định kỳ hoặc webhook | Cập nhật real-time số lượng tồn |
| **Gift Box Variants** | Đồng bộ variants hộp quà | GET /products (filter by variant type) | Từ KiotViet → Webapp | Định kỳ hoặc webhook | Seal, Box Material, Card variants |
|  | Tạo variants mới | POST /products | Webapp → KiotViet | Khi admin tạo variant mới | Tự động tạo SKU cho variant |
| **Customers** | Tạo khách hàng khi đăng ký | POST /customers | Webapp → KiotViet | Ngay sau khi user đăng ký | Trả về customerId lưu vào hệ thống |
|  | Hiển thị thông tin loyalty | GET /customers/{id} | KiotViet → Webapp | Khi user đăng nhập | Lấy điểm thưởng, nhóm khách hàng |
| **Vouchers** | Đồng bộ mã giảm giá | GET /vouchers, POST /vouchers | Từ KiotViet → Webapp | Định kỳ | Áp dụng khi thanh toán |
| **Orders - Gift Box** | Gửi đơn hàng hộp quà | POST /orders, POST /invoices | Webapp → KiotViet | Ngay sau khi thanh toán | Gửi từng variant và sản phẩm riêng biệt |
|  | Chi tiết hóa đơn | POST /invoice-details | Webapp → KiotViet | Cùng lúc với đơn hàng | Mỗi variant và sản phẩm là 1 line item |
| **Orders - Individual** | Gửi đơn hàng sản phẩm riêng | POST /orders, POST /invoices | Webapp → KiotViet | Ngay sau khi thanh toán | Gửi kèm danh sách sản phẩm & trạng thái |
| **Inventory** | Cập nhật tồn kho | GET /inventories, webhook | Từ KiotViet → Webapp | Webhook hoặc định kỳ | Kiểm tra tồn kho cho cả variants và products |
| **Webhook** | Nhận sự kiện thay đổi từ KiotViet | Webhook: product, inventory, customer, order | Từ KiotViet → Webapp | Real-time | Phải đăng ký webhook endpoint |

**2\. Luồng xử lý đồng bộ theo chức năng (FLOW) - Cập nhật cho hệ thống hộp quà**

| Tình huống | Luồng xử lý (Flow) |
| ----- | ----- |
| **1\. Người dùng đăng ký tài khoản** | ➤ Webapp gọi POST /customers (KiotViet) → Lưu customerId vào hệ thống |
| **2\. Người dùng đăng nhập** | ➤ Webapp gọi GET /customers/{id} → Lấy thông tin loyalty, nhóm thành viên |
| **3\. Tạo đơn hàng hộp quà** | ➤ Sau khi thanh toán → Gửi đơn hàng với chi tiết: <br/>• Base gift box (1 line item)<br/>• Seal variant (1 line item)<br/>• Box material variant (1 line item)<br/>• Card variant (1 line item nếu có)<br/>• Từng sản phẩm trong hộp (nhiều line items) |
| **4\. Tạo đơn hàng sản phẩm riêng lẻ** | ➤ Sau khi thanh toán → Gửi đơn hàng qua POST /orders & POST /invoices đến KiotViet |
| **5\. Tạo đơn hàng giỏ hàng tổng** | ➤ Sau khi thanh toán → Gửi 1 đơn hàng với tất cả items (hộp quà + sản phẩm riêng lẻ) |
| **6\. Chuyển đổi sản phẩm thành hộp quà** | ➤ Kiểm tra tồn kho variants → Tạo gift box mới → Cập nhật cart → Sync với KiotViet |
| **7\. Tạo mới / cập nhật sản phẩm** | ➤ Admin tạo sản phẩm mới → Gửi POST /products (Webapp → KiotViet) ➤ Ngược lại, nếu tạo ở KiotViet thì webhook sync về Webapp |
| **8\. Tạo mới / cập nhật variants** | ➤ Admin tạo variant mới (seal/box/card) → Gửi POST /products với variant info → Sync về Webapp |
| **9\. Cập nhật tồn kho** | ➤ KiotViet thay đổi tồn kho → Gửi webhook → Webapp cập nhật real-time cho cả products và variants |
| **10\. Kiểm tra tồn kho khi tạo hộp quà** | ➤ Webapp kiểm tra tồn kho từng variant và sản phẩm → Hiển thị availability real-time |
| **11\. Tạo đơn hàng từ Outfit Builder** | ➤ Sau khi thanh toán → Gửi từng sản phẩm trong outfit như đơn hàng riêng lẻ → Sync với KiotViet |
| **12\. Kiểm tra tồn kho trong Outfit Builder** | ➤ Real-time check tồn kho khi user chọn sản phẩm → Hiển thị availability trong carousel |
| **13\. Analytics Outfit Builder** | ➤ Track outfit combinations → Lưu vào database → Báo cáo admin dashboard |
| **14\. Tạo hoặc thay đổi voucher ở KiotViet** | ➤ Webapp gọi GET /vouchers theo định kỳ → Cập nhật danh sách mã giảm giá áp dụng được |
| **15\. Đồng bộ danh mục sản phẩm (Category)** | ➤ Định kỳ 5–10 phút gọi GET /categories hoặc đồng bộ thủ công từ admin |

**3\. Kỹ thuật triển khai**

| Yếu tố kỹ thuật | Mô tả triển khai |
| ----- | ----- |
| **Ngôn ngữ Backend** | Python (FastAPI) hoặc Django REST Framework |
| **Xác thực API** | OAuth 2.0: client\_id \+ client\_secret \+ retailer\_code |
| **Webhook handler** | Endpoint bảo mật (HMAC / Bearer token) xử lý realtime callback |
| **Lưu trạng thái đồng bộ** | Redis Cache hoặc PostgreSQL table để ghi log \+ lịch sử cập nhật |
| **Tần suất cronjob** | Mỗi 5–10 phút với Celery / FastAPI BackgroundTask |

**4\. Lợi ích kinh doanh khi tích hợp**

| Tính năng | Lợi ích cho doanh nghiệp |
| ----- | ----- |
| Đồng bộ tồn kho | Tránh oversell, giảm sai lệch hàng hóa |
| Tạo khách hàng tự động | Giảm thao tác thủ công cho nhân viên |
| Hiển thị điểm / nhóm thành viên | Tăng trải nghiệm, khuyến khích quay lại mua hàng |
| Đồng bộ đơn hàng → KiotViet | Tự động hóa khâu vận hành – kiểm soát doanh thu tập trung |
| Đồng bộ mã giảm giá | Dễ dàng triển khai các chiến dịch marketing |

# **💡 Giá trị cốt lõi**

1. ## **Cho khách hàng:**

* Tiện lợi: Mua sắm mọi lúc, mọi nơi *(Mobile-optimized)*  
* Độc đáo: Tạo món quà không trùng lặp *(Fabric.js customization)*  
* Ý nghĩa: Thể hiện tình yêu thương qua từng chi tiết *(Personalization engine)*  
* An toàn: Sản phẩm chất lượng, thanh toán bảo mật *(PCI compliance)*

2. ## **Cho doanh nghiệp:**

* Tăng doanh thu: Tính năng hộp quà tăng giá trị đơn hàng *(Average order value increase)*  
* Khách hàng trung thành: Trải nghiệm đặc biệt tạo sự gắn kết *(Customer retention)*  
* Quản lý hiệu quả: Tích hợp hệ thống, tự động hóa cao nếu kết nối *(KiotViet integration)*  
* Mở rộng thị trường: Tiếp cận khách hàng toàn quốc *(Scalable architecture)*  
* SEO & Marketing: Blog system tăng traffic tự nhiên *(Organic traffic growth)*  
* Content Marketing: Xây dựng thương hiệu qua nội dung *(Brand authority building)*

## **Tóm tắt các thay đổi chính trong phiên bản mới:**

### **1. Unified Cart System (Giỏ hàng tổng)**
- Một giỏ hàng duy nhất chứa cả hộp quà và sản phẩm riêng lẻ
- Thanh toán một lần cho tất cả items
- Hiển thị phân loại rõ ràng giữa hộp quà và sản phẩm riêng lẻ

### **2. Gift Box Variant Pricing (Hệ thống giá variant cho hộp quà)**
- Giá cơ bản + phụ phí cho từng variant (seal, hộp gỗ, thiệp)
- Sản phẩm trong hộp quà không tính giá riêng
- Tính toán giá động và real-time

### **3. Product-to-GiftBox Conversion (Chuyển đổi sản phẩm)**
- Chuyển sản phẩm riêng lẻ thành hộp quà ngay trong giỏ hàng
- Wizard hướng dẫn chọn variants và sản phẩm bổ sung
- Kiểm tra tồn kho real-time

### **4. gợi ý preset hộp quà (gift box presets)**
- các mẫu hộp quà được cấu hình sẵn theo chủ đề, dịp lễ, độ tuổi hoặc giới tính,…
- giúp người dùng chọn nhanh mà không cần tự tay cấu hình từng chi tiết
- rút ngắn thời gian mua hàng, đồng thời tăng CR (Conversion Rate)
- Hiển thị được trên Banner trang trang chủ

### **5. Create Your Own K&K Outfit Feature (Tính năng tạo outfit cá nhân)**
- Giao diện 3-slot cho phép tạo outfit hoàn chỉnh
- Phân loại theo độ tuổi: Baby, Girls, Boys
- Real-time preview và URL state management
- Tích hợp với giỏ hàng và hệ thống analytics
- Download outfit image và URL sharing

### **6. Email Marketing Automation (Tự động hóa Email Marketing)**
- Email welcome series cho khách hàng mới
- Abandoned cart recovery với personalization
- Birthday email campaigns với voucher tự động
- Order tracking và shipping notifications
- Cross-sell và upsell campaigns dựa trên purchase history

### **7. SMS Marketing System (Hệ thống SMS Marketing)**
- SMS confirmation cho orders và payments
- Delivery notifications với tracking links
- Flash sale và promotional campaigns
- Customer care follow-up messages
- Birthday wishes với exclusive offers

### **8. Advanced CMS & SEO (CMS nâng cao & SEO)**
- Blog system tích hợp với rich content editor
- SEO optimization với meta tags và structured data
- Automatic sitemap generation và Google indexing
- Page speed optimization và mobile-first design
- Content scheduling và publishing workflow

### **9. Loyalty & Membership Program (Chương trình thành viên)**
- 4-tier membership system (Bronze, Silver, Gold, Platinum)
- Points accumulation và redemption system
- Exclusive discounts và early access privileges
- Birthday rewards và anniversary bonuses
- Referral program với commission tracking

### **10. Advanced Analytics & Reporting (Phân tích nâng cao)**
- Google Analytics 4 integration
- Heatmap tracking với user behavior analysis
- A/B testing framework cho UI/UX optimization
- Customer journey mapping
- Conversion funnel analysis

### **11. Enhanced Security & Compliance (Bảo mật nâng cao)**
- SSL certificate và HTTPS enforcement
- PCI DSS compliance cho payment processing
- GDPR compliance với data protection
- Fraud detection và prevention system
- Automated backup và disaster recovery

### **12. Enhanced KiotViet Integration (Tích hợp KiotViet nâng cao)**
- Đồng bộ từng variant riêng biệt
- Hóa đơn chi tiết cho KiotViet, tổng hợp cho website
- Quản lý tồn kho thông minh cho cả variants và products
- Tracking outfit analytics và conversion rates
- Real-time inventory updates và low-stock alerts

## hết

*Cập nhật hệ thống hoàn chỉnh với Email Marketing, SMS, CMS, Loyalty Program, Advanced Analytics và Security: 02/08/2025*