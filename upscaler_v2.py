"""
AI Image Upscaler using Real-ESRGAN with Quality Enhancement Pipeline
Features: Color preservation, adaptive sharpening, contrast enhancement, saturation boost
"""

import cv2
import torch
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
import argparse
import os
from pathlib import Path
import urllib.request

# Import from basicsr
from basicsr.archs.rrdbnet_arch import RRDBNet
from basicsr.utils.download_util import load_file_from_url


# ============================================================
#  POST-PROCESSING QUALITY ENHANCEMENT PIPELINE
# ============================================================

class PostProcessor:
    """
    Multi-stage image quality enhancement applied after AI upscaling.
    This is what separates professional-quality output from raw model inference.
    
    Pipeline stages:
      1. Color Preservation  - Match LAB A/B channels to original → prevents color drift
      2. Saturation Boost    - HSV S-channel multiply → restores vibrancy
      3. Adaptive Sharpening - Unsharp mask → crisp details without noise amplification
      4. Contrast (CLAHE)    - Localized histogram equalization → richer tonal range
    """
    
    # Enhancement presets
    PRESETS = {
        'light':    {'saturation': 1.08, 'sharpen_amount': 0.3, 'sharpen_radius': 0.8, 'clahe_clip': 1.0, 'color_preserve': 0.3},
        'standard': {'saturation': 1.15, 'sharpen_amount': 0.5, 'sharpen_radius': 1.0, 'clahe_clip': 1.5, 'color_preserve': 0.5},
        'maximum':  {'saturation': 1.25, 'sharpen_amount': 0.7, 'sharpen_radius': 1.2, 'clahe_clip': 2.0, 'color_preserve': 0.7},
    }
    
    def __init__(self, preset='standard'):
        self.params = self.PRESETS.get(preset, self.PRESETS['standard']).copy()
    
    def preserve_colors(self, original_img, upscaled_img):
        """
        Match color profile of upscaled image to the original using LAB color space.
        This corrects the subtle color shift that Real-ESRGAN introduces.
        """
        strength = self.params['color_preserve']
        if strength <= 0:
            return upscaled_img
        
        # Resize original to match upscaled dimensions for comparison
        original_resized = cv2.resize(
            np.array(original_img), 
            (upscaled_img.shape[1], upscaled_img.shape[0]),
            interpolation=cv2.INTER_LANCZOS4
        )
        
        # Convert both to LAB
        orig_lab = cv2.cvtColor(original_resized, cv2.COLOR_RGB2LAB).astype(np.float32)
        upsc_lab = cv2.cvtColor(upscaled_img, cv2.COLOR_RGB2LAB).astype(np.float32)
        
        # Match mean/std of A and B channels (color channels) to original
        for ch in [1, 2]:  # A and B channels only, keep L (luminance) from upscaled
            orig_mean, orig_std = orig_lab[:, :, ch].mean(), orig_lab[:, :, ch].std()
            upsc_mean, upsc_std = upsc_lab[:, :, ch].mean(), upsc_lab[:, :, ch].std()
            
            if upsc_std > 0:
                # Normalize then re-apply original statistics
                corrected = (upsc_lab[:, :, ch] - upsc_mean) * (orig_std / upsc_std) + orig_mean
                # Blend: strength controls how much we correct
                upsc_lab[:, :, ch] = upsc_lab[:, :, ch] * (1 - strength) + corrected * strength
        
        # Clip and convert back
        upsc_lab = np.clip(upsc_lab, 0, 255).astype(np.uint8)
        result = cv2.cvtColor(upsc_lab, cv2.COLOR_LAB2RGB)
        return result
    
    def boost_saturation(self, img_np):
        """
        Boost saturation via HSV S-channel to restore vibrancy lost during inference.
        """
        factor = self.params['saturation']
        if factor <= 1.0:
            return img_np
        
        hsv = cv2.cvtColor(img_np, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * factor, 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    
    def adaptive_sharpen(self, img_np):
        """
        Apply unsharp mask for crisp detail enhancement without amplifying noise.
        Uses Gaussian blur difference method for controlled sharpening.
        """
        amount = self.params['sharpen_amount']
        radius = self.params['sharpen_radius']
        if amount <= 0:
            return img_np
        
        # Gaussian blur radius (kernel size must be odd)
        ksize = int(radius * 6) | 1  # Ensure odd
        blurred = cv2.GaussianBlur(img_np, (ksize, ksize), radius)
        
        # Unsharp mask: original + amount * (original - blurred)
        img_float = img_np.astype(np.float32)
        blurred_float = blurred.astype(np.float32)
        sharpened = img_float + amount * (img_float - blurred_float)
        
        return np.clip(sharpened, 0, 255).astype(np.uint8)
    
    def enhance_contrast(self, img_np):
        """
        Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) on L channel.
        This gives richer local contrast without blowing out highlights/shadows.
        """
        clip_limit = self.params['clahe_clip']
        if clip_limit <= 0:
            return img_np
        
        # Convert to LAB, apply CLAHE only on L channel
        lab = cv2.cvtColor(img_np, cv2.COLOR_RGB2LAB)
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    
    def enhance(self, original_pil, upscaled_pil):
        """
        Run the full enhancement pipeline on a model-upscaled image.
        
        Args:
            original_pil: Original input PIL image (for color reference)
            upscaled_pil: Raw model output PIL image
        
        Returns:
            Enhanced PIL image with corrected colors, sharpened details, and richer contrast
        """
        img_np = np.array(upscaled_pil)
        original_np = np.array(original_pil)
        
        # Stage 1: Color preservation (match to original)
        img_np = self.preserve_colors(original_np, img_np)
        
        # Stage 2: Saturation boost
        img_np = self.boost_saturation(img_np)
        
        # Stage 3: Adaptive sharpening
        img_np = self.adaptive_sharpen(img_np)
        
        # Stage 4: Contrast enhancement
        img_np = self.enhance_contrast(img_np)
        
        return Image.fromarray(img_np)

class SimpleRealESRGAN:
    """Simplified Real-ESRGAN wrapper"""
    
    def __init__(self, device, scale=4):
        self.device = device
        self.scale = scale
        self.model = None
        
    def load_weights(self, model_path=None):
        """Load model weights"""
        if model_path is None or not os.path.exists(model_path):
            print("📥 Downloading Real-ESRGAN model weights...")
            model_url = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'
            model_path = 'RealESRGAN_x4plus.pth'
            
            if not os.path.exists(model_path):
                model_path = load_file_from_url(url=model_url, file_name='RealESRGAN_x4plus.pth')

        
        # Create model
        self.model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
        
        # Load weights
        loadnet = torch.load(model_path, map_location=self.device)
        if 'params_ema' in loadnet:
            keyname = 'params_ema'
        else:
            keyname = 'params'
        self.model.load_state_dict(loadnet[keyname], strict=True)
        
        self.model.eval()
        self.model = self.model.to(self.device)
        
    def predict(self, img):
        """Upscale an image"""
        # Convert PIL to numpy
        img_np = np.array(img)
        
        # Convert to tensor
        img_tensor = torch.from_numpy(img_np).float().permute(2, 0, 1).unsqueeze(0) / 255.0
        img_tensor = img_tensor.to(self.device)
        
        # Inference
        with torch.no_grad():
            output = self.model(img_tensor)
        
        # Convert back to PIL
        output = output.squeeze(0).permute(1, 2, 0).cpu().numpy()
        output = np.clip(output * 255.0, 0, 255).astype(np.uint8)
        
        return Image.fromarray(output)


# -------- SETTINGS --------
INPUT_IMAGE = "input.jpg"
TARGET = "4k"   # Default: 4K (optimal for 4GB GPUs)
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
    model = SimpleRealESRGAN(device, scale=4)
    model.load_weights()
    
    # Load image
    print("📸 Loading input image...")
    img = Image.open(input_path).convert("RGB")
    original_size = img.size
    print(f"   Original size: {original_size[0]}x{original_size[1]}")
    
    # Upscale with AI
    print("✨ Applying AI super-resolution...")
    sr_image = model.predict(img)
    
    # Quality enhancement pipeline
    print("🔧 Applying quality enhancement pipeline...")
    post = PostProcessor(preset='standard')
    sr_image = post.enhance(img, sr_image)
    print("   ✓ Color preservation applied")
    print("   ✓ Saturation boost applied")
    print("   ✓ Adaptive sharpening applied")
    print("   ✓ CLAHE contrast enhancement applied")
    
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
    # PNG: use compress_level=1 (fast, lossless, full quality preserved)
    # JPEG: use quality=98 + subsampling=0 for best quality
    ext = Path(output_path).suffix.lower()
    if ext in ('.jpg', '.jpeg'):
        sr_image.save(output_path, quality=98, subsampling=0)
    else:
        sr_image.save(output_path, compress_level=1)
    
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
