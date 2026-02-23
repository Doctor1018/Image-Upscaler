# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 2️⃣ Create a Demo Image (Optional)
```bash
python demo.py
```

This creates `input.jpg` for testing.

### 3️⃣ Upscale Your First Image
```bash
# Upscale to 4K
python upscaler.py input.jpg

# Or upscale to 8K
python upscaler.py input.jpg --target 8k
```

## 📖 Common Commands

```bash
# Use your own image
python upscaler.py my_photo.jpg

# Batch process a folder
python upscaler.py ./my_photos --batch

# 8K with custom output name
python upscaler.py photo.jpg --target 8k --output amazing_8k.png
```

## ⚡ What Happens?

1. **Model loads** - Downloads Real-ESRGAN weights (first time only)
2. **AI processes** - Enhances your image with super-resolution
3. **Saves output** - Creates high-quality 4K/8K PNG

## 💻 System Requirements

- **Python**: 3.7+
- **RAM**: 4GB minimum (8GB+ for 8K)
- **GPU**: Optional (NVIDIA recommended for speed)
- **Storage**: ~500MB for models

## 🎯 Tips

- Start with **4K** to test quality
- Use **PNG** for best quality
- **GPU** is 10-100x faster than CPU
- Works great on **anime, digital art, screenshots**

---

For full documentation, see [README.md](README.md)
