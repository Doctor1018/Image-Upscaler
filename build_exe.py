"""
Build script for creating standalone executable
Packages the AI Image Upscaler GUI into a single .exe file
"""

import PyInstaller.__main__
import os
import sys

def build_executable():
    """Build the standalone executable"""
    
    print("="*60)
    print("Building AI Image Upscaler Executable")
    print("="*60)
    
    # PyInstaller arguments
    args = [
        'upscaler_gui.py',              # Main script
        '--name=AI_Image_Upscaler',     # Executable name
        '--onefile',                     # Single file
        '--windowed',                    # No console window
        '--icon=NONE',                   # No icon (can add later)
        
        # Hidden imports (important for PyTorch)
        '--hidden-import=torch',
        '--hidden-import=torchvision',
        '--hidden-import=basicsr',
        '--hidden-import=PIL',
        '--hidden-import=numpy',
        '--hidden-import=cv2',
        
        # Collect data files
        '--collect-data=torch',
        '--collect-data=torchvision',
        '--collect-data=basicsr',
        
        # Optimization
        '--noupx',                       # Don't use UPX compression
        
        # Clean build
        '--clean',
    ]
    
    print("\n📦 Starting build process...")
    print("⚠️  This may take 10-15 minutes...")
    print("⚠️  Executable will be ~500MB-1GB due to PyTorch\n")
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)
    
    print("\n" + "="*60)
    print("✅ Build Complete!")
    print("="*60)
    print(f"\n📁 Executable location: dist/AI_Image_Upscaler.exe")
    print(f"📊 Check the 'dist' folder for your standalone application\n")


if __name__ == "__main__":
    build_executable()
