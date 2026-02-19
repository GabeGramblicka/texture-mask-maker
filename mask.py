import json
import os
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from tkinterdnd2 import DND_FILES, TkinterDnD
from PIL import Image

def load_mask(path, target_size):
  """Load a grayscale mask and resize to match target_size."""
  img = Image.open(path).convert("L")
  if img.size != target_size:
    img = img.resize(target_size, Image.BILINEAR)
  return img

def pack_mask_map(red_mask=None, green_mask=None, blue_mask=None, alpha_mask=None, output_path="mask_map.png"):
  mask_paths = [red_mask, green_mask, blue_mask, alpha_mask]
  for path in mask_paths:
    if path:
      base_size = Image.open(path).size
      break
  else:
    raise ValueError("At least one mask must be provided.")
  
  r = load_mask(red_mask, base_size) if red_mask else Image.new("L", base_size, 0)
  g = load_mask(green_mask, base_size) if green_mask else Image.new("L", base_size, 0)
  b = load_mask(blue_mask, base_size) if blue_mask else Image.new("L", base_size, 0)
  a = load_mask(alpha_mask, base_size) if alpha_mask else Image.new("L", base_size, 255)
  
  packed = Image.merge("RGBA", (r, g, b, a))
  packed.save(output_path)
  return output_path

def combine_rgb_alpha(rgb_texture_path, alpha_texture_path, output_path="combined.png"):
  """Combine RGB from one texture with RGB of another converted to alpha channel."""
  rgb_img = Image.open(rgb_texture_path).convert("RGB")
  alpha_source_img = Image.open(alpha_texture_path).convert("RGB")
  
  # Resize alpha source image to match RGB image size if needed
  if alpha_source_img.size != rgb_img.size:
    alpha_source_img = alpha_source_img.resize(rgb_img.size, Image.BILINEAR)
  
  # Convert the RGB of the alpha source image to grayscale to use as alpha
  alpha_channel = alpha_source_img.convert("L")
  
  # Split RGB channels and combine with new alpha
  r, g, b = rgb_img.split()
  result = Image.merge("RGBA", (r, g, b, alpha_channel))
  result.save(output_path)
  return output_path

