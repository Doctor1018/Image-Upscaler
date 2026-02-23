# 🧠 AI Upscaler Class with Tile-Based Processing
import cv2
import numpy as np
from PIL import Image
import os
from pathlib import Path
from basicsr.archs.rrdbnet_arch import RRDBNet
from basicsr.utils.download_util import load_file_from_url
import torch

class SimpleRealESRGAN:
    """Real-ESRGAN wrapper for Colab with tile-based processing"""
    
    def __init__(self, device='cuda', scale=4):
        self.device = torch.device(device if torch.cuda.is_available() else 'cpu')
        self.scale = scale
        self.model = None
        
    def load_weights(self, model_path=None):
        """Load model weights"""
        if model_path is None or not os.path.exists(model_path):
            print("📥 Downloading Real-ESRGAN model weights...")
            model_url = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'
            model_path = load_file_from_url(url=model_url, file_name='RealESRGAN_x4plus.pth')
        
        print("🔧 Loading model...")
        self.model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
        
        loadnet = torch.load(model_path, map_location=self.device)
        keyname = 'params_ema' if 'params_ema' in loadnet else 'params'
        self.model.load_state_dict(loadnet[keyname], strict=True)
        
        self.model.eval()
        self.model = self.model.to(self.device)
        print("✅ Model loaded!")
        
    def predict(self, img, tile_size=512):
        """Upscale an image with tile-based processing for large images"""
        img_np = np.array(img)
        h, w, c = img_np.shape
        
        # For small images, process directly
        if h <= tile_size and w <= tile_size:
            img_tensor = torch.from_numpy(img_np).float().permute(2, 0, 1).unsqueeze(0) / 255.0
            img_tensor = img_tensor.to(self.device)
            with torch.no_grad():
                output = self.model(img_tensor)
            output = output.squeeze(0).permute(1, 2, 0).cpu().numpy()
            output = np.clip(output * 255.0, 0, 255).astype(np.uint8)
            return Image.fromarray(output)
        
        # For large images, use tile-based processing
        print(f'   📐 Large image detected ({w}×{h}), using tile-based processing...')
        output_h = h * self.scale
        output_w = w * self.scale
        output_np = np.zeros((output_h, output_w, c), dtype=np.uint8)
        
        tile_overlap = 32
        tiles_x = (w + tile_size - 1) // tile_size
        tiles_y = (h + tile_size - 1) // tile_size
        total_tiles = tiles_x * tiles_y
        print(f'   🔢 Processing {total_tiles} tiles...')
        
        tile_count = 0
        for y in range(0, h, tile_size - tile_overlap):
            for x in range(0, w, tile_size - tile_overlap):
                tile_h = min(tile_size, h - y)
                tile_w = min(tile_size, w - x)
                tile = img_np[y:y+tile_h, x:x+tile_w, :]
                
                tile_tensor = torch.from_numpy(tile).float().permute(2, 0, 1).unsqueeze(0) / 255.0
                tile_tensor = tile_tensor.to(self.device)
                
                with torch.no_grad():
                    torch.cuda.empty_cache()  # Clear GPU cache between tiles
                    output_tile = self.model(tile_tensor)
                
                output_tile = output_tile.squeeze(0).permute(1, 2, 0).cpu().numpy()
                output_tile = np.clip(output_tile * 255.0, 0, 255).astype(np.uint8)
                
                out_y = y * self.scale
                out_x = x * self.scale
                out_h = output_tile.shape[0]
                out_w = output_tile.shape[1]
                output_np[out_y:out_y+out_h, out_x:out_x+out_w, :] = output_tile
                
                tile_count += 1
                if tile_count % 5 == 0:
                    print(f'   ⏳ Progress: {tile_count}/{total_tiles} tiles')
        
        print(f'   ✅ All {total_tiles} tiles processed!')
        return Image.fromarray(output_np)

print("✅ Upscaler class defined with tile-based processing!")
