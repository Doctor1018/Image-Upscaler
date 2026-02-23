"""
AI Image Upscaler - GUI Application
Modern interface with file picker, progress tracking, quality enhancement, and 8K upscaling
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import threading
import os
from pathlib import Path
import torch
import numpy as np
import cv2

# Import the upscaler
from basicsr.archs.rrdbnet_arch import RRDBNet
from basicsr.utils.download_util import load_file_from_url

# Import quality enhancement pipeline
from upscaler_v2 import PostProcessor


class SimpleRealESRGAN:
    """Simplified Real-ESRGAN wrapper for GUI"""
    
    def __init__(self, device, scale=4):
        self.device = device
        self.scale = scale
        self.model = None
        
    def load_weights(self, model_path=None, progress_callback=None):
        """Load model weights with progress callback"""
        if model_path is None or not os.path.exists(model_path):
            if progress_callback:
                progress_callback("Downloading model weights...", 0)
            
            model_url = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth'
            model_path = 'RealESRGAN_x4plus.pth'
            
            if not os.path.exists(model_path):
                model_path = load_file_from_url(url=model_url, file_name='RealESRGAN_x4plus.pth')
        
        if progress_callback:
            progress_callback("Loading model...", 10)
        
        # Create model
        self.model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
        
        # Load weights
        loadnet = torch.load(model_path, map_location=self.device)
        if 'params_ema' in loadnet:
            keyname = 'params_ema'
        else:
            keyname = 'params'
        self.model.load_state_dict(loadnet[keyname], strict=True)
        
        self.model.eval()
        self.model = self.model.to(self.device)
        
        if progress_callback:
            progress_callback("Model loaded!", 20)
        
    def predict(self, img, progress_callback=None, tile_size=256):
        """Upscale an image with tile-based processing and proper alpha-blended seams"""
        if progress_callback:
            progress_callback("Preparing image...", 30)
        
        # Convert PIL to numpy
        img_np = np.array(img)
        h, w, c = img_np.shape
        
        # Calculate output size
        output_h = h * self.scale
        output_w = w * self.scale
        
        # Use float32 accumulator + weight map for proper blending
        output_acc = np.zeros((output_h, output_w, c), dtype=np.float32)
        weight_map = np.zeros((output_h, output_w, 1), dtype=np.float32)
        
        # Tile parameters
        tile_overlap = 32  # Overlap to avoid seams
        step = tile_size - tile_overlap
        
        # Count tiles for progress
        y_positions = list(range(0, h, step))
        x_positions = list(range(0, w, step))
        total_tiles = len(y_positions) * len(x_positions)
        
        if progress_callback:
            progress_callback(f"Processing {total_tiles} tiles with blend...", 40)
        
        tile_count = 0
        
        for y in y_positions:
            for x in x_positions:
                # Extract tile (clamp to image bounds)
                tile_h = min(tile_size, h - y)
                tile_w = min(tile_size, w - x)
                tile = img_np[y:y+tile_h, x:x+tile_w, :]
                
                # Convert to tensor
                tile_tensor = torch.from_numpy(tile).float().permute(2, 0, 1).unsqueeze(0) / 255.0
                tile_tensor = tile_tensor.to(self.device)
                
                # Inference
                with torch.no_grad():
                    output_tile = self.model(tile_tensor)
                
                # Convert back to float numpy
                output_tile = output_tile.squeeze(0).permute(1, 2, 0).cpu().numpy()
                output_tile = np.clip(output_tile * 255.0, 0, 255)
                
                out_h, out_w = output_tile.shape[:2]
                out_y = y * self.scale
                out_x = x * self.scale
                
                # Create linear ramp weight for blending overlap regions
                blend_w = np.ones((out_h, out_w, 1), dtype=np.float32)
                overlap_scaled = tile_overlap * self.scale
                
                # Ramp on left edge (if not first column)
                if x > 0:
                    ramp_len = min(overlap_scaled, out_w)
                    ramp = np.linspace(0, 1, ramp_len).reshape(1, -1, 1)
                    blend_w[:, :ramp_len, :] *= ramp
                
                # Ramp on top edge (if not first row)
                if y > 0:
                    ramp_len = min(overlap_scaled, out_h)
                    ramp = np.linspace(0, 1, ramp_len).reshape(-1, 1, 1)
                    blend_w[:ramp_len, :, :] *= ramp
                
                # Accumulate weighted tile
                output_acc[out_y:out_y+out_h, out_x:out_x+out_w, :] += output_tile * blend_w
                weight_map[out_y:out_y+out_h, out_x:out_x+out_w, :] += blend_w
                
                # Update progress
                tile_count += 1
                progress = 40 + int((tile_count / total_tiles) * 40)
                if progress_callback:
                    progress_callback(f"Processing tile {tile_count}/{total_tiles}...", progress)
        
        if progress_callback:
            progress_callback("Blending tiles...", 82)
        
        # Normalize by weight map (avoid division by zero)
        weight_map = np.maximum(weight_map, 1e-6)
        output_np = (output_acc / weight_map).astype(np.uint8)
        
        if progress_callback:
            progress_callback("Finalizing output...", 85)
        
        return Image.fromarray(output_np)


class ImageUpscalerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Image Upscaler - 4K/8K/16K")
        self.root.geometry("700x850")
        self.root.resizable(False, False)
        
        # Variables
        self.input_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.resolution = tk.StringVar(value="original")  # Default to Original 4× for best quality
        self.status_text = tk.StringVar(value="Ready")
        self.progress_value = tk.DoubleVar(value=0)
        
        # Quality enhancement variables (individual controls)
        self.sharpen_value = tk.DoubleVar(value=0.5)
        self.saturation_value = tk.DoubleVar(value=1.15)
        self.clahe_value = tk.DoubleVar(value=1.5)
        self.color_preserve_value = tk.DoubleVar(value=0.5)
        self.preserve_colors = tk.BooleanVar(value=True)
        self.enhancement_level = tk.StringVar(value="standard")
        
        # Device - Use GPU when available for much faster processing
        self.use_gpu = True  # GPU enabled by default
        self.device = torch.device('cuda' if (torch.cuda.is_available() and self.use_gpu) else 'cpu')
        self.model = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the user interface"""
        
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame, 
            text="🎨 AI Image Upscaler",
            font=("Segoe UI", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=15)
        
        # Main content frame
        content_frame = tk.Frame(self.root, padx=30, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Input file selection
        input_frame = tk.LabelFrame(content_frame, text="Input Image", font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        input_entry = tk.Entry(input_frame, textvariable=self.input_path, font=("Segoe UI", 10), state="readonly")
        input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(
            input_frame, 
            text="Browse...", 
            command=self.browse_input,
            bg="#3498db",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=15
        )
        browse_btn.pack(side=tk.RIGHT)
        
        # Output file selection
        output_frame = tk.LabelFrame(content_frame, text="Output Location (Optional)", font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        output_frame.pack(fill=tk.X, pady=(0, 15))
        
        output_entry = tk.Entry(output_frame, textvariable=self.output_path, font=("Segoe UI", 10), state="readonly")
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        output_btn = tk.Button(
            output_frame, 
            text="Browse...", 
            command=self.browse_output,
            bg="#3498db",
            fg="white",
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=15
        )
        output_btn.pack(side=tk.RIGHT)
        
        # Resolution selection
        res_frame = tk.LabelFrame(content_frame, text="Target Resolution", font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        res_frame.pack(fill=tk.X, pady=(0, 15))
        
        res_original = tk.Radiobutton(
            res_frame, 
            text="Original 4× (Best Quality)", 
            variable=self.resolution, 
            value="original",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        )
        res_original.pack(side=tk.LEFT, padx=10)
        
        res_4k = tk.Radiobutton(
            res_frame, 
            text="4K", 
            variable=self.resolution, 
            value="4k",
            font=("Segoe UI", 10),
            cursor="hand2"
        )
        res_4k.pack(side=tk.LEFT, padx=8)
        
        res_8k = tk.Radiobutton(
            res_frame, 
            text="8K", 
            variable=self.resolution, 
            value="8k",
            font=("Segoe UI", 10),
            cursor="hand2"
        )
        res_8k.pack(side=tk.LEFT, padx=8)
        
        res_16k = tk.Radiobutton(
            res_frame, 
            text="16K", 
            variable=self.resolution, 
            value="16k",
            font=("Segoe UI", 10),
            cursor="hand2"
        )
        res_16k.pack(side=tk.LEFT, padx=8)
        
        # Device info
        device_label = tk.Label(
            res_frame,
            text=f"🖥️ Using: {self.device.type.upper()}",
            font=("Segoe UI", 9),
            fg="#27ae60" if self.device.type == "cuda" else "#e67e22"
        )
        device_label.pack(side=tk.RIGHT, padx=10)
        
        # Quality Enhancement controls
        quality_frame = tk.LabelFrame(content_frame, text="Quality Enhancement", font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        quality_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Sharpening slider
        sharp_row = tk.Frame(quality_frame)
        sharp_row.pack(fill=tk.X, pady=2)
        tk.Label(sharp_row, text="Sharpening:", font=("Segoe UI", 9), width=14, anchor='w').pack(side=tk.LEFT)
        tk.Scale(sharp_row, variable=self.sharpen_value, from_=0.0, to=1.0, resolution=0.05,
                 orient=tk.HORIZONTAL, length=350, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=5)
        tk.Label(sharp_row, text="(0 = off, 0.5 = standard)", font=("Segoe UI", 8), fg="#7f8c8d").pack(side=tk.LEFT)
        
        # Saturation slider
        sat_row = tk.Frame(quality_frame)
        sat_row.pack(fill=tk.X, pady=2)
        tk.Label(sat_row, text="Saturation:", font=("Segoe UI", 9), width=14, anchor='w').pack(side=tk.LEFT)
        tk.Scale(sat_row, variable=self.saturation_value, from_=1.0, to=1.5, resolution=0.05,
                 orient=tk.HORIZONTAL, length=350, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=5)
        tk.Label(sat_row, text="(1.0 = off, 1.15 = standard)", font=("Segoe UI", 8), fg="#7f8c8d").pack(side=tk.LEFT)
        
        # CLAHE Contrast slider
        clahe_row = tk.Frame(quality_frame)
        clahe_row.pack(fill=tk.X, pady=2)
        tk.Label(clahe_row, text="CLAHE Contrast:", font=("Segoe UI", 9), width=14, anchor='w').pack(side=tk.LEFT)
        tk.Scale(clahe_row, variable=self.clahe_value, from_=0.0, to=3.0, resolution=0.1,
                 orient=tk.HORIZONTAL, length=350, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=5)
        tk.Label(clahe_row, text="(0 = off, 1.5 = standard)", font=("Segoe UI", 8), fg="#7f8c8d").pack(side=tk.LEFT)
        
        # Color Preservation slider
        color_row = tk.Frame(quality_frame)
        color_row.pack(fill=tk.X, pady=2)
        tk.Label(color_row, text="Color Preserve:", font=("Segoe UI", 9), width=14, anchor='w').pack(side=tk.LEFT)
        tk.Scale(color_row, variable=self.color_preserve_value, from_=0.0, to=1.0, resolution=0.05,
                 orient=tk.HORIZONTAL, length=350, font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=5)
        tk.Label(color_row, text="(0 = off, 0.5 = standard)", font=("Segoe UI", 8), fg="#7f8c8d").pack(side=tk.LEFT)
        
        # Progress section
        progress_frame = tk.LabelFrame(content_frame, text="Progress", font=("Segoe UI", 10, "bold"), padx=10, pady=10)
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.progress_bar = ttk.Progressbar(
            progress_frame, 
            variable=self.progress_value, 
            maximum=100,
            mode='determinate',
            length=600
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        
        status_label = tk.Label(
            progress_frame, 
            textvariable=self.status_text,
            font=("Segoe UI", 9),
            fg="#7f8c8d"
        )
        status_label.pack()
        
        # Action buttons
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.upscale_btn = tk.Button(
            button_frame,
            text="🚀 Start Upscaling",
            command=self.start_upscaling,
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=10
        )
        self.upscale_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 10))
        
        batch_btn = tk.Button(
            button_frame,
            text="📁 Batch Mode",
            command=self.batch_mode,
            bg="#9b59b6",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=10
        )
        batch_btn.pack(side=tk.RIGHT, expand=True, fill=tk.X)
        
    def browse_input(self):
        """Open file dialog for input selection"""
        filename = filedialog.askopenfilename(
            title="Select Image to Upscale",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("All files", "*.*")
            ]
        )
        if filename:
            self.input_path.set(filename)
            # Auto-suggest output path
            if not self.output_path.get():
                input_name = Path(filename).stem
                output_name = f"output_{input_name}_{self.resolution.get()}.png"
                self.output_path.set(str(Path(filename).parent / output_name))
    
    def browse_output(self):
        """Open file dialog for output selection"""
        filename = filedialog.asksaveasfilename(
            title="Save Upscaled Image As",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def update_progress(self, message, value):
        """Update progress bar and status"""
        self.status_text.set(message)
        self.progress_value.set(value)
        self.root.update_idletasks()
    
    def start_upscaling(self):
        """Start the upscaling process"""
        if not self.input_path.get():
            messagebox.showerror("Error", "Please select an input image!")
            return
        
        if not os.path.exists(self.input_path.get()):
            messagebox.showerror("Error", "Input file does not exist!")
            return
        
        # Disable button during processing
        self.upscale_btn.config(state=tk.DISABLED)
        
        # Run in thread to keep UI responsive
        thread = threading.Thread(target=self.upscale_image, daemon=True)
        thread.start()
    
    def upscale_image(self):
        """Perform the upscaling with quality enhancement"""
        try:
            input_file = self.input_path.get()
            output_file = self.output_path.get()
            target_res = self.resolution.get()
            
            # Auto-generate output path if not set
            if not output_file:
                input_name = Path(input_file).stem
                output_file = str(Path(input_file).parent / f"output_{input_name}_{target_res}.png")
                self.output_path.set(output_file)
            
            self.update_progress("Loading model...", 0)
            
            # Load model
            if self.model is None:
                self.model = SimpleRealESRGAN(self.device, scale=4)
                self.model.load_weights(progress_callback=self.update_progress)
            
            # Load image
            self.update_progress("Loading input image...", 25)
            img = Image.open(input_file).convert("RGB")
            original_size = img.size
            
            # Upscale
            sr_image = self.model.predict(img, progress_callback=self.update_progress)
            
            # Quality enhancement pipeline (using individual slider values)
            self.update_progress("Enhancing quality...", 83)
            post = PostProcessor(preset='standard')
            post.params['sharpen_amount'] = self.sharpen_value.get()
            post.params['saturation'] = self.saturation_value.get()
            post.params['clahe_clip'] = self.clahe_value.get()
            post.params['color_preserve'] = self.color_preserve_value.get()
            
            sr_image = post.enhance(img, sr_image)
            
            # Resize to target resolution (preserving aspect ratio)
            self.update_progress("Resizing to target resolution...", 88)
            if target_res != "original":
                long_edges = {"4k": 3840, "8k": 7680, "16k": 15360}
                target_long = long_edges.get(target_res, 3840)
                w, h = sr_image.size
                if w >= h:
                    new_w = target_long
                    new_h = int(h * target_long / w)
                else:
                    new_h = target_long
                    new_w = int(w * target_long / h)
                new_w = new_w - (new_w % 2)
                new_h = new_h - (new_h % 2)
                target_size = (new_w, new_h)
                sr_image = sr_image.resize(target_size, Image.LANCZOS)
            
            # Save with optimal settings
            self.update_progress("Saving output...", 95)
            ext = Path(output_file).suffix.lower()
            if ext in ('.jpg', '.jpeg'):
                sr_image.save(output_file, quality=98, subsampling=0)
            else:
                sr_image.save(output_file, compress_level=1)
            
            # Calculate sizes
            input_size = os.path.getsize(input_file) / (1024 * 1024)
            output_size = os.path.getsize(output_file) / (1024 * 1024)
            
            self.update_progress("Complete!", 100)
            
            # Show success message
            final_size = sr_image.size
            messagebox.showinfo(
                "Success!",
                f"Image upscaled successfully!\n\n"
                f"Original: {original_size[0]}×{original_size[1]} ({input_size:.2f} MB)\n"
                f"Upscaled: {final_size[0]}×{final_size[1]} ({output_size:.2f} MB)\n"
                f"Resolution: {target_res.upper()}\n\n"
                f"Saved to: {output_file}"
            )
            
            # Reset
            self.progress_value.set(0)
            self.status_text.set("Ready for next image")
            
        except Exception as e:
            messagebox.showerror("Error", f"Upscaling failed:\n{str(e)}")
            self.update_progress("Error occurred", 0)
        
        finally:
            self.upscale_btn.config(state=tk.NORMAL)
    
    def batch_mode(self):
        """Batch process multiple images"""
        folder = filedialog.askdirectory(title="Select Folder with Images")
        if not folder:
            return
        
        # Find all images
        extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
        image_files = []
        for ext in extensions:
            image_files.extend(Path(folder).glob(f"*{ext}"))
            image_files.extend(Path(folder).glob(f"*{ext.upper()}"))
        
        if not image_files:
            messagebox.showwarning("No Images", "No images found in selected folder!")
            return
        
        result = messagebox.askyesno(
            "Batch Processing",
            f"Found {len(image_files)} images.\n\n"
            f"Resolution: {self.resolution.get().upper()}\n"
            f"Output: {folder}/upscaled/\n\n"
            f"Continue?"
        )
        
        if result:
            self.batch_process(folder, image_files)
    
    def batch_process(self, folder, image_files):
        """Process multiple images"""
        output_folder = Path(folder) / "upscaled"
        output_folder.mkdir(exist_ok=True)
        
        self.upscale_btn.config(state=tk.DISABLED)
        
        def process():
            try:
                # Load model once
                if self.model is None:
                    self.model = SimpleRealESRGAN(self.device, scale=4)
                    self.model.load_weights(progress_callback=self.update_progress)
                
                target_res = self.resolution.get()
                
                for i, img_path in enumerate(image_files, 1):
                    self.update_progress(f"Processing {i}/{len(image_files)}: {img_path.name}", 
                                       int((i-1) / len(image_files) * 100))
                    
                    try:
                        # Load and upscale
                        img = Image.open(img_path).convert("RGB")
                        sr_image = self.model.predict(img)
                        
                        # Quality enhancement (using slider values)
                        post = PostProcessor(preset='standard')
                        post.params['sharpen_amount'] = self.sharpen_value.get()
                        post.params['saturation'] = self.saturation_value.get()
                        post.params['clahe_clip'] = self.clahe_value.get()
                        post.params['color_preserve'] = self.color_preserve_value.get()
                        sr_image = post.enhance(img, sr_image)
                        
                        # Resize (preserving aspect ratio) - skip if 'original'
                        if target_res != "original":
                            long_edges = {"4k": 3840, "8k": 7680, "16k": 15360}
                            target_long = long_edges.get(target_res, 3840)
                            w, h = sr_image.size
                            if w >= h:
                                new_w = target_long
                                new_h = int(h * target_long / w)
                            else:
                                new_h = target_long
                                new_w = int(w * target_long / h)
                            new_w = new_w - (new_w % 2)
                            new_h = new_h - (new_h % 2)
                            target_size = (new_w, new_h)
                            sr_image = sr_image.resize(target_size, Image.LANCZOS)
                        
                        # Save with optimal settings
                        output_path = output_folder / f"{img_path.stem}_{target_res}.png"
                        sr_image.save(str(output_path), compress_level=1)
                        
                    except Exception as e:
                        print(f"Error processing {img_path.name}: {e}")
                        continue
                
                self.update_progress("Batch processing complete!", 100)
                messagebox.showinfo("Complete", f"Processed {len(image_files)} images!\n\nSaved to: {output_folder}")
                
            except Exception as e:
                messagebox.showerror("Error", f"Batch processing failed:\n{str(e)}")
            
            finally:
                self.upscale_btn.config(state=tk.NORMAL)
                self.progress_value.set(0)
                self.status_text.set("Ready")
        
        thread = threading.Thread(target=process, daemon=True)
        thread.start()


def main():
    root = tk.Tk()
    app = ImageUpscalerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
