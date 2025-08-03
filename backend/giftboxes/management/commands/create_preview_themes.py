"""
Management command to create sample preview themes.
"""

from django.core.management.base import BaseCommand
from giftboxes.models import PreviewTheme


class Command(BaseCommand):
    help = 'Create sample preview themes for gift box previews'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing themes before creating new ones',
        )
    
    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing preview themes...')
            PreviewTheme.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Existing themes cleared'))
        
        self.stdout.write('Creating sample preview themes...')
        
        themes_data = [
            {
                'name_vi': 'Classic White',
                'name_en': 'Classic White',
                'description_vi': 'Theme trắng tinh khôi, thanh lịch',
                'description_en': 'Clean and elegant white theme',
                'background_color': '#FFFFFF',
                'text_color': '#333333',
                'accent_color': '#CCA590',
                'layout_type': 'grid',
                'item_spacing': 15,
                'border_radius': 8,
                'is_premium': False,
                'sort_order': 1
            },
            {
                'name_vi': 'Pastel Pink',
                'name_en': 'Pastel Pink',
                'description_vi': 'Theme hồng pastel dịu dàng cho bé gái',
                'description_en': 'Soft pastel pink theme for girls',
                'background_color': '#FFF5F5',
                'text_color': '#2D3748',
                'accent_color': '#F687B3',
                'layout_type': 'grid',
                'item_spacing': 12,
                'border_radius': 12,
                'is_premium': False,
                'sort_order': 2
            },
            {
                'name_vi': 'Sky Blue',
                'name_en': 'Sky Blue',
                'description_vi': 'Theme xanh da trời tươi mát cho bé trai',
                'description_en': 'Fresh sky blue theme for boys',
                'background_color': '#F0F8FF',
                'text_color': '#1A365D',
                'accent_color': '#4299E1',
                'layout_type': 'grid',
                'item_spacing': 15,
                'border_radius': 10,
                'is_premium': False,
                'sort_order': 3
            },
            {
                'name_vi': 'Mint Green',
                'name_en': 'Mint Green',
                'description_vi': 'Theme xanh mint tươi mát, unisex',
                'description_en': 'Fresh mint green unisex theme',
                'background_color': '#F0FFF4',
                'text_color': '#22543D',
                'accent_color': '#68D391',
                'layout_type': 'grid',
                'item_spacing': 18,
                'border_radius': 6,
                'is_premium': False,
                'sort_order': 4
            },
            {
                'name_vi': 'Warm Beige',
                'name_en': 'Warm Beige',
                'description_vi': 'Theme be ấm áp, sang trọng',
                'description_en': 'Warm and luxurious beige theme',
                'background_color': '#FAF5F0',
                'text_color': '#744210',
                'accent_color': '#D69E2E',
                'layout_type': 'grid',
                'item_spacing': 20,
                'border_radius': 15,
                'is_premium': True,
                'sort_order': 5
            },
            {
                'name_vi': 'Lavender Dream',
                'name_en': 'Lavender Dream',
                'description_vi': 'Theme tím lavender mơ mộng',
                'description_en': 'Dreamy lavender purple theme',
                'background_color': '#FAF5FF',
                'text_color': '#553C9A',
                'accent_color': '#9F7AEA',
                'layout_type': 'grid',
                'item_spacing': 16,
                'border_radius': 20,
                'is_premium': True,
                'sort_order': 6
            },
            {
                'name_vi': 'Sunset Orange',
                'name_en': 'Sunset Orange',
                'description_vi': 'Theme cam hoàng hôn ấm áp',
                'description_en': 'Warm sunset orange theme',
                'background_color': '#FFFAF0',
                'text_color': '#C05621',
                'accent_color': '#ED8936',
                'layout_type': 'grid',
                'item_spacing': 14,
                'border_radius': 8,
                'is_premium': True,
                'sort_order': 7
            },
            {
                'name_vi': 'Minimalist Gray',
                'name_en': 'Minimalist Gray',
                'description_vi': 'Theme xám tối giản, hiện đại',
                'description_en': 'Modern minimalist gray theme',
                'background_color': '#F7FAFC',
                'text_color': '#2D3748',
                'accent_color': '#718096',
                'layout_type': 'grid',
                'item_spacing': 25,
                'border_radius': 4,
                'is_premium': True,
                'sort_order': 8
            }
        ]
        
        created_count = 0
        
        for theme_data in themes_data:
            theme = PreviewTheme.objects.create(**theme_data)
            created_count += 1
            premium_text = " (Premium)" if theme.is_premium else ""
            self.stdout.write(f'  Created theme: {theme.name_vi}{premium_text}')
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created {created_count} preview themes')
        )
