# 🧠 AI Upscaler Class - SIMPLIFIED (Using RealESRGAN Package)
import numpy as np
from PIL import Image
import os
from pathlib import Path
import torch
from realesrgan import RealESRGANer
from basicsr.archs.rrdbnet_arch import RRDBNet

class SimpleRealESRGAN:
    """Simplified Real-ESRGAN wrapper using the realesrgan package"""
    
    def __init__(self, device='cuda', scale=4):
        self.device = device
        self.scale = scale
        self.upsampler = None
        
    def load_weights(self):
        """Load model weights"""
        print("🔧 Loading Real-ESRGAN model...")
        
        # Create model
        model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
        
        # Initialize upsampler with tile mode for large images
        self.upsampler = RealESRGANer(
            scale=4,
            model_path='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth',
            model=model,
            tile=512,  # Process in 512x512 tiles
            tile_pad=32,  # 32 pixel overlap
            pre_pad=0,
            half=False,  # Use FP32 for better quality
            device=self.device
        )
        
        print("✅ Model loaded with tile-based processing!")
        
    def predict(self, img):
        """Upscale an image"""
        img_np = np.array(img)
        
        # Get image dimensions
        h, w = img_np.shape[:2]
        print(f'   📐 Image size: {w}×{h}')
        
        # Upscale (automatically uses tiles for large images)
        output, _ = self.upsampler.enhance(img_np, outscale=4)
        
        return Image.fromarray(output)

print("✅ Upscaler class defined!")
