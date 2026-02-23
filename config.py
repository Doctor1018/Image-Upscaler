# Example configuration file for the AI Image Upscaler
# You can modify these settings and import them in your scripts

# Default settings
DEFAULT_INPUT = "input.jpg"
DEFAULT_TARGET = "4k"  # Options: "4k", "8k", "16k" (4K recommended for 4GB GPUs)
DEFAULT_MODEL = "RealESRGAN_x4.pth"

# Device settings
USE_GPU = True  # GPU enabled by default (requires sufficient VRAM)

# Resolution presets
RESOLUTIONS = {
    "4k": (3840, 2160),
    "8k": (7680, 4320),
    "16k": (15360, 8640),
    "2k": (2560, 1440),
    "1080p": (1920, 1080)
}

# Supported image formats
SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.bmp', '.webp', '.tiff']

# Model settings
MODEL_SCALE = 4  # Real-ESRGAN scale factor

# Output settings
OUTPUT_FORMAT = "png"  # Options: "png", "jpg"
OUTPUT_QUALITY = 95  # For JPG output (1-100)

# Batch processing
BATCH_OUTPUT_FOLDER = "upscaled"
