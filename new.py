"""
Mica QR Studio - Enhanced Edition
A beautiful, modern QR/Barcode scanner with Windows 11 Mica effects and smooth animations

Features:
 ✨ Windows 11 Mica/Acrylic effects with dynamic transparency
 🎨 Modern, flat UI with Windows 11 styling
 📱 Responsive, resizable layout with adaptive components
 📷 Live camera scanning with real-time preview
 🖼️  Drag & drop support for images
 📋 Auto-install missing dependencies
 💾 Smart history management with export
 🎯 QR code generation with live preview
 ⚡ Optimized performance with threading

Auto-Installation:
    Run this script and it will automatically install all required packages!
    python mica_qr_studio_enhanced_v2.py

Manual Installation:
    pip install pillow pyzbar pyperclip opencv-python qrcode[pil] win32mica tkinterdnd2
"""

import os
import sys
import subprocess
import threading
import queue
import time
import csv
import datetime
import traceback
import platform
import webbrowser
from pathlib import Path
from io import BytesIO
import json

# ============================================================================
# AUTO-INSTALLER - Automatically install missing packages
# ============================================================================
def check_and_install_packages():
    """Check for required packages and install if missing"""
    required_packages = {
        'PIL': 'pillow',
        'pyzbar': 'pyzbar',
        'cv2': 'opencv-python',
        'qrcode': 'qrcode[pil]',
        'pyperclip': 'pyperclip',
        'win32mica': 'win32mica',
        'tkinterdnd2': 'tkinterdnd2'
    }
    
    missing = []
    for import_name, package_name in required_packages.items():
        try:
            __import__(import_name)
        except ImportError:
            missing.append(package_name)
    
    if missing:
        print("🔧 Installing missing packages...")
        print(f"   Missing: {', '.join(missing)}")
        
        for package in missing:
            try:
                print(f"   📦 Installing {package}...")
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package, '--quiet'])
                print(f"   ✓ {package} installed successfully")
            except Exception as e:
                print(f"   ⚠ Warning: Could not install {package}: {e}")
        
        print("\n✨ Installation complete! Starting application...\n")
        time.sleep(1)

# Run auto-installer
check_and_install_packages()

# ============================================================================
# IMPORTS
# ============================================================================
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

try:
    from PIL import Image, ImageTk, ImageGrab, ImageDraw, ImageFilter, ImageEnhance
except ImportError:
    print("⚠ Pillow not available. Some features will be limited.")
    Image = ImageTk = ImageGrab = None

try:
    from pyzbar.pyzbar import decode as zbar_decode
except ImportError:
    print("⚠ pyzbar not available. Decoding features will be limited.")
    zbar_decode = None

try:
    import cv2
except ImportError:
    print("⚠ OpenCV not available. Camera features will be disabled.")
    cv2 = None

try:
    import pyperclip
except ImportError:
    pyperclip = None

try:
    import qrcode
except ImportError:
    qrcode = None

try:
    import win32mica
    _have_win32mica = True
except ImportError:
    _have_win32mica = False

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
    _have_tkdnd = True
except ImportError:
    _have_tkdnd = False

# ============================================================================
# CONSTANTS & CONFIGURATION
# ============================================================================
APP_TITLE = "Mica QR Studio"
APP_VERSION = "2.1 Modern"
DEFAULT_SIZE = "1200x750"
MIN_SIZE = (900, 600)
HISTORY_LIMIT = 1000

# Color schemes (Refined for Win11 feel)
COLORS = {
    'dark': {
        'bg': '#202020',
        'surface': '#2b2b2b',
        'surface_light': '#313131',
        'accent': '#0078d4',
        'accent_hover': '#1084d8',
        'text': '#ffffff',
        'text_secondary': '#c6c6c6',
        'border': '#444444',
        'success': '#107c10',
        'warning': '#ffc83d',
        'error': '#e81123'
    },
    'light': {
        'bg': '#f3f3f3',
        'surface': '#ffffff',
        'surface_light': '#f9f9f9',
        'accent': '#0078d4',
        'accent_hover': '#005a9e',
        'text': '#000000',
        'text_secondary': '#555555',
        'border': '#e0e0e0',
        'success': '#107c10',
        'warning': '#f7630c',
        'error': '#e81123'
    }
}

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================
def is_windows_11():
    if platform.system() != "Windows":
        return False
    try:
        ver = platform.version().split('.')
        build = int(ver[2]) if len(ver) > 2 else 0
        return build >= 22000  # Windows 11 build number
    except:
        return False

def get_windows_theme():
    """Get Windows system theme preference"""
    if platform.system() != "Windows":
        return None
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
        val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
        winreg.CloseKey(key)
        return 'light' if val else 'dark'
    except:
        return 'dark'

def safe_clipboard_copy(text):
    """Safely copy text to clipboard with multiple fallback methods"""
    try:
        if pyperclip:
            pyperclip.copy(text)
            return True
    except:
        pass
    
    try:
        r = tk.Tk()
        r.withdraw()
        r.clipboard_clear()
        r.clipboard_append(text)
        r.update()
        r.destroy()
        return True
    except:
        return False

def create_rounded_rectangle(canvas, x1, y1, x2, y2, radius=20, **kwargs):
    """Create a rounded rectangle on canvas (Used by AnimatedButton)"""
    points = [
        x1+radius, y1,
        x1+radius, y1,
        x2-radius, y1,
        x2-radius, y1,
        x2, y1,
        x2, y1+radius,
        x2, y1+radius,
        x2, y2-radius,
        x2, y2-radius,
        x2, y2,
        x2-radius, y2,
        x2-radius, y2,
        x1+radius, y2,
        x1+radius, y2,
        x1, y2,
        x1, y2-radius,
        x1, y2-radius,
        x1, y1+radius,
        x1, y1+radius,
        x1, y1
    ]
    return canvas.create_polygon(points, **kwargs, smooth=True)

