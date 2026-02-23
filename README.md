# 🎨 AI Image Upscaler - Real-ESRGAN

Transform your images to stunning 4K or 8K resolution using AI-powered super-resolution!

## ✨ Features

- 🚀 **AI Super-Resolution** - Uses Real-ESRGAN for intelligent upscaling
- 🎯 **4K & 8K Support** - Choose your target resolution
- 📦 **Batch Processing** - Upscale entire folders at once
- 💻 **CPU & GPU Support** - Works on both (GPU recommended for speed)
- 🎨 **Multiple Formats** - Supports JPG, PNG, BMP, WebP
- ⚡ **Auto-Download Models** - Automatically downloads required weights

## ☁️ Cloud Platforms (FREE GPU!)

**No GPU? No problem!** Use our cloud notebooks with FREE GPU acceleration:

### 🔵 Google Colab (Quick & Easy)
- ✅ **15GB RAM** - Perfect for 4K upscaling
- ✅ **Free Tesla T4 GPU** - 10-50x faster than CPU
- ✅ **Best for**: Quick tests, 1-10 images
- 📓 **Notebook**: `AI_Image_Upscaler_Colab.ipynb`
- 📖 **Guide**: See `COLAB_GUIDE.md`

### 🟢 Kaggle (Large Batches)
- ✅ **30GB RAM** - 2x more than Colab!
- ✅ **Free P100 GPU** - Better for 8K upscaling
- ✅ **Best for**: Large batches, 20+ images
- 📓 **Notebook**: `AI_Image_Upscaler_Kaggle.ipynb`
- 📖 **Guide**: See `KAGGLE_GUIDE.md`

**📊 Not sure which to use?** Check `PLATFORM_COMPARISON.md`

## 🧰 Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install realesrgan torch torchvision opencv-python pillow numpy
```

### 2. GPU Support (Optional but Recommended)

For NVIDIA GPU acceleration, install PyTorch with CUDA:

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 🚀 Usage

### Basic Usage (Single Image)

```bash
python upscaler.py input.jpg
```

This will upscale `input.jpg` to 4K by default.

### Choose Resolution

```bash
# Upscale to 4K
python upscaler.py input.jpg --target 4k

# Upscale to 8K
python upscaler.py input.jpg --target 8k
```

### Custom Output Path

```bash
python upscaler.py input.jpg --output my_upscaled_image.png
```

### Batch Processing (Entire Folder)

```bash
python upscaler.py ./my_photos --batch --target 4k
```

This will:
- Process all images in `./my_photos`
- Save upscaled versions to `./my_photos/upscaled/`
- Use 4K resolution

### Advanced Batch Processing

```bash
python upscaler.py ./input_folder --batch --target 8k --output ./output_folder
```

## 📂 Project Structure

```
Image Upscaler AI/
│
├── upscaler.py          # Main upscaler script
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── input.jpg           # Your input image (example)
└── RealESRGAN_x4.pth   # Model weights (auto-downloaded)
```

## 🎯 Examples

### Example 1: Quick 4K Upscale
```bash
python upscaler.py photo.jpg
```

Output: `output_photo_4k.png`

### Example 2: 8K Upscale with Custom Name
```bash
python upscaler.py portrait.jpg --target 8k --output my_8k_portrait.png
```

### Example 3: Batch Process Vacation Photos
```bash
python upscaler.py ./vacation_photos --batch --target 4k
```

All upscaled images will be in `./vacation_photos/upscaled/`

## ⚙️ Command-Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `input` | - | Input image or folder path | `input.jpg` |
| `--target` | `-t` | Target resolution (4k or 8k) | `4k` |
| `--output` | `-o` | Custom output path | Auto-generated |
| `--batch` | `-b` | Batch process folder | False |

## 📊 Resolution Details

| Target | Resolution | Aspect Ratio |
|--------|-----------|--------------|
| 4K | 3840 × 2160 | 16:9 |
| 8K | 7680 × 4320 | 16:9 |

## ⚠️ Important Notes

### Performance
- **8K images are HUGE** - Requires 8GB+ RAM
- **GPU recommended** - 10-100x faster than CPU
- **Processing time** - Depends on input size and hardware

### Quality Expectations
- ✅ **Excellent for**: Digital art, anime, screenshots, graphics
- ✅ **Great for**: Photos, portraits, landscapes
- ⚠️ **Limited for**: Extremely blurry/low-quality sources
- ℹ️ AI enhances details but can't create information that doesn't exist

### File Sizes
- 4K images: ~5-15 MB (PNG)
- 8K images: ~20-60 MB (PNG)

## 🔧 Troubleshooting

### "CUDA out of memory" Error
- Switch to CPU mode (automatic fallback)
- Use 4K instead of 8K
- Process smaller batches

### "Model weights not found"
- The script auto-downloads on first run
- Ensure internet connection
- Manual download: [RealESRGAN_x4.pth](https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth)

### Slow Processing
- Install GPU-enabled PyTorch
- Reduce target resolution
- Close other applications

## 🎨 Best Use Cases

1. **Anime/Digital Art** - Incredible results with sharp lines
2. **Game Screenshots** - Enhance to 4K/8K for wallpapers
3. **Product Photos** - Professional quality upscaling
4. **Old Photos** - Restore and enhance vintage images
5. **Social Media** - Create high-res versions for printing

## 🧪 Advanced Features (Coming Soon)

- 🔄 Noise removal
- 🎚️ Anime vs Photo model switch
- 🖼️ Face enhancement mode
- 📊 Progress bars for batch processing
- 🎨 Custom scale factors

## 📝 License

This project uses Real-ESRGAN, which is licensed under BSD 3-Clause License.

## 🙏 Credits

- **Real-ESRGAN**: [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)
- **PyTorch**: Deep learning framework

## 💡 Tips

1. **Start with 4K** - Test quality before jumping to 8K
2. **Use PNG output** - Better quality than JPG for upscaled images
3. **Batch process overnight** - Large folders take time
4. **Keep originals** - Always backup source images

---

**Made with ❤️ using Real-ESRGAN**

For issues or questions, check the [Real-ESRGAN documentation](https://github.com/xinntao/Real-ESRGAN).
