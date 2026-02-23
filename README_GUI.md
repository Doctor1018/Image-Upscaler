# 🎨 AI Image Upscaler - GUI Edition

## ✨ Features

- 🖼️ **Modern GUI Interface** - Easy-to-use graphical application
- 📁 **File Manager Integration** - Browse and select images with native file picker
- 🎯 **4K & 8K Support** - Choose your target resolution (8K default)
- 📊 **Real-time Progress** - Live progress bar and status updates
- 🚀 **GPU Acceleration** - Automatic CUDA detection for fast processing
- 📦 **Batch Processing** - Upscale entire folders at once
- 💻 **Standalone Executable** - No Python installation required (coming soon)

---

## 🚀 Quick Start

### Option 1: Run with Python

```bash
python upscaler_gui.py
```

### Option 2: Standalone Executable (After Building)

```bash
dist/AI_Image_Upscaler.exe
```

---

## 📖 How to Use

### Single Image Upscaling

1. **Launch the GUI**
   ```bash
   python upscaler_gui.py
   ```

2. **Select Input Image**
   - Click "Browse..." next to "Input Image"
   - Choose your image file

3. **Choose Resolution**
   - Select 4K (3840×2160) or 8K (7680×4320)
   - Default: 8K (recommended)

4. **Start Upscaling**
   - Click "🚀 Start Upscaling"
   - Watch the progress bar
   - Output saves automatically

### Batch Processing

1. **Click "📁 Batch Mode"**
2. **Select folder** containing images
3. **Confirm settings**
4. **Wait for completion**
5. **Find results** in `folder/upscaled/`

---

## 🖥️ System Requirements

### Minimum
- **OS**: Windows 10/11
- **RAM**: 8GB
- **Storage**: 2GB free space
- **Python**: 3.8+ (if running from source)

### Recommended
- **RAM**: 16GB+
- **GPU**: NVIDIA with CUDA support
- **Storage**: 5GB free space

---

## 🔧 Building Standalone Executable

### 1. Install Build Dependencies

```bash
pip install -r requirements_build.txt
```

### 2. Run Build Script

```bash
python build_exe.py
```

### 3. Find Your Executable

```
dist/AI_Image_Upscaler.exe
```

**Note**: Build process takes 10-15 minutes. Final .exe will be ~500MB-1GB.

---

## 📊 Performance

### Processing Times (Approximate)

| Resolution | GPU (NVIDIA) | CPU |
|-----------|--------------|-----|
| 4K | 5-15 seconds | 2-5 minutes |
| 8K | 10-30 seconds | 5-10 minutes |

### File Sizes

| Input | 4K Output | 8K Output |
|-------|-----------|-----------|
| 800×600 (30KB) | ~3-5 MB | ~12-20 MB |
| 1920×1080 (200KB) | ~5-10 MB | ~20-40 MB |

---

## 🎯 Best Results

### Excellent Quality
- ⭐⭐⭐⭐⭐ Anime & Digital Art
- ⭐⭐⭐⭐⭐ Screenshots & Graphics
- ⭐⭐⭐⭐⭐ Game Assets

### Great Quality
- ⭐⭐⭐⭐ Photos & Portraits
- ⭐⭐⭐⭐ Landscapes
- ⭐⭐⭐⭐ Product Images

---

## 💡 Tips & Tricks

1. **First Run**: Model downloads automatically (~64MB)
2. **GPU Detection**: Check status in GUI (green = GPU, orange = CPU)
3. **8K Processing**: Requires 8GB+ RAM
4. **Batch Mode**: Process overnight for large collections
5. **Output Format**: Always saves as PNG for best quality

---

## 🐛 Troubleshooting

### GUI Won't Launch
```bash
# Check dependencies
pip install -r requirements.txt
```

### Slow Processing
- Install GPU-enabled PyTorch
- Close other applications
- Use 4K instead of 8K

### Out of Memory
- Reduce resolution to 4K
- Close other applications
- Process images one at a time

---

## 📁 Project Files

```
Image Upscaler AI/
├── upscaler_gui.py          # GUI application (main)
├── upscaler_v2.py           # CLI version
├── build_exe.py             # Executable builder
├── requirements.txt         # Python dependencies
├── requirements_build.txt   # Build dependencies
├── config.py                # Configuration
├── demo.py                  # Demo image generator
└── README_GUI.md           # This file
```

---

## 🎨 GUI Features

### Main Window
- **Title Bar**: Application branding
- **Input Section**: File picker for source image
- **Output Section**: Optional custom save location
- **Resolution Selector**: 4K/8K radio buttons
- **Device Indicator**: Shows GPU/CPU status
- **Progress Bar**: Real-time processing feedback
- **Action Buttons**: Start upscaling & batch mode

### Batch Mode
- Folder selection dialog
- Automatic output folder creation
- Progress tracking for multiple files
- Error handling for individual files

---

## 🚀 Command Line Alternative

If you prefer command line:

```bash
# Single image (8K default)
python upscaler_v2.py image.jpg

# Specify resolution
python upscaler_v2.py image.jpg --target 4k

# Batch processing
python upscaler_v2.py ./folder --batch --target 8k
```

---

## 📝 License

This project uses Real-ESRGAN (BSD 3-Clause License).

---

## 🙏 Credits

- **Real-ESRGAN**: [xinntao/Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN)
- **PyTorch**: Deep learning framework
- **BasicSR**: Super-resolution toolkit

---

**Made with ❤️ for creating stunning high-resolution images!**
