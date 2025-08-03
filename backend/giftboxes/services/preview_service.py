"""
Gift Box Preview Service

This service handles preview generation and image creation for gift boxes.
"""

import io
import base64
import qrcode
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings
from django.core.files.base import ContentFile
from typing import Dict, List, Optional, Tuple

from ..models import GiftBox, PreviewTheme, GiftBoxShare


class PreviewService:
    """Service for generating gift box previews."""
    
    def __init__(self):
        self.default_theme = self.get_default_theme()
    
    def get_default_theme(self) -> Dict:
        """Get default theme settings."""
        return {
            'background_color': '#FFFFFF',
            'text_color': '#333333',
            'accent_color': '#CCA590',
            'layout_type': 'grid',
            'item_spacing': 15,
            'border_radius': 8
        }
    
    def generate_preview_data(self, gift_box: GiftBox, theme: Optional[PreviewTheme] = None) -> Dict:
        """Generate preview data for gift box."""
        theme_settings = self.default_theme
        if theme:
            theme_settings.update({
                'background_color': theme.background_color,
                'text_color': theme.text_color,
                'accent_color': theme.accent_color,
                'layout_type': theme.layout_type,
                'item_spacing': theme.item_spacing,
                'border_radius': theme.border_radius
            })
        
        # Get gift box items
        items = []
        for item in gift_box.items.select_related('product').all():
            product = item.product
            items.append({
                'id': item.id,
                'name': product.name_vi,
                'price': float(item.price),
                'quantity': item.quantity,
                'image_url': getattr(product, 'image_url', None) or '/static/images/placeholder.jpg',
                'category': getattr(product, 'category', {}).get('name', 'Product') if hasattr(product, 'category') else 'Product'
            })
        
        # Get selected variants
        variants = []
        for variant_selection in gift_box.selected_variants.select_related('variant').all():
            variant = variant_selection.variant
            variants.append({
                'id': variant.id,
                'name': variant.name_vi,
                'type': variant.variant_type,
                'price': float(variant.price),
                'image_url': getattr(variant, 'image_url', None) or '/static/images/variant-placeholder.jpg'
            })
        
        return {
            'gift_box': {
                'id': str(gift_box.id),
                'name': gift_box.name,
                'template': {
                    'name': gift_box.template.name_vi,
                    'base_price': float(gift_box.template.base_price)
                },
                'total_price': float(gift_box.total_price),
                'custom_message': gift_box.custom_message,
                'recipient_name': gift_box.recipient_name,
                'recipient_age': gift_box.recipient_age
            },
            'items': items,
            'variants': variants,
            'theme': theme_settings,
            'layout': self.calculate_layout(items, variants, theme_settings)
        }
    
    def calculate_layout(self, items: List[Dict], variants: List[Dict], theme: Dict) -> Dict:
        """Calculate optimal layout for items."""
        total_items = len(items) + len(variants)
        
        if total_items <= 4:
            grid_cols = 2
            grid_rows = 2
        elif total_items <= 6:
            grid_cols = 3
            grid_rows = 2
        elif total_items <= 9:
            grid_cols = 3
            grid_rows = 3
        else:
            grid_cols = 4
            grid_rows = (total_items + 3) // 4
        
        return {
            'type': theme.get('layout_type', 'grid'),
            'grid_cols': grid_cols,
            'grid_rows': grid_rows,
            'item_width': 120,
            'item_height': 120,
            'spacing': theme.get('item_spacing', 15)
        }
    
    def generate_preview_image(self, gift_box: GiftBox, theme: Optional[PreviewTheme] = None, 
                             width: int = 800, height: int = 600) -> bytes:
        """Generate preview image for gift box."""
        try:
            # Create image
            img = Image.new('RGB', (width, height), color='white')
            draw = ImageDraw.Draw(img)
            
            # Get preview data
            preview_data = self.generate_preview_data(gift_box, theme)
            theme_settings = preview_data['theme']
            
            # Draw background
            bg_color = theme_settings.get('background_color', '#FFFFFF')
            if bg_color.startswith('#'):
                bg_color = bg_color[1:]
            bg_rgb = tuple(int(bg_color[i:i+2], 16) for i in (0, 2, 4))
            img.paste(bg_rgb, (0, 0, width, height))
            
            # Draw title
            try:
                title_font = ImageFont.truetype("arial.ttf", 24)
            except:
                title_font = ImageFont.load_default()
            
            title = f"Gift Box: {gift_box.name}"
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (width - title_width) // 2
            
            text_color = theme_settings.get('text_color', '#333333')
            if text_color.startswith('#'):
                text_color = text_color[1:]
            text_rgb = tuple(int(text_color[i:i+2], 16) for i in (0, 2, 4))
            
            draw.text((title_x, 30), title, fill=text_rgb, font=title_font)
            
            # Draw items grid
            layout = preview_data['layout']
            start_y = 80
            item_width = layout['item_width']
            item_height = layout['item_height']
            spacing = layout['spacing']
            cols = layout['grid_cols']
            
            # Calculate grid positioning
            total_grid_width = cols * item_width + (cols - 1) * spacing
            start_x = (width - total_grid_width) // 2
            
            # Draw items
            all_items = preview_data['items'] + preview_data['variants']
            for i, item in enumerate(all_items[:12]):  # Limit to 12 items
                row = i // cols
                col = i % cols
                
                x = start_x + col * (item_width + spacing)
                y = start_y + row * (item_height + spacing)
                
                # Draw item box
                accent_color = theme_settings.get('accent_color', '#CCA590')
                if accent_color.startswith('#'):
                    accent_color = accent_color[1:]
                accent_rgb = tuple(int(accent_color[i:i+2], 16) for i in (0, 2, 4))
                
                draw.rectangle([x, y, x + item_width, y + item_height], 
                             outline=accent_rgb, width=2)
                
                # Draw item name
                try:
                    item_font = ImageFont.truetype("arial.ttf", 12)
                except:
                    item_font = ImageFont.load_default()
                
                item_name = item['name'][:15] + "..." if len(item['name']) > 15 else item['name']
                name_bbox = draw.textbbox((0, 0), item_name, font=item_font)
                name_width = name_bbox[2] - name_bbox[0]
                name_x = x + (item_width - name_width) // 2
                
                draw.text((name_x, y + item_height + 5), item_name, fill=text_rgb, font=item_font)
            
            # Draw footer info
            footer_text = f"Total: {gift_box.total_price:,.0f}đ"
            if gift_box.custom_message:
                footer_text += f" • {gift_box.custom_message[:30]}..."
            
            try:
                footer_font = ImageFont.truetype("arial.ttf", 16)
            except:
                footer_font = ImageFont.load_default()
            
            footer_bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
            footer_width = footer_bbox[2] - footer_bbox[0]
            footer_x = (width - footer_width) // 2
            
            draw.text((footer_x, height - 50), footer_text, fill=text_rgb, font=footer_font)
            
            # Convert to bytes
            img_buffer = io.BytesIO()
            img.save(img_buffer, format='PNG', quality=95)
            return img_buffer.getvalue()
            
        except Exception as e:
            # Return placeholder image on error
            return self.generate_placeholder_image(width, height, str(e))
    
    def generate_placeholder_image(self, width: int = 800, height: int = 600, error_msg: str = "") -> bytes:
        """Generate placeholder image."""
        img = Image.new('RGB', (width, height), color='#F5F5F5')
        draw = ImageDraw.Draw(img)
        
        # Draw placeholder text
        text = "Preview not available"
        if error_msg:
            text += f"\n{error_msg}"
        
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        draw.text((x, y), text, fill='#666666', font=font)
        
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        return img_buffer.getvalue()
    
    def generate_qr_code(self, url: str, size: int = 200) -> bytes:
        """Generate QR code for sharing URL."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(url)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        img = img.resize((size, size), Image.Resampling.LANCZOS)
        
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        return img_buffer.getvalue()