# ============================================================================
# ANIMATED WIDGETS (Unused in favor of styled ttk, but kept per request)
# ============================================================================
class AnimatedButton(tk.Canvas):
    """Custom button with hover animations"""
    def __init__(self, parent, text="Button", command=None, width=120, height=36, **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kwargs)
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.hover_scale = 1.0
        self.pressed = False
        
        self.rect = None
        self.text_id = None
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_press)
        self.bind('<ButtonRelease-1>', self.on_release)
        
        self.draw()
    
    def draw(self):
        self.delete('all')
        # Note: This widget is not theme-aware by default.
        # This is why styled ttk.Buttons are used instead.
        colors = COLORS.get(get_windows_theme() or 'dark', COLORS['dark'])
        
        scale = self.hover_scale
        w, h = self.width, self.height
        x1, y1 = (w - w*scale)/2, (h - h*scale)/2
        x2, y2 = w - x1, h - y1
        
        if self.pressed:
            bg_color = colors['accent']
        else:
            bg_color = colors['accent_hover'] if self.hover_scale > 1.0 else colors['accent']
        
        self.rect = create_rounded_rectangle(self, x1, y1, x2, y2, radius=6,
                                             fill=bg_color, outline='')
        self.text_id = self.create_text(w/2, h/2, text=self.text, 
                                       fill='white', font=('Segoe UI', 10, 'bold'))
    
    def on_enter(self, event):
        self.animate_scale(1.05)
    
    def on_leave(self, event):
        self.animate_scale(1.0)
        self.pressed = False
    
    def on_press(self, event):
        self.pressed = True
        self.draw()
    
    def on_release(self, event):
        self.pressed = False
        self.draw()
        if self.command:
            self.command()
    
    def animate_scale(self, target):
        steps = 5
        diff = (target - self.hover_scale) / steps
        
        def step(i):
            if i < steps:
                self.hover_scale += diff
                self.draw()
                self.after(20, lambda: step(i+1))
            else:
                self.hover_scale = target
                self.draw()
        step(0)

