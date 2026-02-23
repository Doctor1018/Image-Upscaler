import cv2
import torch
import numpy as np
from PIL import Image
import argparse
import os
from pathlib import Path

try:
    from realesrgan import RealESRGAN
except ImportError:
    print("⚠️ realesrgan not found. Installing...")
    os.system("pip install realesrgan")
    from realesrgan import RealESRGAN

# -------- SETTINGS --------
INPUT_IMAGE = "input.jpg"
TARGET = "4k"   # change to "8k" or "16k" if you want
# --------------------------

def upscale_image(input_path, target_resolution="4k", output_path=None):
    """
    Upscale an image to 4K, 8K, or 16K using Real-ESRGAN
    
    Args:
        input_path: Path to input image
        target_resolution: "4k", "8k", or "16k"
        output_path: Optional custom output path
    """
    
    # Check if input exists
    if not os.path.exists(input_path):
        print(f"❌ Error: Input file '{input_path}' not found!")
        return
    
    print(f"🚀 Starting AI upscaling to {target_resolution.upper()}...")
    print(f"📂 Input: {input_path}")
    
    # Setup device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"🖥️  Using: {device.type.upper()}")
    
    # Load model
    print("🧠 Loading Real-ESRGAN model...")
    model = RealESRGAN(device, scale=4)
    model.load_weights("RealESRGAN_x4.pth", download=True)
    
    # Load image
    print("📸 Loading input image...")
    img = Image.open(input_path).convert("RGB")
    original_size = img.size
    print(f"   Original size: {original_size[0]}x{original_size[1]}")
    
    # Upscale with AI
    print("✨ Applying AI super-resolution...")
    sr_image = model.predict(img)
    
    # Resize to target resolution while preserving aspect ratio
    long_edges = {"4k": 3840, "8k": 7680, "16k": 15360}
    target_key = target_resolution.lower()
    if target_key in long_edges:
        target_long = long_edges[target_key]
        w, h = sr_image.size
        if w >= h:  # Landscape or square
            new_w = target_long
            new_h = int(h * target_long / w)
        else:  # Portrait
            new_h = target_long
            new_w = int(w * target_long / h)
        # Ensure even dimensions
        new_w = new_w - (new_w % 2)
        new_h = new_h - (new_h % 2)
        target_size = (new_w, new_h)
        sr_image = sr_image.resize(target_size, Image.LANCZOS)
    else:
        print(f"⚠️  Unknown target '{target_resolution}', keeping AI upscaled size")
        target_size = sr_image.size
    
    print(f"   Final size: {target_size[0]}x{target_size[1]}")
    
    # Save output
    if output_path is None:
        input_name = Path(input_path).stem
        output_path = f"output_{input_name}_{target_resolution.lower()}.png"
    
    print(f"💾 Saving to: {output_path}")
    sr_image.save(output_path, quality=95)
    
    # Calculate file sizes
    input_size = os.path.getsize(input_path) / (1024 * 1024)
    output_size = os.path.getsize(output_path) / (1024 * 1024)
    
    print(f"\n✅ Success!")
    print(f"   Input:  {input_size:.2f} MB")
    print(f"   Output: {output_size:.2f} MB")
    print(f"   Saved as: {output_path}")


def batch_upscale(input_folder, target_resolution="4k", output_folder=None):
    """
    Batch upscale all images in a folder
    
    Args:
        input_folder: Folder containing images
        target_resolution: "4k" or "8k"
        output_folder: Optional output folder (default: input_folder/upscaled)
    """
    
    if output_folder is None:
        output_folder = os.path.join(input_folder, "upscaled")
    
    os.makedirs(output_folder, exist_ok=True)
    
    # Supported image formats
    extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    
    # Find all images
    image_files = []
    for ext in extensions:
        image_files.extend(Path(input_folder).glob(f"*{ext}"))
        image_files.extend(Path(input_folder).glob(f"*{ext.upper()}"))
    
    if not image_files:
        print(f"❌ No images found in {input_folder}")
        return
    
    print(f"🔄 Found {len(image_files)} images to upscale")
    print(f"📁 Output folder: {output_folder}\n")
    
    for i, img_path in enumerate(image_files, 1):
        print(f"\n{'='*60}")
        print(f"Processing {i}/{len(image_files)}: {img_path.name}")
        print(f"{'='*60}")
        
        output_path = os.path.join(output_folder, f"{img_path.stem}_{target_resolution}.png")
        
        try:
            upscale_image(str(img_path), target_resolution, output_path)
        except Exception as e:
            print(f"❌ Error processing {img_path.name}: {e}")
            continue
    
    print(f"\n🎉 Batch processing complete! {len(image_files)} images processed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Image Upscaler using Real-ESRGAN")
    parser.add_argument("input", nargs="?", default=INPUT_IMAGE, help="Input image or folder path")
    parser.add_argument("--target", "-t", choices=["4k", "8k", "16k"], default=TARGET, help="Target resolution (4k, 8k, or 16k)")
    parser.add_argument("--output", "-o", help="Output path (optional)")
    parser.add_argument("--batch", "-b", action="store_true", help="Batch process folder")
    
    args = parser.parse_args()
    
    print("="*60)
    print("🎨 AI IMAGE UPSCALER - Real-ESRGAN")
    print("="*60)
    
    if args.batch:
        batch_upscale(args.input, args.target, args.output)
    else:
        upscale_image(args.input, args.target, args.output)