class MaskPackerApp:
  def __init__(self, root):
    self.root = root
    self.output_dir = os.getcwd()
    root.title("Mask Packer & Texture Combiner")
    root.geometry("550x450")

    dir_frame = tk.Frame(root)
    dir_frame.pack(fill="x", padx=10, pady=5)
    tk.Button(dir_frame, text="Choose Output Folder", command=self.choose_output_dir).pack(side="left")
    self.dir_label = tk.Label(dir_frame, text=self.output_dir)
    self.dir_label.pack(side="left", padx=10)
    
    # Create notebook for tabs
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Tab 1: Individual channel packing
    tab1 = tk.Frame(notebook)
    notebook.add(tab1, text="Pack Channels")
    self.create_channel_packer_tab(tab1)
    
    # Tab 2: RGB + Alpha combining
    tab2 = tk.Frame(notebook)
    notebook.add(tab2, text="Combine RGB + Alpha")
    self.create_rgb_alpha_tab(tab2)

    self.output_dir = self.load_output_dir()
    self.dir_label.config(text=self.output_dir)
  
  def choose_output_dir(self):
    folder = filedialog.askdirectory(initialdir=self.output_dir)
    if folder:  # user didn't cancel
      self.output_dir = folder
      self.dir_label.config(text=folder)
      self.save_output_dir()
  
  def load_output_dir(self):
    if os.path.exists("config.json"):
      with open("config.json", "r") as f:
        data = json.load(f)
        return data.get("output_dir", os.getcwd())
    return os.getcwd()

  def save_output_dir(self):
    with open("config.json", "w") as f:
      json.dump({"output_dir": self.output_dir}, f)

  def create_channel_packer_tab(self, parent):
    self.files = {"Red": None, "Green": None, "Blue": None, "Alpha": None}
    
    row = 0
    for channel in self.files:
      tk.Label(parent, text=f"{channel} mask:").grid(row=row, column=0, sticky="w", padx=10, pady=10)
      
      drop_label = tk.Label(
        parent,
        text="Drag & Drop file here",
        relief="groove",
        width=40,
        height=2,
        anchor="center",
      )
      drop_label.grid(row=row, column=1, padx=10, pady=5)
      drop_label.drop_target_register(DND_FILES)
      drop_label.dnd_bind("<<Drop>>", lambda e, c=channel: self.drop_file(e, c))
      
      self.files[channel] = {"path": None, "label": drop_label}
      row += 1
    
    tk.Label(parent, text="Output file:").grid(row=row, column=0, sticky="w", padx=10, pady=10)
    self.output_entry = tk.Entry(parent, width=30)
    self.output_entry.insert(0, "mask_map.png")
    self.output_entry.grid(row=row, column=1, padx=10, pady=5)
    
    row += 1
    tk.Button(parent, text="Pack Mask Map", command=self.run_channel_packer).grid(row=row, column=0, columnspan=2, pady=20)
  
  def create_rgb_alpha_tab(self, parent):
    self.rgb_texture = {"path": None, "label": None}
    self.alpha_texture = {"path": None, "label": None}
    
    row = 0
    
    # RGB texture input
    tk.Label(parent, text="RGB Texture:").grid(row=row, column=0, sticky="w", padx=10, pady=10)
    rgb_label = tk.Label(
      parent,
      text="Drag & Drop RGB texture here",
      relief="groove",
      width=40,
      height=2,
      anchor="center",
    )
    rgb_label.grid(row=row, column=1, padx=10, pady=5)
    rgb_label.drop_target_register(DND_FILES)
    rgb_label.dnd_bind("<<Drop>>", lambda e: self.drop_rgb_texture(e))
    self.rgb_texture["label"] = rgb_label
    
    row += 1
    
    # Alpha texture input
    tk.Label(parent, text="Alpha Source:").grid(row=row, column=0, sticky="w", padx=10, pady=10)
    alpha_label = tk.Label(
      parent,
      text="Drag & Drop alpha texture here",
      relief="groove",
      width=40,
      height=2,
      anchor="center",
    )
    alpha_label.grid(row=row, column=1, padx=10, pady=5)
    alpha_label.drop_target_register(DND_FILES)
    alpha_label.dnd_bind("<<Drop>>", lambda e: self.drop_alpha_texture(e))
    self.alpha_texture["label"] = alpha_label
    
    row += 1
    
    # Output file
    tk.Label(parent, text="Output file:").grid(row=row, column=0, sticky="w", padx=10, pady=10)
    self.combine_output_entry = tk.Entry(parent, width=30)
    self.combine_output_entry.insert(0, "combined.png")
    self.combine_output_entry.grid(row=row, column=1, padx=10, pady=5)
    
    row += 1
    tk.Button(parent, text="Combine Textures", command=self.run_combine).grid(row=row, column=0, columnspan=2, pady=20)
  
  def drop_file(self, event, channel):
    path = event.data.strip("{}")  # handle spaces in filenames
    if os.path.isfile(path):
      self.files[channel]["path"] = path
      self.files[channel]["label"].config(text=os.path.basename(path))
      
      # Auto-set output filename based on first image dropped
      if self.output_entry.get() == "mask_map.png":
        base_name = os.path.splitext(os.path.basename(path))[0]
        self.output_entry.delete(0, tk.END)
        self.output_entry.insert(0, f"{base_name}_mask.png")
    else:
      messagebox.showerror("Error", f"Invalid file: {path}")
  
  def drop_rgb_texture(self, event):
    path = event.data.strip("{}")
    if os.path.isfile(path):
      self.rgb_texture["path"] = path
      self.rgb_texture["label"].config(text=os.path.basename(path))
      
      # Auto-set output filename based on RGB texture
      base_name = os.path.splitext(os.path.basename(path))[0]
      self.combine_output_entry.delete(0, tk.END)
      self.combine_output_entry.insert(0, f"{base_name}_mask.png")
    else:
      messagebox.showerror("Error", f"Invalid file: {path}")
  
  def drop_alpha_texture(self, event):
    path = event.data.strip("{}")
    if os.path.isfile(path):
      self.alpha_texture["path"] = path
      self.alpha_texture["label"].config(text=os.path.basename(path))
    else:
      messagebox.showerror("Error", f"Invalid file: {path}")
  
  def run_channel_packer(self):
    try:
      out_path = os.path.join(self.output_dir, self.combine_output_entry.get())
      result = pack_mask_map(
        red_mask=self.files["Red"]["path"],
        green_mask=self.files["Green"]["path"],
        blue_mask=self.files["Blue"]["path"],
        alpha_mask=self.files["Alpha"]["path"],
        output_path=out_path,
      )
      messagebox.showinfo("Success", f"Mask map saved as {result}")
    except Exception as e:
      messagebox.showerror("Error", str(e))
  
  def run_combine(self):
    try:
      if not self.rgb_texture["path"]:
        messagebox.showerror("Error", "Please provide an RGB texture")
        return
      if not self.alpha_texture["path"]:
        messagebox.showerror("Error", "Please provide an alpha source texture")
        return
      
      out_path = os.path.join(self.output_dir, self.combine_output_entry.get())
      result = combine_rgb_alpha(
        self.rgb_texture["path"],
        self.alpha_texture["path"],
        out_path
      )
      messagebox.showinfo("Success", f"Combined texture saved as {result}")
    except Exception as e:
      messagebox.showerror("Error", str(e))

if __name__ == "__main__":
  root = TkinterDnD.Tk()
  app = MaskPackerApp(root)
  root.mainloop()