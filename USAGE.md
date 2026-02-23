# ⚡ Quick Usage Guide - AI Image Upscaler

## ✅ Setup Complete!

Your AI Image Upscaler is **fully functional and tested**!

---

## 🚀 Start Upscaling Now

### Basic Command
```bash
python upscaler_v2.py input.jpg
```

**Output**: `output_input_4k.png` (3840×2160, ~3.6 MB)

---

## 📝 Common Commands

### 1. Upscale to 4K (Default)
```bash
python upscaler_v2.py your_photo.jpg
```

### 2. Upscale to 8K
```bash
python upscaler_v2.py your_photo.jpg --target 8k
```

### 3. Custom Output Name
```bash
python upscaler_v2.py photo.jpg --output my_amazing_4k.png
```

### 4. Batch Process Folder
```bash
python upscaler_v2.py ./my_photos --batch
```
All upscaled images will be in `./my_photos/upscaled/`

---

## ⚠️ Important

- ✅ **Use `upscaler_v2.py`** (working version)
- ❌ **Don't use `upscaler.py`** (has dependency issues)

---

## 💡 Tips

1. **First run**: Model downloads automatically (~64 MB)
2. **Processing time**: ~5 minutes per image on CPU
3. **GPU**: 10-100x faster if you have NVIDIA GPU
4. **Best results**: Digital art, anime, screenshots

---

## 📚 More Info

- Full docs: `README.md`
- Quick start: `QUICKSTART.md`
- Examples: `python examples.py`

---

**Ready to create stunning 4K/8K images!** 🎨