class StatusBar(tk.Frame):
    """Animated status bar with icons"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.status_var = tk.StringVar(value="Ready")
        self.icon_label = tk.Label(self, text="●", font=('Segoe UI', 12))
        self.icon_label.pack(side='left', padx=(10, 5))
        self.status_label = tk.Label(self, textvariable=self.status_var, 
                                     font=('Segoe UI', 9))
        self.status_label.pack(side='left', fill='x', expand=True, padx=(0, 10))
        self.timeout_id = None
    
    def set_status(self, text, status_type='info', timeout=3):
        colors = COLORS.get(get_windows_theme() or 'dark', COLORS['dark'])
        icons = {'info': '●', 'success': '✓', 'warning': '⚠', 'error': '✗'}
        
        self.status_var.set(text)
        self.icon_label.config(text=icons.get(status_type, '●'))
        
        if status_type == 'success':
            color = colors['success']
        elif status_type == 'warning':
            color = colors['warning']
        elif status_type == 'error':
            color = colors['error']
        else:
            color = colors['accent']
        
        self.icon_label.config(fg=color)
        
        if self.timeout_id:
            self.after_cancel(self.timeout_id)
        
        if timeout:
            self.timeout_id = self.after(timeout * 1000, 
                                         lambda: self.set_status("Ready", 'info', 0))

# ============================================================================
# MAIN APPLICATION
# ============================================================================
class MicaQRStudioApp:
    def __init__(self):
        # Create root window
        if _have_tkdnd:
            self.root = TkinterDnD.Tk()
        else:
            self.root = tk.Tk()
        
        self.root.title(f"{APP_TITLE} {APP_VERSION}")
        self.root.geometry(DEFAULT_SIZE)
        self.root.minsize(*MIN_SIZE)
        
        # Initialize state
        self.decode_queue = queue.Queue()
        self.camera_thread = None
        self.camera_running = threading.Event()
        self.camera_index = 0
        self.camera_capture = None
        self.history = []
        self.preview_image_ref = None
        self.animation_running = False
        
        # Settings
        self.theme_var = tk.StringVar(value=get_windows_theme() or 'dark')
        self.auto_copy_var = tk.BooleanVar(value=False)
        self.sound_var = tk.BooleanVar(value=True)
        
        # Build UI
        self.setup_styles()
        self.create_widgets()
        self.apply_theme() # Apply theme *after* widgets are created
        
        # Apply Mica effect (do this *after* theme is set)
        self.apply_mica_effect()
        
        # Register drag & drop
        if _have_tkdnd:
            self.register_drag_drop()
        
        # Start polling
        self.root.after(100, self.poll_decode_queue)
        self.root.after(500, self.refresh_camera_list)
        
        # Bind events
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.bind('<Configure>', self.on_resize)
        
        # Keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.open_images())
        self.root.bind('<Control-v>', lambda e: self.paste_from_clipboard())
        self.root.bind('<Control-g>', lambda e: self.open_qr_generator())
        self.root.bind('<Control-e>', lambda e: self.export_history())
        self.root.bind('<F5>', lambda e: self.refresh_camera_list())
        self.root.bind('<Escape>', lambda e: self.stop_camera() if self.camera_running.is_set() else None)
    
    def apply_mica_effect(self):
        """Apply Windows 11 Mica or Acrylic effect"""
        if not _have_win32mica or platform.system() != "Windows":
            return
        
        try:
            hwnd = int(self.root.winfo_id())
            mode = win32mica.MICAMODE.DARK if self.theme_var.get() == 'dark' else win32mica.MICAMODE.LIGHT
            
            if is_windows_11():
                win32mica.ApplyMica(hwnd, mode)
            else:
                # Fallback to Acrylic on Win 10
                win32mica.ApplyAcrylic(hwnd, Dark=True if mode == win32mica.MICAMODE.DARK else False)
        except Exception as e:
            print(f"Could not apply Mica/Acrylic effect: {e}")
    
    def setup_styles(self):
        """Setup ttk styles with modern look"""
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass
        
        # --- General Widget Styling ---
        self.style.configure('.', borderwidth=0, focuscolor='none', relief='flat')
        self.style.configure('TFrame', relief='flat')
        self.style.configure('TLabelframe', relief='flat', borderwidth=1, padding=(12, 8))
        self.style.configure('TLabelframe.Label', font=('Segoe UI', 10, 'bold'))

        # --- PanedWindow Sash ---
        self.style.configure('TPanedWindow.Sash', gripcount=0, relief='flat', borderwidth=1, sashthickness=8)

        # --- Standard Button (Subtle) ---
        self.style.configure('TButton', 
                             font=('Segoe UI', 10),
                             padding=(12, 6),
                             borderwidth=1,
                             relief='flat',
                             anchor='center')
        
        # --- Accent Button (Primary) ---
        self.style.configure('Accent.TButton', 
                             font=('Segoe UI', 10, 'bold'),
                             padding=(12, 6),
                             borderwidth=0,
                             relief='flat',
                             anchor='center')

        # --- Combobox ---
        self.style.configure('TCombobox', 
                             border=1, 
                             relief='flat', 
                             padding=(6, 5),
                             arrowsize=16)
        
        # --- Checkbutton ---
        self.style.configure('TCheckbutton', 
                             padding=(8, 5), 
                             font=('Segoe UI', 10))
        self.style.layout('TCheckbutton', [
            ('Checkbutton.padding', {'sticky': 'nswe', 'children': [
                ('Checkbutton.indicator', {'side': 'left', 'sticky': ''}),
                ('Checkbutton.focus', {'side': 'left', 'sticky': 'w', 'children': [
                    ('Checkbutton.label', {'sticky': 'nswe'})
                ]})
            ]})
        ])
    
    def apply_theme(self):
        """Apply color theme to all widgets"""
        theme = self.theme_var.get()
        if theme not in COLORS:
            theme = 'dark' # Default fallback
        colors = COLORS[theme]
        
        # Root window
        self.root.configure(bg=colors['bg'])
        
        # --- TTK Styles ---
        self.style.configure('.', 
                             background=colors['bg'], 
                             foreground=colors['text'])
        
        self.style.configure('TFrame', background=colors['bg'])
        self.style.configure('TLabel', background=colors['bg'], foreground=colors['text'])
        
        self.style.configure('TLabelframe', 
                             background=colors['bg'], 
                             foreground=colors['text'], 
                             bordercolor=colors['border'])
        self.style.configure('TLabelframe.Label', 
                             background=colors['bg'], 
                             foreground=colors['text_secondary']) # Subtler title

        self.style.configure('TPanedWindow.Sash', 
                             background=colors['bg'], 
                             bordercolor=colors['border'])
        self.style.map('TPanedWindow.Sash',
                       background=[('active', colors['accent']), ('hover', colors['surface_light'])])

        
        # Standard Button (Subtle)
        self.style.configure('TButton', 
                             background=colors['surface_light'], 
                             foreground=colors['text'],
                             bordercolor=colors['border'])
        self.style.map('TButton',
                       background=[('active', colors['surface']), 
                                   ('hover', colors['surface'])],
                       bordercolor=[('hover', colors['accent'])])
        
        # Accent Button (Primary)
        self.style.configure('Accent.TButton', 
                             background=colors['accent'], 
                             foreground='#ffffff')
        self.style.map('Accent.TButton',
                       background=[('active', colors['accent_hover']), 
                                   ('hover', colors['accent_hover'])])
        
        # Combobox
        self.style.configure('TCombobox', 
                             bordercolor=colors['border'],
                             fieldbackground=colors['surface'],
                             background=colors['surface'],
                             foreground=colors['text'])
        self.style.map('TCombobox',
                       fieldbackground=[('readonly', colors['surface'])],
                       selectbackground=[('readonly', 'transparent')],
                       selectforeground=[('readonly', colors['text'])],
                       bordercolor=[('focus', colors['accent']), ('hover', colors['accent'])],
                       arrowcolor=[('!disabled', colors['text_secondary'])])
        
        # Checkbutton
        self.style.configure('TCheckbutton', 
                             background=colors['bg'], 
                             foreground=colors['text'])
        self.style.map('TCheckbutton',
                       background=[('active', colors['bg'])],
                       indicatorcolor=[('selected', colors['accent']), ('!selected', colors['border'])],
                       foreground=[('active', colors['text'])])

        # --- Non-TTK Widgets ---
        text_widgets = [self.result_text, self.history_text]
        for widget in text_widgets:
            widget.configure(bg=colors['surface'], fg=colors['text'],
                             insertbackground=colors['text'],
                             selectbackground=colors['accent'],
                             selectforeground='white',
                             relief='flat',
                             highlightthickness=1,  # Use highlight for border
                             highlightbackground=colors['border'],
                             highlightcolor=colors['accent']) # On focus
        
        # Preview Canvas
        self.preview_canvas.configure(bg=colors['surface_light'],
                                     highlightthickness=1,
                                     highlightbackground=colors['border'])
        
        # Status Bar
        self.status_bar.configure(bg=colors['surface_light'])
        self.status_bar.icon_label.configure(bg=colors['surface_light'], fg=colors['accent'])
        self.status_bar.status_label.configure(bg=colors['surface_light'], fg=colors['text_secondary'])
        
        # Update placeholder
        self.show_preview_placeholder()
        
        # Reapply Mica with new theme
        self.apply_mica_effect()
    
    def create_widgets(self):
        """Create all UI widgets"""
        
        # ===== MAIN CONTAINER =====
        # Increased padding for more breathing room
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # ===== TOP TOOLBAR =====
        self.toolbar = ttk.Frame(self.main_container)
        self.toolbar.pack(fill='x', pady=(0, 16))
        
        btn_frame_left = ttk.Frame(self.toolbar)
        btn_frame_left.pack(side='left')
        
        # Apply TButton style
        ttk.Button(btn_frame_left, text="📂 Open Image", 
                  command=self.open_images, style='TButton').pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame_left, text="📁 Batch Folder", 
                  command=self.batch_folder, style='TButton').pack(side='left', padx=4)
        ttk.Button(btn_frame_left, text="📋 Paste", 
                  command=self.paste_from_clipboard, style='TButton').pack(side='left', padx=4)
        
        # Apply Accent.TButton style for primary action
        ttk.Button(btn_frame_left, text="✨ Generate QR", 
                  command=self.open_qr_generator, style='Accent.TButton').pack(side='left', padx=12)
        
        btn_frame_right = ttk.Frame(self.toolbar)
        btn_frame_right.pack(side='right')
        
        ttk.Button(btn_frame_right, text="💾 Export", 
                  command=self.export_history, style='TButton').pack(side='left', padx=4)
        ttk.Button(btn_frame_right, text="🗑️ Clear", 
                  command=self.clear_history, style='TButton').pack(side='left', padx=(4, 0))
        
        # ===== CAMERA CONTROLS =====
        self.camera_frame = ttk.LabelFrame(self.main_container, text="📷 Camera", padding=(12, 10))
        self.camera_frame.pack(fill='x', pady=(0, 16))
        
        cam_inner = ttk.Frame(self.camera_frame)
        cam_inner.pack(fill='x')
        
        ttk.Label(cam_inner, text="Device:").pack(side='left', padx=(0, 6), pady=2)
        self.camera_combo = ttk.Combobox(cam_inner, state='readonly', width=30)
        self.camera_combo.pack(side='left', padx=6, fill='x', expand=True)
        self.camera_combo.bind('<<ComboboxSelected>>', self.on_camera_selected)
        
        ttk.Button(cam_inner, text="🔄 Refresh", 
                  command=self.refresh_camera_list, style='TButton').pack(side='left', padx=6)
        
        # Primary action
        self.camera_btn = ttk.Button(cam_inner, text="▶ Start Camera", 
                                     command=self.toggle_camera, style='Accent.TButton')
        self.camera_btn.pack(side='left', padx=(6, 0))
        
        # ===== CONTENT AREA =====
        # Use ttk.PanedWindow to allow styling of the sash
        self.content_paned = ttk.PanedWindow(self.main_container, orient='horizontal')
        self.content_paned.pack(fill='both', expand=True)
        
        # LEFT: Preview
        # Use padding=0 on frame, add padding to canvas
        preview_frame = ttk.LabelFrame(self.content_paned, text="🖼️ Preview", padding=(10, 5))
        self.preview_canvas = tk.Canvas(preview_frame,
                                       highlightthickness=0, width=500, height=400)
        self.preview_canvas.pack(fill='both', expand=True, padx=1, pady=1)
        self.content_paned.add(preview_frame, weight=3) # Use weights for better resize
        
        # Show placeholder
        self.show_preview_placeholder()
        
        # MIDDLE: Results & Controls
        middle_frame = ttk.Frame(self.content_paned)
        
        results_frame = ttk.LabelFrame(middle_frame, text="📝 Decoded Results", padding=(10, 5))
        results_frame.pack(fill='both', expand=True, pady=(0, 12))
        
        self.result_text = ScrolledText(results_frame, height=15, wrap='word',
                                       font=('Consolas', 10),
                                       relief='flat', highlightthickness=1)
        self.result_text.pack(fill='both', expand=True, padx=1, pady=1)
        
        result_btn_frame = ttk.Frame(results_frame)
        result_btn_frame.pack(fill='x', pady=(12, 0))
        
        ttk.Button(result_btn_frame, text="📋 Copy", 
                  command=self.copy_result, style='TButton').pack(side='left', padx=(0, 4))
        # Accent button for primary result action
        ttk.Button(result_btn_frame, text="🌐 Open URL", 
                  command=self.open_url, style='Accent.TButton').pack(side='left', padx=4)
        ttk.Button(result_btn_frame, text="🔍 Search", 
                  command=self.search_result, style='TButton').pack(side='left', padx=4)
        
        self.content_paned.add(middle_frame, weight=2)
        
        # RIGHT: History
        history_frame = ttk.LabelFrame(self.content_paned, text="📜 History", padding=(10, 5))
        
        self.history_text = ScrolledText(history_frame, height=20, width=40, wrap='word',
                                        font=('Segoe UI', 9),
                                        relief='flat', highlightthickness=1)
        self.history_text.pack(fill='both', expand=True, pady=(0, 12), padx=1)
        self.history_text.configure(state='disabled')
        
        hist_btn_frame = ttk.Frame(history_frame)
        hist_btn_frame.pack(fill='x')
        
        ttk.Button(hist_btn_frame, text="📂 Open Source", 
                  command=self.open_source, style='TButton').pack(side='left', padx=(0, 4))
        ttk.Button(hist_btn_frame, text="🗑️ Delete", 
                  command=self.delete_history_item, style='TButton').pack(side='left', padx=4)
        
        self.content_paned.add(history_frame, weight=2)
        
        # ===== BOTTOM OPTIONS =====
        options_frame = ttk.Frame(self.main_container)
        options_frame.pack(fill='x', pady=(16, 0))
        
        ttk.Checkbutton(options_frame, text="Auto-copy results", 
                       variable=self.auto_copy_var).pack(side='left', padx=(0, 8))
        ttk.Checkbutton(options_frame, text="Sound effects", 
                       variable=self.sound_var).pack(side='left', padx=8)
        
        ttk.Label(options_frame, text="Theme:").pack(side='left', padx=(16, 6))
        theme_combo = ttk.Combobox(options_frame, textvariable=self.theme_var,
                                  values=['light', 'dark'], state='readonly', width=10)
        theme_combo.pack(side='left', padx=6)
        theme_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_theme())
        
        # ===== STATUS BAR =====
        self.status_bar = StatusBar(self.main_container)
        self.status_bar.pack(fill='x', pady=(16, 0))
    
    def show_preview_placeholder(self):
        """Show modern placeholder in preview canvas"""
        self.preview_canvas.delete('all')
        
        try:
            colors = COLORS[self.theme_var.get()]
            w = self.preview_canvas.winfo_width() or 500
            h = self.preview_canvas.winfo_height() or 400
        except:
            return # Fails if widgets aren't drawn yet
            
        self.preview_canvas.configure(bg=colors['surface_light'])
        
        # Big icon
        self.preview_canvas.create_text(w/2, h/2 - 20, 
                                       text="🖼️",
                                       fill=colors['text_secondary'], 
                                       font=('Segoe UI', 60))
        # Help text
        self.preview_canvas.create_text(w/2, h/2 + 60, 
                                       text="Drag & drop images here\nor start camera",
                                       fill=colors['text_secondary'], 
                                       font=('Segoe UI', 14), justify='center')
    
    def register_drag_drop(self):
        """Register drag & drop handlers"""
        try:
            self.preview_canvas.drop_target_register(DND_FILES)
            self.preview_canvas.dnd_bind('<<Drop>>', self.on_drop)
        except:
            pass
    
    def on_drop(self, event):
        """Handle dropped files"""
        files = self.root.tk.splitlist(event.data)
        valid_files = []
        
        for f in files:
            f = f.strip('{}')
            if os.path.isfile(f):
                valid_files.append(f)
        
        if valid_files:
            for f in valid_files:
                self.decode_image(f, 'file')
            self.status_bar.set_status(f"Processing {len(valid_files)} file(s)", 'info')
    
    # ===== FILE OPERATIONS =====
    def open_images(self):
        """Open image file(s) for decoding"""
        files = filedialog.askopenfilenames(
            title="Select images to decode",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp"),
                ("All files", "*.*")
            ]
        )
        if files:
            for f in files:
                self.decode_image(f, 'file')
            self.status_bar.set_status(f"Processing {len(files)} image(s)", 'info')
    
    def batch_folder(self):
        """Batch process all images in a folder"""
        folder = filedialog.askdirectory(title="Select folder to scan")
        if not folder:
            return
        
        extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.tiff', '.webp')
        files = []
        
        for root, dirs, filenames in os.walk(folder):
            for filename in filenames:
                if filename.lower().endswith(extensions):
                    files.append(os.path.join(root, filename))
        
        if files:
            for f in files:
                self.decode_image(f, 'file')
            self.status_bar.set_status(f"Processing {len(files)} images from folder", 'info')
        else:
            messagebox.showinfo("No Images", "No supported image files found in folder")
    
    def paste_from_clipboard(self):
        """Paste and decode image from clipboard"""
        try:
            img = ImageGrab.grabclipboard()
            if isinstance(img, Image.Image):
                self.decode_image(img, 'clipboard')
                self.status_bar.set_status("Processing clipboard image", 'info')
            else:
                messagebox.showinfo("No Image", "No image found in clipboard")
        except Exception as e:
            self.status_bar.set_status(f"Clipboard error: {e}", 'error')
    
    # ===== DECODING =====
    def decode_image(self, source, source_type='file'):
        """Decode QR/barcode from image source"""
        def worker():
            try:
                # Load image
                if isinstance(source, Image.Image):
                    img = source
                    filepath = None
                elif isinstance(source, str):
                    img = Image.open(source)
                    filepath = source
                else:
                    return
                
                # Decode
                results = []
                if zbar_decode:
                    try:
                        decoded = zbar_decode(img)
                        results.extend(decoded)
                    except:
                        # Try grayscale
                        try:
                            decoded = zbar_decode(img.convert('L'))
                            results.extend(decoded)
                        except:
                            pass
                
                # Process results
                if results:
                    for obj in results:
                        data = obj.data.decode('utf-8', errors='replace')
                        record = {
                            'data': data,
                            'type': obj.type,
                            'source': source_type,
                            'file': filepath,
                            'timestamp': datetime.datetime.now().isoformat()
                        }
                        self.decode_queue.put(('result', record, img))
                else:
                    record = {
                        'data': None,
                        'type': None,
                        'source': source_type,
                        'file': filepath,
                        'timestamp': datetime.datetime.now().isoformat(),
                        'note': 'No QR/barcode detected'
                    }
                    self.decode_queue.put(('no_result', record, img))
                
            except Exception as e:
                self.decode_queue.put(('error', str(e), None))
        
        threading.Thread(target=worker, daemon=True).start()
    
    def poll_decode_queue(self):
        """Poll the decode queue for results"""
        try:
            while True:
                msg_type, data, img = self.decode_queue.get_nowait()
                
                if msg_type == 'result':
                    self.add_result(data, img)
                elif msg_type == 'no_result':
                    self.add_no_result(data, img)
                elif msg_type == 'error':
                    self.status_bar.set_status(f"Error: {data}", 'error')
                
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.poll_decode_queue)
    
    def add_result(self, record, img):
        """Add successful decode result"""
        # Add to history
        self.history.insert(0, record)
        if len(self.history) > HISTORY_LIMIT:
            self.history.pop()
        
        # Update result text
        self.result_text.configure(state='normal')
        self.result_text.delete('1.0', 'end')
        
        header = f"⏱️  {record['timestamp']}\n"
        header += f"📌 Type: {record['type']}\n"
        header += f"📂 Source: {record['source']}\n"
        header += "-" * 50 + "\n\n"
        
        self.result_text.insert('1.0', header + record['data'])
        self.result_text.configure(state='disabled')
        
        # Update history list
        self.update_history_display()
        
        # Update preview with animation
        if img:
            self.animate_preview(img)
        
        # Auto-copy
        if self.auto_copy_var.get():
            safe_clipboard_copy(record['data'])
            self.status_bar.set_status(f"✓ Decoded and copied: {record['type']}", 'success')
        else:
            self.status_bar.set_status(f"✓ Decoded: {record['type']}", 'success')
        
        # Play sound
        if self.sound_var.get():
            self.play_success_sound()
    
    def add_no_result(self, record, img):
        """Add no-result record"""
        self.history.insert(0, record)
        if len(self.history) > HISTORY_LIMIT:
            self.history.pop()
        
        self.result_text.configure(state='normal')
        self.result_text.delete('1.0', 'end')
        self.result_text.insert('1.0', f"⚠️ {record['note']}\n\n{record['timestamp']}")
        self.result_text.configure(state='disabled')
        
        self.update_history_display()
        
        if img:
            self.animate_preview(img)
        
        self.status_bar.set_status("No QR/barcode detected", 'warning')
    
    def update_history_display(self):
        """Update history text widget"""
        self.history_text.configure(state='normal')
        self.history_text.delete('1.0', 'end')
        
        for i, record in enumerate(self.history[:50]):  # Show last 50
            if record.get('data'):
                data_preview = record['data'][:60]
                if len(record['data']) > 60:
                    data_preview += "..."
                
                entry = f"[{i+1}] {record['type']} - {data_preview}\n"
                entry += f"    📅 {record['timestamp'][:19]}\n\n"
            else:
                entry = f"[{i+1}] ❌ No detection\n"
                entry += f"    📅 {record['timestamp'][:19]}\n\n"
            
            self.history_text.insert('end', entry)
        
        self.history_text.configure(state='disabled')
    
    def animate_preview(self, img):
        """Animate preview image with fade-in effect"""
        if self.animation_running:
            return
        
        self.animation_running = True
        colors = COLORS[self.theme_var.get()]
        
        # Resize image to fit canvas
        canvas_width = self.preview_canvas.winfo_width() or 500
        canvas_height = self.preview_canvas.winfo_height() or 400
        
        # Calculate scaled size maintaining aspect ratio
        img_ratio = img.width / img.height
        canvas_ratio = canvas_width / canvas_height
        
        if img_ratio > canvas_ratio:
            new_width = canvas_width - 40
            new_height = int(new_width / img_ratio)
        else:
            new_height = canvas_height - 40
            new_width = int(new_height * img_ratio)
        
        resized = img.resize((new_width, new_height), Image.LANCZOS)
        
        # Fade-in animation
        def fade_step(alpha):
            if alpha <= 1.0:
                # Create semi-transparent image
                temp_img = resized.copy()
                if temp_img.mode != 'RGBA':
                    temp_img = temp_img.convert('RGBA')
                
                # Apply alpha
                temp_img.putalpha(int(255 * alpha))
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(temp_img)
                
                # Update canvas (draw background first for smooth blend)
                self.preview_canvas.delete('all')
                self.preview_canvas.create_rectangle(0, 0, canvas_width, canvas_height,
                                                    fill=colors['surface_light'], outline='')
                x = canvas_width / 2
                y = canvas_height / 2
                self.preview_canvas.create_image(x, y, image=photo, anchor='center')
                
                # Store reference
                self.preview_image_ref = photo
                
                # Next step
                self.root.after(30, lambda: fade_step(alpha + 0.1))
            else:
                self.animation_running = False
        
        fade_step(0.0)
    
    # ===== CAMERA OPERATIONS =====
    def refresh_camera_list(self):
        """Refresh available cameras"""
        if not cv2:
            self.camera_combo['values'] = ['(OpenCV not available)']
            self.camera_combo.set('(OpenCV not available)')
            return
        
        cameras = []
        for i in range(5):
            try:
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    ret, _ = cap.read()
                    if ret:
                        cameras.append(f"Camera {i}")
                    cap.release()
            except:
                pass
        
        if cameras:
            self.camera_combo['values'] = cameras
            self.camera_combo.current(0)
            self.camera_index = 0
        else:
            self.camera_combo['values'] = ['(No cameras found)']
            self.camera_combo.set('(No cameras found)')
    
    def on_camera_selected(self, event):
        """Handle camera selection change"""
        selection = self.camera_combo.get()
        if selection.startswith('Camera'):
            try:
                self.camera_index = int(selection.split()[1])
                if self.camera_running.is_set():
                    self.stop_camera()
                    self.root.after(500, self.start_camera)
            except:
                pass
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if self.camera_running.is_set():
            self.stop_camera()
        else:
            self.start_camera()
    
    def start_camera(self):
        """Start camera capture"""
        if not cv2:
            messagebox.showerror("OpenCV Required", 
                               "OpenCV is required for camera features.\n\nInstall with: pip install opencv-python")
            return
        
        if self.camera_running.is_set():
            return
        
        self.camera_running.set()
        self.camera_thread = threading.Thread(target=self.camera_loop, daemon=True)
        self.camera_thread.start()
        
        self.camera_btn.configure(text="⏸️ Stop Camera")
        self.status_bar.set_status("Camera started", 'success')
    
    def stop_camera(self):
        """Stop camera capture"""
        self.camera_running.clear()
        self.camera_btn.configure(text="▶️ Start Camera")
        self.status_bar.set_status("Camera stopped", 'info')
    
    def camera_loop(self):
        """Camera capture loop"""
        try:
            cap = cv2.VideoCapture(self.camera_index)
            if not cap.isOpened():
                self.root.after(0, lambda: self.status_bar.set_status(f"Failed to open camera {self.camera_index}", 'error'))
                self.camera_running.clear()
                return
            
            last_decode_time = {}
            frame_count = 0
            
            while self.camera_running.is_set():
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.05)
                    continue
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb_frame)
                
                # Update preview every frame
                self.root.after(0, lambda img=pil_img: self.update_camera_preview(img))
                
                # Decode every 10 frames to reduce CPU usage
                frame_count += 1
                if frame_count % 10 == 0 and zbar_decode:
                    try:
                        decoded = zbar_decode(pil_img)
                        
                        for obj in decoded:
                            data = obj.data.decode('utf-8', errors='replace')
                            now = time.time()
                            
                            # Deduplicate (don't process same code within 3 seconds)
                            if data in last_decode_time and now - last_decode_time[data] < 3:
                                continue
                            
                            last_decode_time[data] = now
                            
                            record = {
                                'data': data,
                                'type': obj.type,
                                'source': 'camera',
                                'file': None,
                                'timestamp': datetime.datetime.now().isoformat()
                            }
                            
                            self.decode_queue.put(('result', record, pil_img.copy()))
                    except:
                        pass
                
                time.sleep(0.03)  # ~30 FPS
            
            cap.release()
            
        except Exception as e:
            self.root.after(0, lambda: self.status_bar.set_status(f"Camera error: {e}", 'error'))
        finally:
            self.camera_running.clear()
            self.root.after(0, lambda: self.camera_btn.configure(text="▶️ Start Camera"))
    
    def update_camera_preview(self, img):
        """Update preview with camera frame"""
        if not self.animation_running and self.preview_canvas.winfo_exists():
            canvas_width = self.preview_canvas.winfo_width() or 500
            canvas_height = self.preview_canvas.winfo_height() or 400
            
            # Resize to fit
            img_ratio = img.width / img.height
            canvas_ratio = canvas_width / canvas_height
            
            if img_ratio > canvas_ratio:
                new_width = canvas_width - 20
                new_height = int(new_width / img_ratio)
            else:
                new_height = canvas_height - 20
                new_width = int(new_height * img_ratio)
            
            resized = img.resize((new_width, new_height), Image.LANCZOS)
            photo = ImageTk.PhotoImage(resized)
            
            self.preview_canvas.delete('all')
            self.preview_canvas.create_image(canvas_width/2, canvas_height/2, 
                                            image=photo, anchor='center')
            self.preview_image_ref = photo
    
    # ===== QR GENERATION =====
    def open_qr_generator(self):
        """Open QR code generator dialog"""
        if not qrcode:
            messagebox.showerror("QRCode Required", 
                               "qrcode library required.\n\nInstall with: pip install qrcode[pil]")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("QR Code Generator")
        dialog.geometry("600x700")
        dialog.transient(self.root)
        dialog.grab_set()
        
        colors = COLORS[self.theme_var.get()]
        dialog.configure(bg=colors['bg'])
        
        # Input frame
        input_frame = ttk.LabelFrame(dialog, text="Content", padding=(12, 10))
        input_frame.pack(fill='both', expand=True, padx=12, pady=12)
        
        ttk.Label(input_frame, text="Enter text or URL:").pack(anchor='w', pady=(0, 6))
        
        text_widget = ScrolledText(input_frame, height=8, font=('Segoe UI', 10),
                                   relief='flat', highlightthickness=1)
        text_widget.pack(fill='both', expand=True, pady=(0, 10), padx=1)
        text_widget.configure(bg=colors['surface'], fg=colors['text'],
                             insertbackground=colors['text'],
                             selectbackground=colors['accent'],
                             selectforeground='white',
                             highlightbackground=colors['border'],
                             highlightcolor=colors['accent'])
        
        # Options
        options_frame = ttk.Frame(input_frame)
        options_frame.pack(fill='x', pady=8)
        
        ttk.Label(options_frame, text="Size (px):").pack(side='left')
        size_var = tk.IntVar(value=512)
        # Style the tk.Spinbox
        size_spin = tk.Spinbox(options_frame, from_=128, to=2048, increment=64, 
                              textvariable=size_var, width=10,
                              font=('Segoe UI', 10),
                              bg=colors['surface'], fg=colors['text'],
                              relief='flat', borderwidth=0, highlightthickness=1,
                              highlightbackground=colors['border'],
                              highlightcolor=colors['accent'],
                              buttonbackground=colors['surface_light'])
        size_spin.pack(side='left', padx=(6, 16))
        
        ttk.Label(options_frame, text="Error Correction:").pack(side='left', padx=(0, 6))
        ec_var = tk.StringVar(value='M')
        ec_combo = ttk.Combobox(options_frame, textvariable=ec_var, 
                               values=['L', 'M', 'Q', 'H'], state='readonly', width=8)
        ec_combo.pack(side='left')
        
        # Preview
        preview_frame = ttk.LabelFrame(dialog, text="Preview", padding=(12, 10))
        preview_frame.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        preview_canvas = tk.Canvas(preview_frame, width=400, height=400, 
                                  highlightthickness=1)
        preview_canvas.pack(padx=1, pady=1)
        preview_canvas.configure(bg=colors['surface'],
                                 highlightbackground=colors['border'])
        
        preview_img_ref = [None]
        
        def generate_qr():
            content = text_widget.get('1.0', 'end').strip()
            if not content:
                preview_canvas.delete('all')
                preview_canvas.create_text(200, 200, text="Start typing...", 
                                           fill=colors['text_secondary'], 
                                           font=('Segoe UI', 14))
                return None
            
            try:
                ec_map = {'L': qrcode.constants.ERROR_CORRECT_L,
                         'M': qrcode.constants.ERROR_CORRECT_M,
                         'Q': qrcode.constants.ERROR_CORRECT_Q,
                         'H': qrcode.constants.ERROR_CORRECT_H}
                
                qr = qrcode.QRCode(
                    version=1,
                    error_correction=ec_map.get(ec_var.get(), qrcode.constants.ERROR_CORRECT_M),
                    box_size=10,
                    border=4
                )
                qr.add_data(content)
                qr.make(fit=True)
                
                img = qr.make_image(fill_color='black', back_color='white')
                img = img.convert('RGB')
                
                # Show preview
                preview_size = 380
                preview = img.resize((preview_size, preview_size), Image.LANCZOS)
                
                photo = ImageTk.PhotoImage(preview)
                preview_canvas.delete('all')
                preview_canvas.create_image(200, 200, image=photo)
                preview_img_ref[0] = photo
                
                # Resize for saving
                save_img = img.resize((size_var.get(), size_var.get()), Image.LANCZOS)
                return save_img
            except Exception as e:
                messagebox.showerror("Generation Error", f"Failed to generate QR: {e}", parent=dialog)
                return None
        
        def save_qr():
            img = generate_qr()
            if img:
                filepath = filedialog.asksaveasfilename(
                    defaultextension='.png',
                    filetypes=[('PNG', '*.png'), ('JPEG', '*.jpg'), ('All files', '*.*')]
                )
                if filepath:
                    img.save(filepath)
                    self.status_bar.set_status(f"QR code saved: {filepath}", 'success')
        
        def copy_qr():
            img = generate_qr()
            if img:
                # Try to copy image to clipboard (Windows)
                try:
                    if platform.system() == 'Windows':
                        output = BytesIO()
                        img.convert('RGB').save(output, 'BMP')
                        data = output.getvalue()[14:]
                        output.close()
                        
                        import win32clipboard
                        win32clipboard.OpenClipboard()
                        win32clipboard.EmptyClipboard()
                        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
                        win32clipboard.CloseClipboard()
                        
                        self.status_bar.set_status("QR code copied to clipboard", 'success')
                    else:
                        raise NotImplementedError("Clipboard copy not supported on this OS")
                except Exception:
                    # Fallback to saving a temp file and copying path
                    temp_path = os.path.join(os.getcwd(), 'qr_temp.png')
                    img.save(temp_path)
                    safe_clipboard_copy(temp_path)
                    self.status_bar.set_status(f"QR path copied: {temp_path}", 'success')
        
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill='x', padx=12, pady=(0, 12))
        
        ttk.Button(btn_frame, text="🔄 Generate", command=generate_qr, style='Accent.TButton').pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="💾 Save", command=save_qr, style='TButton').pack(side='left', padx=4)
        ttk.Button(btn_frame, text="📋 Copy", command=copy_qr, style='TButton').pack(side='left', padx=4)
        ttk.Button(btn_frame, text="Close", command=dialog.destroy, style='TButton').pack(side='right', padx=(4,0))
        
        # Auto-generate on text change
        text_widget.bind('<KeyRelease>', lambda e: generate_qr())
        generate_qr() # Initial placeholder
    
    # ===== RESULT OPERATIONS =====
    def copy_result(self):
        """Copy result text to clipboard"""
        text = self.result_text.get('1.0', 'end').strip()
        if text:
            if safe_clipboard_copy(text):
                self.status_bar.set_status("Copied to clipboard", 'success')
            else:
                self.status_bar.set_status("Failed to copy", 'error')
    
    def open_url(self):
        """Open URL from result"""
        text = self.result_text.get('1.0', 'end')
        
        import re
        urls = re.findall(r'https?://[^\s]+', text)
        
        if urls:
            webbrowser.open(urls[0])
            self.status_bar.set_status(f"Opened: {urls[0]}", 'success')
        else:
            self.status_bar.set_status("No URL found", 'warning')
    
    def search_result(self):
        """Search result text online"""
        text = self.result_text.get('1.0', 'end').strip()
        if text:
            lines = text.split('\n')
            # Get the actual data (skip headers)
            data = '\n'.join(lines[4:]) if len(lines) > 4 else text
            search_url = f"https://www.google.com/search?q={data[:100]}"
            webbrowser.open(search_url)
            self.status_bar.set_status("Searching online", 'info')
    
    def open_source(self):
        """Open source file of selected history item"""
        # This is a simplified version - you'd need to track selection
        if self.history:
            record = self.history[0] # Just opens the most recent
            if record.get('file') and os.path.exists(record['file']):
                try:
                    if platform.system() == 'Windows':
                        os.startfile(record['file'])
                    elif platform.system() == 'Darwin':
                        subprocess.call(['open', record['file']])
                    else:
                        subprocess.call(['xdg-open', record['file']])
                    self.status_bar.set_status("Opened source file", 'success')
                except:
                    self.status_bar.set_status("Failed to open file", 'error')
    
    def delete_history_item(self):
        """Delete selected history item"""
        if self.history and messagebox.askyesno("Delete", "Delete most recent history item?"):
            self.history.pop(0)
            self.update_history_display()
            self.status_bar.set_status("History item deleted", 'info')
    
    # ===== HISTORY OPERATIONS =====
    def export_history(self):
        """Export history to file"""
        if not self.history:
            messagebox.showinfo("Export", "No history to export")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension='.csv',
            filetypes=[('CSV', '*.csv'), ('JSON', '*.json'), ('Text', '*.txt')]
        )
        
        if not filepath:
            return
        
        try:
            if filepath.endswith('.json'):
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(self.history, f, indent=2)
            elif filepath.endswith('.csv'):
                with open(filepath, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Timestamp', 'Type', 'Source', 'Data', 'File'])
                    for record in self.history:
                        writer.writerow([
                            record.get('timestamp', ''),
                            record.get('type', ''),
                            record.get('source', ''),
                            record.get('data', record.get('note', '')),
                            record.get('file', '')
                        ])
            else:
                with open(filepath, 'w', encoding='utf-8') as f:
                    for record in self.history:
                        f.write(f"{'='*60}\n")
                        f.write(f"Timestamp: {record.get('timestamp')}\n")
                        f.write(f"Type: {record.get('type')}\n")
                        f.write(f"Source: {record.get('source')}\n")
                        f.write(f"Data: {record.get('data', record.get('note', ''))}\n")
                        f.write(f"\n")
            
            self.status_bar.set_status(f"Exported to {filepath}", 'success')
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export: {e}")
    
    def clear_history(self):
        """Clear all history"""
        if self.history and messagebox.askyesno("Clear History", 
                                                "Clear all history?\n\nThis cannot be undone."):
            self.history.clear()
            self.update_history_display()
            self.result_text.configure(state='normal')
            self.result_text.delete('1.0', 'end')
            self.result_text.configure(state='disabled')
            self.status_bar.set_status("History cleared", 'success')
    
    # ===== MISC =====
    def play_success_sound(self):
        """Play success sound (Windows only)"""
        if platform.system() == 'Windows':
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_OK)
            except:
                pass
    
    def on_resize(self, event):
        """Handle window resize"""
        if event.widget == self.root:
            # Redraw preview if needed
            if not self.camera_running.is_set() and not self.preview_image_ref:
                self.root.after(100, self.show_preview_placeholder)
    
    def on_close(self):
        """Handle window close"""
        if self.camera_running.is_set():
            self.stop_camera()
            time.sleep(0.2)
        
        self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.status_bar.set_status("Ready - Drop images or start camera", 'success')
        self.root.mainloop()

# ============================================================================
# ENTRY POINT
# ============================================================================
def main():
    """Main entry point with dependency checks"""
    print(f"\n{'='*60}")
    print(f"  {APP_TITLE} {APP_VERSION}")
    print(f"{'='*60}\n")
    
    # Check critical dependencies
    if not zbar_decode:
        print("⚠️  Warning: pyzbar not available")
        print("   Decoding features will be limited")
        print("   Install: pip install pyzbar")
        print("   Note: pyzbar also requires native zbar library\n")
    
    if not cv2:
        print("⚠️  Warning: OpenCV not available")
        print("   Camera features will be disabled")
        print("   Install: pip install opencv-python\n")
    
    if not qrcode:
        print("⚠️  Warning: qrcode not available")
        print("   QR generation will be disabled")
        print("   Install: pip install qrcode[pil]\n")
    
    if not _have_win32mica:
        print("ℹ️  Info: win32mica not available")
        print("   Running without Mica effects")
        print("   Install: pip install win32mica\n")
    
    if not _have_tkdnd:
        print("ℹ️  Info: tkinterdnd2 not available")
        print("   Drag & drop will be disabled")
        print("   Install: pip install tkinterdnd2\n")
    
    print("✨ Starting application...\n")
    
    try:
        app = MicaQRStudioApp()
        app.run()
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        traceback.print_exc()
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()