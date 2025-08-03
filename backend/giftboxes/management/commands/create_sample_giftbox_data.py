"""
Management command to create sample gift box data for testing.
"""

from django.core.management.base import BaseCommand
from django.utils.text import slugify
from decimal import Decimal

from giftboxes.models import GiftBoxTemplate, GiftBoxVariant


class Command(BaseCommand):
    help = 'Create sample gift box templates and variants for testing'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before creating new data',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing gift box data...')
            GiftBoxVariant.objects.all().delete()
            GiftBoxTemplate.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Cleared existing data'))

        self.stdout.write('Creating sample gift box templates...')
        
        # Create Birthday Templates
        birthday_baby = self.create_template(
            name_vi="Hộp quà sinh nhật Baby",
            name_en="Birthday Gift Box Baby",
            description_vi="Hộp quà sinh nhật đặc biệt dành cho bé 0-3 tuổi với những món đồ dễ thương và an toàn.",
            description_en="Special birthday gift box for babies 0-3 years old with cute and safe items.",
            template_type="birthday",
            age_group="baby",
            base_price=Decimal('150000'),
            min_items=2,
            max_items=6
        )
        
        birthday_girls = self.create_template(
            name_vi="Hộp quà sinh nhật Girls",
            name_en="Birthday Gift Box Girls",
            description_vi="Hộp quà sinh nhật xinh xắn dành cho bé gái 2-10 tuổi với phong cách công chúa.",
            description_en="Beautiful birthday gift box for girls 2-10 years old with princess style.",
            template_type="birthday",
            age_group="girls",
            base_price=Decimal('200000'),
            min_items=3,
            max_items=8
        )
        
        birthday_boys = self.create_template(
            name_vi="Hộp quà sinh nhật Boys",
            name_en="Birthday Gift Box Boys",
            description_vi="Hộp quà sinh nhật năng động dành cho bé trai 2-10 tuổi với phong cách thể thao.",
            description_en="Dynamic birthday gift box for boys 2-10 years old with sporty style.",
            template_type="birthday",
            age_group="boys",
            base_price=Decimal('200000'),
            min_items=3,
            max_items=8
        )
        
        # Create Newborn Templates
        newborn_unisex = self.create_template(
            name_vi="Hộp quà chào đời",
            name_en="Newborn Welcome Gift Box",
            description_vi="Hộp quà chào đời đặc biệt cho bé sơ sinh với những món đồ thiết yếu và dễ thương.",
            description_en="Special welcome gift box for newborns with essential and cute items.",
            template_type="newborn",
            age_group="baby",
            base_price=Decimal('300000'),
            min_items=4,
            max_items=10,
            is_featured=True
        )
        
        # Create Seasonal Templates
        seasonal_spring = self.create_template(
            name_vi="Hộp quà mùa xuân",
            name_en="Spring Season Gift Box",
            description_vi="Hộp quà mùa xuân tươi mới với những món đồ màu sắc tươi sáng.",
            description_en="Fresh spring gift box with bright and colorful items.",
            template_type="seasonal",
            age_group="unisex",
            base_price=Decimal('180000'),
            min_items=2,
            max_items=7
        )
        
        # Create Holiday Templates
        holiday_christmas = self.create_template(
            name_vi="Hộp quà Giáng sinh",
            name_en="Christmas Gift Box",
            description_vi="Hộp quà Giáng sinh ấm áp với chủ đề màu đỏ và trắng.",
            description_en="Warm Christmas gift box with red and white theme.",
            template_type="holiday",
            age_group="unisex",
            base_price=Decimal('250000'),
            min_items=3,
            max_items=9,
            is_featured=True
        )

        self.stdout.write(self.style.SUCCESS('Created gift box templates'))
        
        # Create variants for each template
        templates = GiftBoxTemplate.objects.all()
        for template in templates:
            self.create_variants_for_template(template)
        
        self.stdout.write(self.style.SUCCESS('Created gift box variants'))
        # Create discount codes and pricing rules
        self.create_discount_codes()
        self.create_pricing_rules()

        self.stdout.write(self.style.SUCCESS('Sample gift box data created successfully!'))

    def create_template(self, **kwargs):
        """Create a gift box template with SEO fields."""
        slug = slugify(kwargs['name_vi'])
        
        # Add SEO fields
        kwargs.update({
            'slug': slug,
            'seo_title_vi': f"{kwargs['name_vi']} - Kaydence & Kaiser",
            'seo_title_en': f"{kwargs.get('name_en', kwargs['name_vi'])} - Kaydence & Kaiser",
            'seo_description_vi': kwargs['description_vi'][:160],
            'seo_description_en': kwargs.get('description_en', kwargs['description_vi'])[:160],
        })
        
        template = GiftBoxTemplate.objects.create(**kwargs)
        self.stdout.write(f'Created template: {template.name_vi}')
        return template

    def create_variants_for_template(self, template):
        """Create variants for a gift box template."""
        
        # Seal variants
        seal_variants = [
            {
                'name_vi': 'Seal hình tim',
                'name_en': 'Heart Seal',
                'description_vi': 'Seal dán hình tim dễ thương',
                'description_en': 'Cute heart-shaped seal sticker',
                'variant_type': 'seal',
                'price': Decimal('15000'),
                'color': 'Hồng',
                'is_default': True
            },
            {
                'name_vi': 'Seal hình sao',
                'name_en': 'Star Seal',
                'description_vi': 'Seal dán hình ngôi sao lấp lánh',
                'description_en': 'Sparkling star-shaped seal sticker',
                'variant_type': 'seal',
                'price': Decimal('15000'),
                'color': 'Vàng'
            },
            {
                'name_vi': 'Seal tên bé',
                'name_en': 'Custom Name Seal',
                'description_vi': 'Seal dán có tên bé được cá nhân hóa',
                'description_en': 'Personalized seal with baby\'s name',
                'variant_type': 'seal',
                'price': Decimal('25000'),
                'color': 'Tùy chọn'
            }
        ]
        
        # Box variants
        box_variants = [
            {
                'name_vi': 'Hộp giấy cao cấp',
                'name_en': 'Premium Paper Box',
                'description_vi': 'Hộp giấy cao cấp với thiết kế sang trọng',
                'description_en': 'Premium paper box with elegant design',
                'variant_type': 'box',
                'price': Decimal('0'),
                'material': 'Giấy cao cấp',
                'is_default': True
            },
            {
                'name_vi': 'Hộp gỗ thông',
                'name_en': 'Pine Wood Box',
                'description_vi': 'Hộp gỗ thông tự nhiên có thể tái sử dụng',
                'description_en': 'Natural pine wood box that can be reused',
                'variant_type': 'box',
                'price': Decimal('80000'),
                'material': 'Gỗ thông'
            },
            {
                'name_vi': 'Hộp gỗ sồi',
                'name_en': 'Oak Wood Box',
                'description_vi': 'Hộp gỗ sồi cao cấp với khắc tên',
                'description_en': 'Premium oak wood box with name engraving',
                'variant_type': 'box',
                'price': Decimal('150000'),
                'material': 'Gỗ sồi'
            }
        ]
        
        # Card variants
        card_variants = [
            {
                'name_vi': 'Thiệp chúc mừng',
                'name_en': 'Greeting Card',
                'description_vi': 'Thiệp chúc mừng với thiết kế dễ thương',
                'description_en': 'Greeting card with cute design',
                'variant_type': 'card',
                'price': Decimal('20000'),
                'material': 'Giấy mỹ thuật',
                'is_default': True
            },
            {
                'name_vi': 'Thiệp pop-up',
                'name_en': 'Pop-up Card',
                'description_vi': 'Thiệp pop-up 3D độc đáo',
                'description_en': 'Unique 3D pop-up card',
                'variant_type': 'card',
                'price': Decimal('45000'),
                'material': 'Giấy đặc biệt'
            },
            {
                'name_vi': 'Thiệp cá nhân hóa',
                'name_en': 'Personalized Card',
                'description_vi': 'Thiệp được cá nhân hóa với tên và lời chúc',
                'description_en': 'Personalized card with name and custom message',
                'variant_type': 'card',
                'price': Decimal('35000'),
                'material': 'Giấy cao cấp'
            }
        ]
        
        # Ribbon variants
        ribbon_variants = [
            {
                'name_vi': 'Ruy băng satin',
                'name_en': 'Satin Ribbon',
                'description_vi': 'Ruy băng satin mềm mại',
                'description_en': 'Soft satin ribbon',
                'variant_type': 'ribbon',
                'price': Decimal('10000'),
                'material': 'Satin',
                'color': 'Hồng',
                'is_default': True
            },
            {
                'name_vi': 'Ruy băng nhung',
                'name_en': 'Velvet Ribbon',
                'description_vi': 'Ruy băng nhung cao cấp',
                'description_en': 'Premium velvet ribbon',
                'variant_type': 'ribbon',
                'price': Decimal('18000'),
                'material': 'Nhung',
                'color': 'Đỏ'
            }
        ]
        
        # Create all variants for this template
        all_variants = seal_variants + box_variants + card_variants + ribbon_variants
        
        for variant_data in all_variants:
            variant_data['template'] = template
            variant = GiftBoxVariant.objects.create(**variant_data)
            self.stdout.write(f'  Created variant: {variant.name_vi} for {template.name_vi}')

    def create_discount_codes(self):
        """Create sample discount codes."""
        from giftboxes.models import DiscountCode
        from django.utils import timezone
        from datetime import timedelta

        self.stdout.write('Creating discount codes...')

        # Welcome discount
        DiscountCode.objects.create(
            code='WELCOME10',
            name_vi='Chào mừng khách hàng mới',
            name_en='Welcome New Customer',
            description_vi='Giảm 10% cho đơn hàng đầu tiên',
            description_en='10% off for first order',
            discount_type='percentage',
            discount_value=10,
            min_order_amount=200000,
            max_discount_amount=50000,
            usage_limit=100,
            usage_limit_per_user=1,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=90),
            is_active=True
        )

        # Birthday special
        DiscountCode.objects.create(
            code='BIRTHDAY20',
            name_vi='Ưu đãi sinh nhật',
            name_en='Birthday Special',
            description_vi='Giảm 20% cho hộp quà sinh nhật',
            description_en='20% off for birthday gift boxes',
            discount_type='percentage',
            discount_value=20,
            min_order_amount=300000,
            max_discount_amount=100000,
            usage_limit=50,
            usage_limit_per_user=2,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=60),
            is_active=True
        )

        # Fixed amount discount
        DiscountCode.objects.create(
            code='SAVE50K',
            name_vi='Giảm 50,000đ',
            name_en='Save 50,000đ',
            description_vi='Giảm ngay 50,000đ cho đơn hàng từ 500,000đ',
            description_en='Save 50,000đ for orders over 500,000đ',
            discount_type='fixed',
            discount_value=50000,
            min_order_amount=500000,
            usage_limit=30,
            usage_limit_per_user=1,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=30),
            is_active=True
        )

        # Free shipping
        DiscountCode.objects.create(
            code='FREESHIP',
            name_vi='Miễn phí vận chuyển',
            name_en='Free Shipping',
            description_vi='Miễn phí vận chuyển cho đơn hàng từ 300,000đ',
            description_en='Free shipping for orders over 300,000đ',
            discount_type='free_shipping',
            discount_value=30000,
            min_order_amount=300000,
            usage_limit=200,
            usage_limit_per_user=3,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=120),
            is_active=True
        )

        self.stdout.write(self.style.SUCCESS('Created discount codes'))

    def create_pricing_rules(self):
        """Create sample pricing rules."""
        from giftboxes.models import PricingRule
        from django.utils import timezone
        from datetime import timedelta

        self.stdout.write('Creating pricing rules...')

        # Bulk discount rule
        PricingRule.objects.create(
            name_vi='Giảm giá mua số lượng lớn',
            name_en='Bulk Discount',
            rule_type='bulk_discount',
            conditions={'min_quantity': 5},
            discount_type='percentage',
            discount_value=15,
            max_discount_amount=75000,
            priority=10,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=365),
            is_active=True
        )

        # Combo discount rule
        PricingRule.objects.create(
            name_vi='Giảm giá combo sản phẩm',
            name_en='Combo Discount',
            rule_type='combo_discount',
            conditions={'required_categories': ['clothing', 'accessories']},
            discount_type='percentage',
            discount_value=12,
            max_discount_amount=60000,
            priority=8,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=365),
            is_active=True
        )

        # Seasonal discount rule
        PricingRule.objects.create(
            name_vi='Giảm giá mùa xuân',
            name_en='Spring Discount',
            rule_type='seasonal_discount',
            conditions={'season_start': '03-01', 'season_end': '05-31'},
            discount_type='percentage',
            discount_value=10,
            max_discount_amount=50000,
            priority=5,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=365),
            is_active=True
        )

        # Loyalty discount rule
        PricingRule.objects.create(
            name_vi='Ưu đãi khách hàng VIP',
            name_en='VIP Customer Discount',
            rule_type='loyalty_discount',
            conditions={'required_tier': 'gold'},
            discount_type='percentage',
            discount_value=25,
            max_discount_amount=125000,
            priority=15,
            valid_from=timezone.now(),
            valid_until=timezone.now() + timedelta(days=365),
            is_active=True
        )

        self.stdout.write(self.style.SUCCESS('Created pricing rules'))
