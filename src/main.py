import os
import shutil
from PIL import Image, ImageEnhance, ImageOps
import tkinter as tk
from tkinter import filedialog, messagebox

# Image processing functions
def process_image(img_path, params):
    img = Image.open(img_path).convert('RGB')
    # Tone mapping (manual gamma correction)
    if params['tone'] != 1.0:
        import numpy as np
        arr = np.array(img).astype(np.float32) / 255.0
        arr = np.power(arr, params['tone'])
        arr = (arr * 255).clip(0, 255).astype(np.uint8)
        img = Image.fromarray(arr)
    # Gradient curve (simple contrast)
    if params['contrast'] != 1.0:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(params['contrast'])
    # Brightness
    if params['brightness'] != 1.0:
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(params['brightness'])
    # Color
    if params['color'] != 1.0:
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(params['color'])
    # Luminosity (simple exposure)
    if params['luminosity'] != 1.0:
        img = ImageEnhance.Brightness(img).enhance(params['luminosity'])
    return img

def process_folder(input_folder, output_folder, params):
    for root, dirs, files in os.walk(input_folder):
        rel_path = os.path.relpath(root, input_folder)
        out_dir = os.path.join(output_folder, rel_path)
        os.makedirs(out_dir, exist_ok=True)
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.tiff')):
                in_path = os.path.join(root, file)
                out_path = os.path.join(out_dir, file)
                try:
                    img = process_image(in_path, params)
                    img.save(out_path)
                except Exception as e:
                    print(f"Error processing {in_path}: {e}")

# GUI
def run_gui():
    def select_input():
        folder = filedialog.askdirectory()
        input_var.set(folder)
    def select_output():
        folder = filedialog.askdirectory()
        output_var.set(folder)
    def run_process():
        params = {
            'tone': tone_var.get(),
            'contrast': contrast_var.get(),
            'brightness': brightness_var.get(),
            'color': color_var.get(),
            'luminosity': luminosity_var.get(),
        }
        input_folder = input_var.get()
        output_folder = output_var.get()
        if not input_folder or not output_folder:
            messagebox.showerror("Error", "Please select both input and output folders.")
            return
        process_folder(input_folder, output_folder, params)
        messagebox.showinfo("Done", "Processing complete!")

    root = tk.Tk()
    root.title("Image Batch Processor")
    input_var = tk.StringVar()
    output_var = tk.StringVar()
    tone_var = tk.DoubleVar(value=1.0)
    contrast_var = tk.DoubleVar(value=1.0)
    brightness_var = tk.DoubleVar(value=1.0)
    color_var = tk.DoubleVar(value=1.0)
    luminosity_var = tk.DoubleVar(value=1.0)

    tk.Label(root, text="Input Folder:").grid(row=0, column=0)
    tk.Entry(root, textvariable=input_var, width=40).grid(row=0, column=1)
    tk.Button(root, text="Browse", command=select_input).grid(row=0, column=2)

    tk.Label(root, text="Output Folder:").grid(row=1, column=0)
    tk.Entry(root, textvariable=output_var, width=40).grid(row=1, column=1)
    tk.Button(root, text="Browse", command=select_output).grid(row=1, column=2)

    tk.Label(root, text="Tone (gamma)").grid(row=2, column=0)
    tk.Scale(root, variable=tone_var, from_=0.0, to=3.0, resolution=0.01, orient=tk.HORIZONTAL, length=300).grid(row=2, column=1, columnspan=2)
    tk.Label(root, text="Contrast").grid(row=3, column=0)
    tk.Scale(root, variable=contrast_var, from_=0.0, to=3.0, resolution=0.01, orient=tk.HORIZONTAL, length=300).grid(row=3, column=1, columnspan=2)
    tk.Label(root, text="Brightness").grid(row=4, column=0)
    tk.Scale(root, variable=brightness_var, from_=0.0, to=3.0, resolution=0.01, orient=tk.HORIZONTAL, length=300).grid(row=4, column=1, columnspan=2)
    tk.Label(root, text="Color").grid(row=5, column=0)
    tk.Scale(root, variable=color_var, from_=0.0, to=3.0, resolution=0.01, orient=tk.HORIZONTAL, length=300).grid(row=5, column=1, columnspan=2)
    tk.Label(root, text="Luminosity").grid(row=6, column=0)
    tk.Scale(root, variable=luminosity_var, from_=0.0, to=3.0, resolution=0.01, orient=tk.HORIZONTAL, length=300).grid(row=6, column=1, columnspan=2)

    tk.Button(root, text="Process Images", command=run_process).grid(row=7, column=1)
    root.mainloop()

if __name__ == "__main__":
    run_gui()
