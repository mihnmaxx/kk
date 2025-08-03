"""
Services for outfit app.
"""

import os
import uuid
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
import requests
from typing import Optional, Tuple, List

from .models import Outfit, OutfitSlot


class OutfitImageGenerator:
    """
    Service to generate outfit images from 3-slot system
    """
    
    def __init__(self):
        self.canvas_width = 800
        self.canvas_height = 1000
        self.background_color = (255, 255, 255, 255)  # White background
        self.slot_positions = {
            1: (400, 200),   # Head accessories - top center
            2: (400, 500),   # Main clothing - center
            3: (400, 800),   # Other accessories - bottom center
        }
        self.default_slot_size = (200, 200)
    
    def generate_outfit_image(self, outfit: Outfit) -> Optional[str]:
        """
        Generate outfit image from slots and save to storage
        
        Args:
            outfit: Outfit instance
            
        Returns:
            str: URL of generated image or None if failed
        """
        try:
            # Create canvas
            canvas = Image.new('RGBA', (self.canvas_width, self.canvas_height), self.background_color)
            draw = ImageDraw.Draw(canvas)
            
            # Add outfit title
            self._add_title(draw, outfit.name or f"{outfit.get_category_display()} Outfit")
            
            # Get filled slots
            filled_slots = outfit.slots.filter(product__isnull=False).select_related('product')
            
            if not filled_slots.exists():
                # Create placeholder image for empty outfit
                self._add_placeholder_slots(draw)
            else:
                # Add product images for filled slots
                for slot in filled_slots:
                    self._add_slot_image(canvas, slot)
            
            # Add outfit info
            self._add_outfit_info(draw, outfit)
            
            # Save image
            image_url = self._save_image(canvas, outfit)
            
            # Update outfit with generated image URL
            if image_url:
                outfit.generated_image = image_url
                outfit.save(update_fields=['generated_image'])
            
            return image_url
            
        except Exception as e:
            print(f"Error generating outfit image: {e}")
            return None
    
    def _add_title(self, draw: ImageDraw.Draw, title: str):
        """Add outfit title to canvas"""
        try:
            # Try to use a nice font
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 32)
        except:
            # Fallback to default font
            font = ImageFont.load_default()
        
        # Calculate text position (centered)
        bbox = draw.textbbox((0, 0), title, font=font)
        text_width = bbox[2] - bbox[0]
        x = (self.canvas_width - text_width) // 2
        y = 50
        
        draw.text((x, y), title, fill=(51, 51, 51), font=font)
    
    def _add_placeholder_slots(self, draw: ImageDraw.Draw):
        """Add placeholder rectangles for empty slots"""
        slot_labels = {
            1: "Head Accessories",
            2: "Main Clothing", 
            3: "Other Accessories"
        }
        
        for slot_number, (x, y) in self.slot_positions.items():
            # Draw placeholder rectangle
            left = x - self.default_slot_size[0] // 2
            top = y - self.default_slot_size[1] // 2
            right = left + self.default_slot_size[0]
            bottom = top + self.default_slot_size[1]
            
            # Draw dashed border
            draw.rectangle([left, top, right, bottom], outline=(200, 200, 200), width=2)
            
            # Add slot label
            label = slot_labels.get(slot_number, f"Slot {slot_number}")
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            bbox = draw.textbbox((0, 0), label, font=font)
            text_width = bbox[2] - bbox[0]
            text_x = x - text_width // 2
            text_y = y - 10
            
            draw.text((text_x, text_y), label, fill=(150, 150, 150), font=font)
    
    def _add_slot_image(self, canvas: Image.Image, slot: OutfitSlot):
        """Add product image for a slot"""
        try:
            # Get product image
            product_image = self._get_product_image(slot.product)
            if not product_image:
                return
            
            # Calculate position and size
            slot_pos = self.slot_positions.get(slot.slot_number, (400, 500))
            
            # Apply slot transformations
            scale = slot.scale if slot.scale > 0 else 1.0
            rotation = slot.rotation
            
            # Resize image
            target_size = (
                int(self.default_slot_size[0] * scale),
                int(self.default_slot_size[1] * scale)
            )
            product_image = product_image.resize(target_size, Image.Resampling.LANCZOS)
            
            # Rotate image if needed
            if rotation != 0:
                product_image = product_image.rotate(rotation, expand=True)
            
            # Calculate final position
            final_x = slot_pos[0] + slot.position_x - product_image.width // 2
            final_y = slot_pos[1] + slot.position_y - product_image.height // 2
            
            # Paste image onto canvas
            if product_image.mode == 'RGBA':
                canvas.paste(product_image, (final_x, final_y), product_image)
            else:
                canvas.paste(product_image, (final_x, final_y))
                
        except Exception as e:
            print(f"Error adding slot image: {e}")
    
    def _get_product_image(self, product) -> Optional[Image.Image]:
        """Get product image from URL or file"""
        try:
            # Get first product image
            product_image = product.images.first()
            if not product_image or not product_image.image:
                return self._create_placeholder_image(product.name_vi)
            
            # Try to open image
            if hasattr(product_image.image, 'url'):
                # If it's a URL, download it
                if product_image.image.url.startswith('http'):
                    response = requests.get(product_image.image.url, timeout=10)
                    if response.status_code == 200:
                        return Image.open(BytesIO(response.content))
                else:
                    # Local file
                    image_path = product_image.image.path
                    if os.path.exists(image_path):
                        return Image.open(image_path)
            
            # Fallback to placeholder
            return self._create_placeholder_image(product.name_vi)
            
        except Exception as e:
            print(f"Error getting product image: {e}")
            return self._create_placeholder_image(getattr(product, 'name_vi', 'Product'))
    
    def _create_placeholder_image(self, product_name: str) -> Image.Image:
        """Create a placeholder image with product name"""
        img = Image.new('RGBA', self.default_slot_size, (240, 240, 240, 255))
        draw = ImageDraw.Draw(img)
        
        # Add product name
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
        except:
            font = ImageFont.load_default()
        
        # Wrap text if too long
        words = product_name.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= self.default_slot_size[0] - 20:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Draw text lines
        y_offset = (self.default_slot_size[1] - len(lines) * 20) // 2
        for i, line in enumerate(lines[:3]):  # Max 3 lines
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (self.default_slot_size[0] - text_width) // 2
            y = y_offset + i * 20
            draw.text((x, y), line, fill=(100, 100, 100), font=font)
        
        return img
    
    def _add_outfit_info(self, draw: ImageDraw.Draw, outfit: Outfit):
        """Add outfit information at the bottom"""
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Outfit details
        info_lines = []
        if outfit.occasion:
            info_lines.append(f"Occasion: {outfit.get_occasion_display()}")
        if outfit.season:
            info_lines.append(f"Season: {outfit.get_season_display()}")
        
        info_lines.append(f"Total Price: {outfit.total_price:,.0f}đ")
        
        # Draw info lines
        y_start = self.canvas_height - 100
        for i, line in enumerate(info_lines):
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            x = (self.canvas_width - text_width) // 2
            y = y_start + i * 25
            draw.text((x, y), line, fill=(100, 100, 100), font=font)
    
    def _save_image(self, canvas: Image.Image, outfit: Outfit) -> Optional[str]:
        """Save generated image to storage"""
        try:
            # Convert to RGB if needed
            if canvas.mode == 'RGBA':
                # Create white background
                rgb_canvas = Image.new('RGB', canvas.size, (255, 255, 255))
                rgb_canvas.paste(canvas, mask=canvas.split()[-1])  # Use alpha channel as mask
                canvas = rgb_canvas
            
            # Save to BytesIO
            buffer = BytesIO()
            canvas.save(buffer, format='JPEG', quality=85, optimize=True)
            buffer.seek(0)
            
            # Generate filename
            filename = f"outfit_images/{outfit.id}_{uuid.uuid4().hex[:8]}.jpg"
            
            # Save to storage
            file_content = ContentFile(buffer.getvalue())
            saved_path = default_storage.save(filename, file_content)
            
            # Return URL
            return default_storage.url(saved_path)
            
        except Exception as e:
            print(f"Error saving image: {e}")
            return None


# Service instance
outfit_image_generator = OutfitImageGenerator()
