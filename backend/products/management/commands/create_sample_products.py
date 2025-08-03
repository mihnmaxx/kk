"""
Management command to create sample products for testing.
"""

from django.core.management.base import BaseCommand
from products.models import Category, Product, ProductVariant, ProductImage


class Command(BaseCommand):
    help = 'Create sample products for testing'

    def handle(self, *args, **options):
        # Create categories
        baby_category, created = Category.objects.get_or_create(
            slug='baby-0-3',
            defaults={
                'name_vi': 'Baby 0-3 tuổi',
                'name_en': 'Baby 0-3 Years',
                'description_vi': 'Sản phẩm dành cho bé từ 0-3 tuổi',
                'description_en': 'Products for babies 0-3 years old',
                'age_group': 'baby',
                'is_active': True,
                'is_featured': True,
                'sort_order': 1
            }
        )

        girls_category, _ = Category.objects.get_or_create(
            slug='girls-2-10',
            defaults={
                'name_vi': 'Girls 2-10 tuổi',
                'name_en': 'Girls 2-10 Years',
                'description_vi': 'Sản phẩm dành cho bé gái từ 2-10 tuổi',
                'description_en': 'Products for girls 2-10 years old',
                'age_group': 'girls',
                'is_active': True,
                'is_featured': True,
                'sort_order': 2
            }
        )

        boys_category, _ = Category.objects.get_or_create(
            slug='boys-2-10',
            defaults={
                'name_vi': 'Boys 2-10 tuổi',
                'name_en': 'Boys 2-10 Years',
                'description_vi': 'Sản phẩm dành cho bé trai từ 2-10 tuổi',
                'description_en': 'Products for boys 2-10 years old',
                'age_group': 'boys',
                'is_active': True,
                'is_featured': True,
                'sort_order': 3
            }
        )
        
        # Create sample products
        products_data = [
            {
                'name_vi': 'Áo thun cotton cho bé',
                'name_en': 'Cotton T-shirt for Baby',
                'slug': 'cotton-tshirt-baby',
                'description_vi': 'Áo thun cotton mềm mại, thoáng mát cho bé',
                'description_en': 'Soft, breathable cotton t-shirt for baby',
                'short_description_vi': 'Áo thun cotton cao cấp',
                'short_description_en': 'Premium cotton t-shirt',
                'category': baby_category,
                'sku': 'BABY-TSHIRT-001',
                'price': 150000,
                'sale_price': 120000,
                'stock_quantity': 50,
                'age_group': 'baby',
                'gender': 'unisex',
                'material': 'Cotton',
                'is_active': True,
                'is_featured': True
            },
            {
                'name_vi': 'Váy hoa cho bé gái',
                'name_en': 'Floral Dress for Girls',
                'slug': 'floral-dress-girls',
                'description_vi': 'Váy hoa xinh xắn cho bé gái',
                'description_en': 'Beautiful floral dress for girls',
                'short_description_vi': 'Váy hoa xinh xắn',
                'short_description_en': 'Beautiful floral dress',
                'category': girls_category,
                'sku': 'GIRLS-DRESS-001',
                'price': 250000,
                'sale_price': 200000,
                'stock_quantity': 30,
                'age_group': 'girls',
                'gender': 'girl',

                'material': 'Cotton blend',
                'is_active': True,
                'is_featured': True
            },
            {
                'name_vi': 'Quần short thể thao cho bé trai',
                'name_en': 'Sports Shorts for Boys',
                'slug': 'sports-shorts-boys',
                'description_vi': 'Quần short thể thao thoải mái cho bé trai',
                'description_en': 'Comfortable sports shorts for boys',
                'short_description_vi': 'Quần short thể thao',
                'short_description_en': 'Sports shorts',
                'category': boys_category,
                'sku': 'BOYS-SHORTS-001',
                'price': 180000,
                'stock_quantity': 40,
                'age_group': 'boys',
                'gender': 'boy',
                'material': 'Polyester',
                'is_active': True,
                'is_featured': False
            },
            {
                'name_vi': 'Set đồ ngủ cho bé',
                'name_en': 'Baby Pajama Set',
                'slug': 'baby-pajama-set',
                'description_vi': 'Set đồ ngủ mềm mại cho bé ngủ ngon',
                'description_en': 'Soft pajama set for comfortable sleep',
                'short_description_vi': 'Set đồ ngủ mềm mại',
                'short_description_en': 'Soft pajama set',
                'category': baby_category,
                'sku': 'BABY-PAJAMA-001',
                'price': 300000,
                'sale_price': 250000,
                'stock_quantity': 25,
                'age_group': 'baby',
                'gender': 'unisex',
                'material': 'Cotton',
                'is_active': True,
                'is_featured': True
            },
            {
                'name_vi': 'Áo khoác denim cho bé gái',
                'name_en': 'Denim Jacket for Girls',
                'slug': 'denim-jacket-girls',
                'description_vi': 'Áo khoác denim thời trang cho bé gái',
                'description_en': 'Fashionable denim jacket for girls',
                'short_description_vi': 'Áo khoác denim thời trang',
                'short_description_en': 'Fashionable denim jacket',
                'category': girls_category,
                'sku': 'GIRLS-JACKET-001',
                'price': 350000,
                'stock_quantity': 20,
                'age_group': 'girls',
                'gender': 'girl',
                'material': 'Denim',
                'is_active': True,
                'is_featured': False
            }
        ]
        
        created_products = []
        for product_data in products_data:
            product = Product.objects.create(**product_data)
            created_products.append(product)
            
            # Create variants for some products
            if product.sku == 'BABY-TSHIRT-001':
                ProductVariant.objects.create(
                    product=product,
                    name='Size S - Trắng',
                    sku=f'{product.sku}-S-WHITE',
                    price=product.price,
                    sale_price=product.sale_price,
                    stock_quantity=20,
                    color='Trắng',
                    size='S',
                    is_active=True
                )
                ProductVariant.objects.create(
                    product=product,
                    name='Size M - Hồng',
                    sku=f'{product.sku}-M-PINK',
                    price=product.price,
                    sale_price=product.sale_price,
                    stock_quantity=15,
                    color='Hồng',
                    size='M',
                    is_active=True
                )
            
            self.stdout.write(
                self.style.SUCCESS(f'Created product: {product.name_vi}')
            )
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {len(created_products)} products and 3 categories')
        )
