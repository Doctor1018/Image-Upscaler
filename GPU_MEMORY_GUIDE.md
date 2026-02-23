# GPU Memory Optimization Guide

## The Problem

Your NVIDIA RTX 3050 has **4GB VRAM**, which is not enough for 8K upscaling.

**Memory Requirements:**
- 4K upscaling: ~2-3 GB VRAM ✅ Works on RTX 3050
- 8K upscaling: ~6-8 GB VRAM ❌ Too much for RTX 3050

## Solutions

### Option 1: Use 4K Instead (Recommended)

**For your GPU, 4K is the sweet spot!**

1. In the GUI, select **4K** instead of 8K
2. Still gives excellent quality (3840×2160)
3. Works perfectly with your 4GB GPU
4. Fast processing (~10-15 seconds)

### Option 2: Automatic CPU Fallback (Updated)

The GUI now automatically falls back to CPU when GPU runs out of memory:

- Tries GPU first
- If out of memory → switches to CPU
- Slower but works for 8K
- You'll see: "GPU out of memory, switching to CPU..."

### Option 3: Process Smaller Images

If you need 8K:
1. Start with smaller input images (under 1920×1080)
2. GPU can handle smaller → 8K upscaling
3. Larger inputs → use 4K target

## Recommended Settings for RTX 3050

| Input Size | Best Target | GPU Memory | Speed |
|-----------|-------------|------------|-------|
| Up to 1920×1080 | 4K | ✅ 2-3 GB | ~10s |
| Up to 1920×1080 | 8K | ⚠️ 4-5 GB | May fail |
| Any size | 4K | ✅ 2-3 GB | ~10-15s |
| Any size | 8K | ❌ 6-8 GB | Use CPU fallback |

## What to Do Now

1. **Close the current GUI** (if it's frozen)
2. **Restart the GUI**: `python upscaler_gui.py`
3. **Select 4K** instead of 8K
4. **Try again** - it will work perfectly!

## For 8K Output

If you really need 8K:
- Let it use CPU fallback (slower but works)
- Or use the command line with smaller images:
  ```bash
  python upscaler_v2.py small_image.jpg --target 8k
  ```

---

**Bottom Line**: Your RTX 3050 is perfect for 4K upscaling! 🚀
