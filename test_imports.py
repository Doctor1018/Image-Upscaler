"""
Test script to check Real-ESRGAN installation
"""

print("Testing imports...")

try:
    import torch
    print(f"✅ torch {torch.__version__}")
except Exception as e:
    print(f"❌ torch: {e}")

try:
    import torchvision
    print(f"✅ torchvision {torchvision.__version__}")
except Exception as e:
    print(f"❌ torchvision: {e}")

try:
    import numpy as np
    print(f"✅ numpy {np.__version__}")
except Exception as e:
    print(f"❌ numpy: {e}")

try:
    from realesrgan import RealESRGAN
    print(f"✅ realesrgan imported successfully")
except Exception as e:
    print(f"❌ realesrgan: {e}")

print("\nAll imports successful!" if all else "Some imports failed")
