"""
Management command to create sample product bundles for recommendation system.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from giftboxes.models import ProductBundle, BundleProduct


class Command(BaseCommand):
    help = 'Create sample product bundles for recommendation system'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing bundles before creating new ones',
        )
    
    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing bundles...')
            ProductBundle.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing bundles cleared'))
        
        self.stdout.write('Creating sample product bundles...')
        
        # Check if we have products to work with
        try:
            from products.models import Product
            products = list(Product.objects.filter(is_active=True)[:20])
            
            if not products:
                self.stdout.write(
                    self.style.WARNING('No products found. Please create products first.')
                )
                return
            
        except ImportError:
            self.stdout.write(
                self.style.WARNING('Products app not available. Creating bundles without products.')
            )
            products = []
        
        bundles_data = [
            {
                'name_vi': 'Bộ outfit hoàn chỉnh cho bé gái',
                'name_en': 'Complete Outfit Set for Girls',
                'description_vi': 'Bộ trang phục hoàn chỉnh bao gồm áo, quần và phụ kiện',
                'description_en': 'Complete outfit set including top, bottom and accessories',
                'bundle_type': 'outfit',
                'age_group': 'girls',
                'occasion': 'general',
                'discount_percentage': 15.0,
                'product_count': 3
            },
            {
                'name_vi': 'Bộ phụ kiện cho bé trai',
                'name_en': 'Accessories Set for Boys',
                'description_vi': 'Bộ phụ kiện thời trang cho bé trai năng động',
                'description_en': 'Fashion accessories set for active boys',
                'bundle_type': 'accessories',
                'age_group': 'boys',
                'occasion': 'general',
                'discount_percentage': 12.0,
                'product_count': 4
            },
            {
                'name_vi': 'Bộ đồ sinh nhật đặc biệt',
                'name_en': 'Special Birthday Set',
                'description_vi': 'Bộ trang phục đặc biệt cho ngày sinh nhật của bé',
                'description_en': 'Special outfit set for baby\'s birthday',
                'bundle_type': 'occasion',
                'age_group': 'baby',
                'occasion': 'birthday',
                'discount_percentage': 20.0,
                'product_count': 2
            },
            {
                'name_vi': 'Bộ đồ mùa xuân',
                'name_en': 'Spring Collection Set',
                'description_vi': 'Bộ sưu tập mùa xuân với màu sắc tươi sáng',
                'description_en': 'Spring collection with bright colors',
                'bundle_type': 'seasonal',
                'age_group': 'unisex',
                'occasion': 'seasonal',
                'discount_percentage': 10.0,
                'product_count': 3
            },
            {
                'name_vi': 'Bộ đồ cho bé sơ sinh',
                'name_en': 'Newborn Essential Set',
                'description_vi': 'Bộ đồ thiết yếu cho bé sơ sinh',
                'description_en': 'Essential clothing set for newborns',
                'bundle_type': 'age_specific',
                'age_group': 'baby',
                'occasion': 'newborn',
                'discount_percentage': 18.0,
                'product_count': 5
            }
        ]
        
        created_count = 0
        
        for bundle_data in bundles_data:
            # Calculate prices (mock calculation since we might not have real products)
            base_price = Decimal('150000')  # Base price per item
            product_count = bundle_data.pop('product_count')
            original_price = base_price * product_count
            
            discount_percentage = Decimal(str(bundle_data['discount_percentage']))
            bundle_price = original_price * (1 - discount_percentage / 100)
            
            bundle = ProductBundle.objects.create(
                **bundle_data,
                original_price=original_price,
                bundle_price=bundle_price,
                view_count=0,
                purchase_count=0,
                is_featured=(created_count < 2)  # First 2 bundles are featured
            )
            
            # Add products to bundle if available
            if products and len(products) >= product_count:
                selected_products = products[:product_count]
                for i, product in enumerate(selected_products):
                    BundleProduct.objects.create(
                        bundle=bundle,
                        product=product,
                        quantity=1,
                        is_primary=(i == 0)  # First product is primary
                    )
                
                # Recalculate prices based on actual products
                bundle.calculate_prices()
            
            created_count += 1
            self.stdout.write(f'  Created bundle: {bundle.name_vi}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} product bundles')
        )
