import cv2
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import numpy as np

# Set the appearance and theme
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class StylishPhotoshop(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Mini Photoshop Pro")
        self.geometry("1100x750")

        # State Variables
        self.raw_image = None
        self.processed_image = None
        
        # --- Layout Configuration ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar (Controls)
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="MINI PHOTO", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=(20, 10))

        self.btn_open = ctk.CTkButton(self.sidebar, text="Open Image", command=self.load_image)
        self.btn_open.pack(pady=10, padx=20)

        # Filters Section
        self.filter_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.filter_frame.pack(fill="x", pady=20)

        ctk.CTkLabel(self.filter_frame, text="Basic Filters", font=("Arial", 12, "bold")).pack()
        
        buttons = [
            ("Grayscale", self.apply_grayscale),
            ("Edge Detect", self.apply_canny),
            ("Sharpen", self.apply_sharpen)
        ]
        for text, cmd in buttons:
            ctk.CTkButton(self.filter_frame, text=text, command=cmd, fg_color="#3a3a3a", hover_color="#505050").pack(pady=5, padx=20)

        # Adjustment Section
        ctk.CTkLabel(self.sidebar, text="Adjustments", font=("Arial", 12, "bold")).pack(pady=(20,0))
        
        self.blur_label = ctk.CTkLabel(self.sidebar, text="Blur Amount: 0")
        self.blur_label.pack()
        self.blur_slider = ctk.CTkSlider(self.sidebar, from_=0, to=30, command=self.apply_blur)
        self.blur_slider.set(0)
        self.blur_slider.pack(pady=5, padx=20)

        self.bright_label = ctk.CTkLabel(self.sidebar, text="Brightness: 0")
        self.bright_label.pack()
        self.bright_slider = ctk.CTkSlider(self.sidebar, from_=-100, to=100, command=self.apply_brightness)
        self.bright_slider.set(0)
        self.bright_slider.pack(pady=5, padx=20)

        # 2. Main View (Canvas)
        self.display_frame = ctk.CTkFrame(self, corner_radius=15)
        self.display_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        self.image_label = ctk.CTkLabel(self.display_frame, text="Drop an image to start", text_color="gray")
        self.image_label.pack(expand=True, fill="both")

        # Bottom Bar (Save/Reset)
        self.bottom_bar = ctk.CTkFrame(self, height=60)
        self.bottom_bar.grid(row=1, column=0, columnspan=2, sticky="ew")
        
        self.btn_reset = ctk.CTkButton(self.bottom_bar, text="Reset Changes", fg_color="transparent", border_width=1, command=self.reset_image)
        self.btn_reset.pack(side="left", padx=20, pady=10)

        self.btn_save = ctk.CTkButton(self.bottom_bar, text="Save Export", fg_color="#2ecc71", hover_color="#27ae60", command=self.save_image)
        self.btn_save.pack(side="right", padx=20, pady=10)

    # --- Logic ---

    def load_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.jpeg")])
        if path:
            self.raw_image = cv2.imread(path)
            self.processed_image = self.raw_image.copy()
            self.update_preview()

    def update_preview(self):
        if self.processed_image is not None:
            # OpenCV BGR -> RGB
            img_rgb = cv2.cvtColor(self.processed_image, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(img_rgb)
            
            # Smart Resize
            canvas_w = self.display_frame.winfo_width()
            canvas_h = self.display_frame.winfo_height()
            if canvas_w < 10: canvas_w, canvas_h = 800, 600 # Default if not rendered yet
            
            img_pil.thumbnail((canvas_w - 40, canvas_h - 40))
            
            img_ctk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=img_pil.size)
            self.image_label.configure(image=img_ctk, text="")

    def apply_grayscale(self):
        if self.raw_image is None: return
        gray = cv2.cvtColor(self.raw_image, cv2.COLOR_BGR2GRAY)
        self.processed_image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        self.update_preview()

    def apply_canny(self):
        if self.raw_image is None: return
        edges = cv2.Canny(self.raw_image, 100, 200)
        self.processed_image = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        self.update_preview()

    def apply_sharpen(self):
        if self.raw_image is None: return
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        self.processed_image = cv2.filter2D(self.raw_image, -1, kernel)
        self.update_preview()

    def apply_blur(self, val):
        if self.raw_image is None: return
        self.blur_label.configure(text=f"Blur Amount: {int(val)}")
        size = int(val)
        if size < 1: size = 1
        if size % 2 == 0: size += 1
        self.processed_image = cv2.GaussianBlur(self.raw_image, (size, size), 0)
        self.update_preview()

    def apply_brightness(self, val):
        if self.raw_image is None: return
        self.bright_label.configure(text=f"Brightness: {int(val)}")
        self.processed_image = cv2.convertScaleAbs(self.raw_image, alpha=1.0, beta=int(val))
        self.update_preview()

    def reset_image(self):
        if self.raw_image is not None:
            self.processed_image = self.raw_image.copy()
            self.blur_slider.set(0)
            self.bright_slider.set(0)
            self.update_preview()

    def save_image(self):
        if self.processed_image is None: return
        path = filedialog.asksaveasfilename(defaultextension=".png")
        if path:
            cv2.imwrite(path, self.processed_image)
            messagebox.showinfo("Export Successful", f"Image saved to: {path}")

if __name__ == "__main__":
    app = StylishPhotoshop()
    app.mainloop()