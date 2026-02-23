"""
Quick Start Demo for AI Image Upscaler
This script demonstrates basic usage of the upscaler
"""

import os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

def create_demo_image():
    """Create a simple demo image for testing"""
    
    # Create a colorful gradient image
    width, height = 800, 600
    image = Image.new('RGB', (width, height))
    draw = ImageDraw.Draw(image)
    
    # Create gradient background
    for y in range(height):
        r = int(255 * (y / height))
        g = int(128 + 127 * np.sin(y / 100))
        b = int(255 * (1 - y / height))
        draw.rectangle([(0, y), (width, y+1)], fill=(r, g, b))
    
    # Add some shapes
    draw.ellipse([100, 100, 300, 300], fill=(255, 200, 0), outline=(255, 255, 255), width=3)
    draw.rectangle([400, 200, 600, 400], fill=(0, 200, 255), outline=(255, 255, 255), width=3)
    
    # Add text
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    
    draw.text((width//2 - 150, height//2), "AI Upscaler Test", fill=(255, 255, 255), font=font)
    
    # Save
    image.save("input.jpg", quality=85)
    print("✅ Created demo image: input.jpg")
    print(f"   Size: {width}x{height}")
    
    return "input.jpg"


def run_demo():
    """Run a complete demo of the upscaler"""
    
    print("="*60)
    print("🎨 AI IMAGE UPSCALER - QUICK START DEMO")
    print("="*60)
    
    # Step 1: Create demo image
    print("\n📸 Step 1: Creating demo image...")
    demo_file = create_demo_image()
    
    # Step 2: Show usage examples
    print("\n📚 Step 2: Usage Examples")
    print("-" * 60)
    
    print("\n🔹 Basic 4K upscale:")
    print("   python upscaler.py input.jpg")
    
    print("\n🔹 8K upscale:")
    print("   python upscaler.py input.jpg --target 8k")
    
    print("\n🔹 16K upscale:")
    print("   python upscaler.py input.jpg --target 16k")
    
    print("\n🔹 Custom output:")
    print("   python upscaler.py input.jpg --output my_image_4k.png")
    
    print("\n🔹 Batch process folder:")
    print("   python upscaler.py ./photos --batch --target 4k")
    
    print("\n" + "="*60)
    print("🚀 Ready to upscale!")
    print("="*60)
    
    print("\n💡 Next steps:")
    print("   1. Run: python upscaler.py input.jpg")
    print("   2. Wait for AI processing")
    print("   3. Check output_input_4k.png")
    print("\n   Or use your own image instead of input.jpg!")


if __name__ == "__main__":
    run_demo()
