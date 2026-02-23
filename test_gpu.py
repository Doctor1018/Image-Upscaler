import torch

print("="*60)
print("GPU Test Results")
print("="*60)
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU device: {torch.cuda.get_device_name(0)}")
    print(f"GPU count: {torch.cuda.device_count()}")
    print("\n✅ GPU acceleration is ENABLED!")
else:
    print("\n⚠️ GPU not detected - will use CPU")

print("="*60)
