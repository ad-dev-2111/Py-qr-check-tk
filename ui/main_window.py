"""
Main Application Window
The main GUI window and application logic
"""
import os
import platform
import time
import queue
import csv
import json
import re
import webbrowser
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    from PIL import Image, ImageTk, ImageGrab
except ImportError:
    Image = ImageTk = ImageGrab = None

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

from config.constants import *
from utils.helpers import is_windows_11, get_windows_theme, safe_clipboard_copy
from ui.widgets import StatusBar
from core.camera import CameraManager
from core.decoder import ImageDecoder
from core.qr_generator import QRGenerator
from core.wifi_handler import WiFiHandler


class MicaQRStudioApp:
    """Main application class"""
    
    def __init__(self):
        # Create root window
        if _have_tkdnd:
            self.root = TkinterDnD.Tk()
        else:
            self.root = tk.Tk()
        
        self.root.title(f"{APP_TITLE} {APP_VERSION}")
        self.root.geometry(DEFAULT_SIZE)
        self.root.minsize(*MIN_SIZE)
        
        # Settings (must be defined before CameraManager)
        self.theme_var = tk.StringVar(value=get_windows_theme() or 'dark')
        self.auto_copy_var = tk.BooleanVar(value=False)
        self.sound_var = tk.BooleanVar(value=True)
        self.auto_wifi_var = tk.BooleanVar(value=True)  # Auto-connect to WiFi networks
        self.auto_brightness_var = tk.BooleanVar(value=True)  # Auto-brightness enhancement
        
        # Initialize state
        self.decode_queue = queue.Queue()
        self.camera_manager = CameraManager(auto_brightness_var=self.auto_brightness_var)
        self.image_decoder = ImageDecoder(self.decode_queue, auto_brightness_var=self.auto_brightness_var)
        self.history = []
        self.preview_image_ref = None
        self.animation_running = False
        
        # Build UI
        self.setup_styles()
        self.create_widgets()
        self.apply_theme()
        
        # Apply Mica effect after UI is built
        self.root.after(100, self.apply_mica_effect)
        
        # Setup camera
        self.camera_manager.set_decode_queue(self.decode_queue)
        self.camera_manager.set_frame_callback(self.update_camera_preview)
        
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
        self.root.bind('<Escape>', lambda e: self.stop_camera() if self.camera_manager.is_running() else None)
    
    def apply_mica_effect(self):
        """Apply Windows 11 Mica or Acrylic backdrop effect with proper theme support"""
        if not _have_win32mica or platform.system() != "Windows":
            return
        
        try:
            # Get window handle
            hwnd = int(self.root.winfo_id())
            
            # Get current theme - use instance variable if initialized, otherwise get from system
            if hasattr(self, 'theme_var'):
                theme = self.theme_var.get()
            else:
                theme = get_windows_theme() or 'dark'
            
            is_dark = (theme == 'dark')
            
            # Try different win32mica API versions with better error handling
            try:
                # Method 1: Try newer API with MicaTheme enum
                if hasattr(win32mica, 'ApplyMica') and hasattr(win32mica, 'MicaTheme'):
                    if is_dark:
                        win32mica.ApplyMica(hwnd, ColorMode=win32mica.MicaTheme.DARK)
                    else:
                        win32mica.ApplyMica(hwnd, ColorMode=win32mica.MicaTheme.LIGHT)
                    self.root.attributes('-alpha', 0.98)
                    return
            except Exception:
                pass
            
            try:
                # Method 2: Try older API with MICAMODE
                if hasattr(win32mica, 'ApplyMica') and hasattr(win32mica, 'MICAMODE'):
                    mode = win32mica.MICAMODE.DARK if is_dark else win32mica.MICAMODE.LIGHT
                    win32mica.ApplyMica(hwnd, mode)
                    self.root.attributes('-alpha', 0.98)
                    return
            except Exception:
                pass
            
            try:
                # Method 3: Try simple ApplyMica call
                if hasattr(win32mica, 'ApplyMica'):
                    win32mica.ApplyMica(hwnd)
                    self.root.attributes('-alpha', 0.97)
                    return
            except Exception:
                pass
            
            try:
                # Method 4: Fallback to Acrylic effect
                if hasattr(win32mica, 'ApplyAcrylic'):
                    win32mica.ApplyAcrylic(hwnd)
                    self.root.attributes('-alpha', 0.95)
                    return
            except Exception:
                pass
                
        except Exception as e:
            # Silent fail - don't interrupt user experience
            pass
    
    def setup_styles(self):
        """Setup ttk styles with comprehensive Windows 11 Fluent Design"""
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except:
            pass
        
        # Get current theme colors
        theme = self.theme_var.get()
        colors = COLORS[theme]
        
        # ===== BUTTONS =====
        # Modern Windows 11 accent button
        self.style.configure('Accent.TButton',
                            padding=(SPACING['lg'], SPACING['sm']),
                            relief='flat',
                            borderwidth=0,
                            background=colors['accent'],
                            foreground='#ffffff',
                            font=FONTS['body_strong'])
        
        self.style.map('Accent.TButton',
                      background=[('active', colors['accent_hover']),
                                 ('pressed', colors['accent_pressed']),
                                 ('disabled', colors['accent_disabled'])],
                      foreground=[('disabled', colors['text_disabled'])])
        
        # Subtle button style (for secondary actions)
        self.style.configure('Subtle.TButton',
                            padding=(SPACING['lg'], SPACING['sm']),
                            relief='flat',
                            borderwidth=0,
                            background=colors['surface_elevated'],
                            foreground=colors['text'],
                            font=FONTS['body'])
        
        self.style.map('Subtle.TButton',
                      background=[('active', colors['surface_hover']),
                                 ('pressed', colors['surface_light'])],
                      foreground=[('disabled', colors['text_disabled'])])
        
        # Default modern button
        self.style.configure('Modern.TButton',
                            padding=(SPACING['lg'], SPACING['sm']),
                            relief='flat',
                            borderwidth=0,
                            background=colors['surface_elevated'],
                            foreground=colors['text'],
                            font=FONTS['body'])
        
        self.style.map('Modern.TButton',
                      background=[('active', colors['accent']),
                                 ('pressed', colors['accent_pressed'])],
                      foreground=[('active', '#ffffff'),
                                 ('pressed', '#ffffff')])
        
        # ===== FRAMES =====
        self.style.configure('Card.TFrame',
                            background=colors['card_bg'],
                            relief='flat',
                            borderwidth=0)
        
        self.style.configure('Surface.TFrame',
                            background=colors['surface'],
                            relief='flat',
                            borderwidth=0)
        
        # ===== LABELFRAMES =====
        self.style.configure('Modern.TLabelframe',
                            background=colors['surface'],
                            relief='flat',
                            borderwidth=1,
                            bordercolor=colors['border'])
        
        self.style.configure('Modern.TLabelframe.Label',
                            background=colors['surface'],
                            foreground=colors['text'],
                            font=FONTS['subheading'])
        
        # ===== CHECKBUTTONS =====
        self.style.configure('Modern.TCheckbutton',
                            background=colors['bg'],
                            foreground=colors['text'],
                            font=FONTS['body'],
                            borderwidth=0)
        
        self.style.map('Modern.TCheckbutton',
                      background=[('active', colors['bg'])],
                      foreground=[('active', colors['accent']),
                                 ('selected', colors['accent'])])
        
        # ===== COMBOBOX =====
        self.style.configure('Modern.TCombobox',
                            fieldbackground=colors['surface_elevated'],
                            background=colors['surface_elevated'],
                            foreground=colors['text'],
                            arrowcolor=colors['text'],
                            borderwidth=1,
                            bordercolor=colors['border'],
                            relief='flat',
                            padding=SPACING['sm'])
        
        self.style.map('Modern.TCombobox',
                      fieldbackground=[('readonly', colors['surface_elevated']),
                                      ('focus', colors['surface_hover'])],
                      background=[('readonly', colors['surface_elevated'])],
                      bordercolor=[('focus', colors['accent'])])
        
        # ===== SEPARATOR =====
        self.style.configure('Modern.TSeparator',
                            background=colors['divider'])
    
    def apply_theme(self):
        """Apply Windows 11 Fluent Design theme to all widgets with comprehensive styling"""
        theme = self.theme_var.get()
        colors = COLORS[theme]
        
        # ===== ROOT WINDOW =====
        self.root.configure(bg=colors['bg'])
        
        # ===== UPDATE TTK STYLES =====
        # Base frame style
        self.style.configure('TFrame', 
                           background=colors['bg'], 
                           relief='flat', 
                           borderwidth=0)
        
        # Base label style
        self.style.configure('TLabel', 
                           background=colors['bg'], 
                           foreground=colors['text'],
                           font=FONTS['body'])
        
        # LabelFrame style
        self.style.configure('TLabelframe', 
                           background=colors['surface'],
                           foreground=colors['text'], 
                           relief='flat', 
                           borderwidth=1,
                           bordercolor=colors['border'])
        
        self.style.configure('TLabelframe.Label', 
                           background=colors['surface'],
                           foreground=colors['text'], 
                           font=FONTS['subheading'])
        
        # Button styles
        self.style.configure('TButton',
                           background=colors['surface_elevated'],
                           foreground=colors['text'],
                           borderwidth=0,
                           relief='flat',
                           padding=(SPACING['lg'], SPACING['sm']),
                           font=FONTS['body'])
        
        self.style.map('TButton',
                      background=[('active', colors['accent']),
                                 ('pressed', colors['accent_pressed']),
                                 ('disabled', colors['surface'])],
                      foreground=[('active', '#ffffff'),
                                 ('pressed', '#ffffff'),
                                 ('disabled', colors['text_disabled'])])
        
        # Accent button
        self.style.configure('Accent.TButton',
                           background=colors['accent'],
                           foreground='#ffffff',
                           font=FONTS['body_strong'])
        
        self.style.map('Accent.TButton',
                      background=[('active', colors['accent_hover']),
                                 ('pressed', colors['accent_pressed'])],
                      foreground=[('disabled', colors['text_disabled'])])
        
        # Checkbutton style
        self.style.configure('TCheckbutton',
                           background=colors['bg'],
                           foreground=colors['text'],
                           font=FONTS['body'],
                           borderwidth=0)
        
        self.style.map('TCheckbutton',
                      background=[('active', colors['bg'])],
                      foreground=[('selected', colors['accent']),
                                 ('active', colors['accent'])])
        
        # Combobox style
        self.style.configure('TCombobox',
                           fieldbackground=colors['surface_elevated'],
                           background=colors['surface_elevated'],
                           foreground=colors['text'],
                           arrowcolor=colors['text'],
                           borderwidth=1,
                           relief='flat',
                           padding=SPACING['sm'])
        
        self.style.map('TCombobox',
                      fieldbackground=[('readonly', colors['surface_elevated']),
                                      ('focus', colors['surface_hover'])],
                      bordercolor=[('focus', colors['accent'])])
        
        # Separator
        self.style.configure('TSeparator',
                           background=colors['divider'])
        
        # ===== UPDATE MAIN CONTAINER =====
        if hasattr(self, 'main_container'):
            self.main_container.configure(bg=colors['bg'])
        
        # ===== UPDATE TEXT WIDGETS AND SCROLLBARS =====
        if hasattr(self, 'result_text') and hasattr(self, 'history_text'):
            text_widgets = [
                (self.result_text, self.result_scrollbar),
                (self.history_text, self.history_scrollbar)
            ]
            for text_widget, scrollbar in text_widgets:
                text_widget.configure(
                    bg=colors['surface'],
                    fg=colors['text'],
                    insertbackground=colors['accent'],
                    selectbackground=colors['accent'],
                    selectforeground='#ffffff',
                    relief='flat',
                    borderwidth=0,
                    padx=SPACING['lg'],
                    pady=SPACING['md'],
                    font=FONTS['code']
                )
                scrollbar.configure(
                    bg=colors['surface'],
                    troughcolor=colors['surface'],
                    activebackground=colors['accent'],
                    highlightthickness=0,
                    relief='flat',
                    borderwidth=0,
                    width=12
                )
        
        # ===== UPDATE CANVAS =====
        if hasattr(self, 'preview_canvas'):
            self.preview_canvas.configure(
                bg=colors['bg_solid'],
                highlightthickness=1,
                highlightbackground=colors['border']
            )
            # Redraw placeholder if no preview
            if not self.preview_image_ref:
                self.show_preview_placeholder()
        
        # ===== UPDATE CANVAS FRAME =====
        if hasattr(self, 'canvas_frame'):
            self.canvas_frame.configure(bg=colors['bg_solid'])
        
        # ===== UPDATE STATUS BAR =====
        if hasattr(self, 'status_bar'):
            self.status_bar.configure(bg=colors['surface_elevated'])
            self.status_bar.icon_label.configure(
                bg=colors['surface_elevated'],
                fg=colors['accent']
            )
            self.status_bar.status_label.configure(
                bg=colors['surface_elevated'],
                fg=colors['text_secondary'],
                font=FONTS['body']
            )
            self.status_bar.apply_theme()
        
        # ===== UPDATE ALL CARD BACKGROUNDS =====
        # Recursively update all frames to match theme
        self._update_widget_colors(self.root, colors)
        
        # ===== REAPPLY MICA/ACRYLIC EFFECT =====
        self.apply_mica_effect()
        
        # ===== UPDATE STATUS =====
        if hasattr(self, 'status_bar'):
            self.status_bar.set_status(f"Theme changed to {theme.capitalize()}", 'success', 2)
    
    def _update_widget_colors(self, widget, colors):
        """Recursively update widget colors for theme consistency"""
        try:
            # Update tk widgets (non-ttk)
            if isinstance(widget, (tk.Frame, tk.LabelFrame)):
                # Check if it's a card/surface widget
                current_bg = widget.cget('bg')
                if 'surface' in str(current_bg) or '#' in str(current_bg):
                    widget.configure(bg=colors['surface'])
            
            elif isinstance(widget, tk.Label):
                current_bg = widget.cget('bg')
                if 'surface' in str(current_bg) or '#' in str(current_bg):
                    widget.configure(
                        bg=colors['surface'],
                        fg=colors['text']
                    )
            
            # Recurse through children
            for child in widget.winfo_children():
                self._update_widget_colors(child, colors)
        except:
            pass
    
    def create_widgets(self):
        """Create all UI widgets with Windows 11 Fluent Design language"""
        colors = COLORS[self.theme_var.get()]
        
        # ===== MAIN CONTAINER =====
        self.main_container = tk.Frame(self.root, bg=colors['bg'])
        self.main_container.pack(fill='both', expand=True, 
                                padx=SPACING['md'], pady=SPACING['md'])
        
        # ===== TOP TOOLBAR - Modern Card Design =====
        toolbar_card = tk.Frame(self.main_container, bg=colors['surface'],
                               relief='flat', bd=0,
                               highlightbackground=colors['border'], highlightthickness=1)
        toolbar_card.pack(fill='x', pady=(0, SPACING['sm']))
        
        self.toolbar = tk.Frame(toolbar_card, bg=colors['surface'])
        self.toolbar.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        # Left toolbar buttons with modern icons and spacing
        btn_frame_left = tk.Frame(self.toolbar, bg=colors['surface'])
        btn_frame_left.pack(side='left')
        
        ttk.Button(btn_frame_left, text="📂 Open Image",
                  command=self.open_images, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(btn_frame_left, text="📁 Batch Folder",
                  command=self.batch_folder, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(btn_frame_left, text="📋 Paste",
                  command=self.paste_from_clipboard, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(btn_frame_left, text="✨ Generate QR",
                  command=self.open_qr_generator, style='Accent.TButton').pack(
                      side='left', padx=SPACING['xs'])
        
        # Right toolbar buttons
        btn_frame_right = tk.Frame(self.toolbar, bg=colors['surface'])
        btn_frame_right.pack(side='right')
        
        ttk.Button(btn_frame_right, text="💾 Export",
                  command=self.export_history, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(btn_frame_right, text="🗑️ Clear",
                  command=self.clear_history, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        
        # ===== CAMERA CONTROLS - Modern Card =====
        camera_card = tk.Frame(self.main_container, bg=colors['surface'],
                              relief='flat', bd=0,
                              highlightbackground=colors['border'], highlightthickness=1)
        camera_card.pack(fill='x', pady=(0, SPACING['sm']))
        
        self.camera_frame = tk.Frame(camera_card, bg=colors['surface'])
        self.camera_frame.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        # Camera header with icon
        cam_header = tk.Frame(self.camera_frame, bg=colors['surface'])
        cam_header.pack(fill='x', pady=(0, SPACING['xs']))
        
        cam_label = tk.Label(cam_header, text="📷 Camera Device",
                            bg=colors['surface'], fg=colors['text'],
                            font=FONTS['body_strong'])
        cam_label.pack(anchor='w')
        
        # Camera controls
        cam_controls = tk.Frame(self.camera_frame, bg=colors['surface'])
        cam_controls.pack(fill='x')
        
        tk.Label(cam_controls, text="Device:",
                bg=colors['surface'], fg=colors['text_secondary'],
                font=FONTS['body']).pack(side='left', padx=(0, SPACING['xs']))
        
        self.camera_combo = ttk.Combobox(cam_controls, state='readonly',
                                        width=30, style='Modern.TCombobox')
        self.camera_combo.pack(side='left', padx=SPACING['xs'])
        self.camera_combo.bind('<<ComboboxSelected>>', self.on_camera_selected)
        
        ttk.Button(cam_controls, text="🔄 Refresh",
                  command=self.refresh_camera_list, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        
        self.camera_btn = ttk.Button(cam_controls, text="▶️ Start Camera",
                                     command=self.toggle_camera, style='Accent.TButton')
        self.camera_btn.pack(side='left', padx=SPACING['xs'])
        
        # ===== CONTENT AREA - Paned Window =====
        self.content_paned = tk.PanedWindow(self.main_container, orient='horizontal',
                                           sashwidth=10, bg=colors['bg'],
                                           sashrelief='flat', bd=0,
                                           showhandle=False)
        self.content_paned.pack(fill='both', expand=True, pady=(0, SPACING['sm']))
        
        # === LEFT: Preview Panel ===
        preview_card = tk.Frame(self.content_paned, bg=colors['surface'],
                               relief='flat', bd=0,
                               highlightbackground=colors['border'], highlightthickness=1)
        
        preview_header = tk.Frame(preview_card, bg=colors['surface'])
        preview_header.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        tk.Label(preview_header, text="🖼️ Preview",
                bg=colors['surface'], fg=colors['text'],
                font=FONTS['body_strong']).pack(anchor='w')
        
        # Divider
        tk.Frame(preview_card, bg=colors['divider'], height=1).pack(
            fill='x', padx=SPACING['sm'])
        
        # Canvas with solid background (not transparent)
        canvas_frame = tk.Frame(preview_card, bg=colors['surface'])
        canvas_frame.pack(fill='both', expand=True, padx=SPACING['sm'], pady=SPACING['sm'])
        
        self.preview_canvas = tk.Canvas(canvas_frame, bg=colors['bg_solid'],
                                       highlightthickness=1, 
                                       highlightbackground=colors['border'],
                                       width=480, height=380)
        self.preview_canvas.pack(fill='both', expand=True)
        self.content_paned.add(preview_card, width=500)
        
        self.show_preview_placeholder()
        
        # === MIDDLE: Results Panel ===
        results_card = tk.Frame(self.content_paned, bg=colors['surface'],
                               relief='flat', bd=0,
                               highlightbackground=colors['border'], highlightthickness=1)
        
        results_header = tk.Frame(results_card, bg=colors['surface'])
        results_header.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        tk.Label(results_header, text="📝 Decoded Results",
                bg=colors['surface'], fg=colors['text'],
                font=FONTS['body_strong']).pack(anchor='w')
        
        # Divider
        tk.Frame(results_card, bg=colors['divider'], height=1).pack(
            fill='x', padx=SPACING['sm'])
        
        # Results text with custom scrollbar
        result_frame = tk.Frame(results_card, bg=colors['surface'])
        result_frame.pack(fill='both', expand=True, padx=SPACING['sm'], pady=SPACING['sm'])
        
        self.result_scrollbar = tk.Scrollbar(result_frame, width=12)
        self.result_scrollbar.pack(side='right', fill='y')
        
        self.result_text = tk.Text(result_frame, height=14, wrap='word',
                                   font=FONTS['code'],
                                   yscrollcommand=self.result_scrollbar.set,
                                   relief='flat', borderwidth=0)
        self.result_text.pack(side='left', fill='both', expand=True)
        self.result_scrollbar.config(command=self.result_text.yview)
        
        # Results action buttons
        result_btn_frame = tk.Frame(results_card, bg=colors['surface'])
        result_btn_frame.pack(fill='x', padx=SPACING['sm'], pady=(0, SPACING['sm']))
        
        ttk.Button(result_btn_frame, text="📋 Copy",
                  command=self.copy_result, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(result_btn_frame, text="🌐 Open URL",
                  command=self.open_url, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(result_btn_frame, text="🔍 Search",
                  command=self.search_result, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        
        self.content_paned.add(results_card, width=380)
        
        # === RIGHT: History Panel ===
        history_card = tk.Frame(self.content_paned, bg=colors['surface'],
                               relief='flat', bd=0,
                               highlightbackground=colors['border'], highlightthickness=1)
        
        history_header = tk.Frame(history_card, bg=colors['surface'])
        history_header.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        tk.Label(history_header, text="📜 History",
                bg=colors['surface'], fg=colors['text'],
                font=FONTS['body_strong']).pack(anchor='w')
        
        # Divider
        tk.Frame(history_card, bg=colors['divider'], height=1).pack(
            fill='x', padx=SPACING['sm'])
        
        # History text with custom scrollbar
        history_frame = tk.Frame(history_card, bg=colors['surface'])
        history_frame.pack(fill='both', expand=True, padx=SPACING['sm'], pady=SPACING['sm'])
        
        self.history_scrollbar = tk.Scrollbar(history_frame, width=12)
        self.history_scrollbar.pack(side='right', fill='y')
        
        self.history_text = tk.Text(history_frame, height=14, width=38, wrap='word',
                                    font=FONTS['body'],
                                    yscrollcommand=self.history_scrollbar.set,
                                    relief='flat', borderwidth=0)
        self.history_text.pack(side='left', fill='both', expand=True)
        self.history_scrollbar.config(command=self.history_text.yview)
        self.history_text.configure(state='disabled')
        
        # History action buttons
        hist_btn_frame = tk.Frame(history_card, bg=colors['surface'])
        hist_btn_frame.pack(fill='x', padx=SPACING['sm'], pady=(0, SPACING['sm']))
        
        ttk.Button(hist_btn_frame, text="📂 Open Source",
                  command=self.open_source, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        ttk.Button(hist_btn_frame, text="🗑️ Delete",
                  command=self.delete_history_item, style='Subtle.TButton').pack(
                      side='left', padx=SPACING['xs'])
        
        self.content_paned.add(history_card, width=320)
        
        # ===== BOTTOM OPTIONS PANEL =====
        options_card = tk.Frame(self.main_container, bg=colors['surface'],
                               relief='flat', bd=0,
                               highlightbackground=colors['border'], highlightthickness=1)
        options_card.pack(fill='x', pady=(0, SPACING['xs']))
        
        options_frame = tk.Frame(options_card, bg=colors['surface'])
        options_frame.pack(fill='x', padx=SPACING['sm'], pady=SPACING['sm'])
        
        # Options checkboxes
        ttk.Checkbutton(options_frame, text="Auto-copy",
                       variable=self.auto_copy_var, style='Modern.TCheckbutton').pack(
                           side='left', padx=SPACING['xs'])
        ttk.Checkbutton(options_frame, text="🔊 Sound",
                       variable=self.sound_var, style='Modern.TCheckbutton').pack(
                           side='left', padx=SPACING['xs'])
        ttk.Checkbutton(options_frame, text="📶 WiFi",
                       variable=self.auto_wifi_var, style='Modern.TCheckbutton').pack(
                           side='left', padx=SPACING['xs'])
        ttk.Checkbutton(options_frame, text="✨ Brightness",
                       variable=self.auto_brightness_var, style='Modern.TCheckbutton').pack(
                           side='left', padx=SPACING['xs'])
        
        # Vertical separator
        ttk.Separator(options_frame, orient='vertical').pack(
            side='left', fill='y', padx=SPACING['sm'])
        
        # Theme selector
        theme_label = tk.Label(options_frame, text="🎨 Theme:",
                              bg=colors['surface'], fg=colors['text'],
                              font=FONTS['body'])
        theme_label.pack(side='left', padx=(0, SPACING['xs']))
        
        theme_combo = ttk.Combobox(options_frame, textvariable=self.theme_var,
                                  values=['light', 'dark'], state='readonly',
                                  width=10, style='Modern.TCombobox')
        theme_combo.pack(side='left', padx=SPACING['xs'])
        theme_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_theme())
        
        # ===== STATUS BAR =====
        self.status_bar = StatusBar(self.main_container)
        self.status_bar.pack(fill='x')
    
    def show_preview_placeholder(self):
        """Show modern Windows 11 style placeholder in preview canvas"""
        colors = COLORS[self.theme_var.get()]
        self.preview_canvas.delete('all')
        
        w = self.preview_canvas.winfo_width() or 520
        h = self.preview_canvas.winfo_height() or 420
        
        # Modern gradient background
        for i in range(h):
            color_ratio = i / h
            if self.theme_var.get() == 'dark':
                # Dark theme gradient
                r = int(35 + 15 * color_ratio)
                g = int(35 + 15 * color_ratio)
                b = int(45 + 20 * color_ratio)
            else:
                # Light theme gradient
                r = int(235 + 20 * color_ratio)
                g = int(235 + 20 * color_ratio)
                b = int(240 + 15 * color_ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.preview_canvas.create_line(0, i, w, i, fill=color)
        
        # Modern icon and text
        icon_y = h/2 - 40
        text_y = h/2 + 20
        
        self.preview_canvas.create_text(
            w/2, icon_y,
            text="�",
            fill=colors['text_secondary'],
            font=('Segoe UI', 48)
        )
        
        self.preview_canvas.create_text(
            w/2, text_y,
            text="No Preview",
            fill=colors['text'],
            font=FONTS['heading']
        )
        
        self.preview_canvas.create_text(
            w/2, text_y + 35,
            text="Drag & drop images here\nor start camera/open file",
            fill=colors['text_secondary'],
            font=FONTS['body'],
            justify='center'
        )
    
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
                self.image_decoder.decode_image(f, 'file')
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
                self.image_decoder.decode_image(f, 'file')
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
                self.image_decoder.decode_image(f, 'file')
            self.status_bar.set_status(f"Processing {len(files)} images from folder", 'info')
        else:
            messagebox.showinfo("No Images", "No supported image files found in folder")
    
    def paste_from_clipboard(self):
        """Paste and decode image from clipboard"""
        try:
            img = ImageGrab.grabclipboard()
            if isinstance(img, Image.Image):
                self.image_decoder.decode_image(img, 'clipboard')
                self.status_bar.set_status("Processing clipboard image", 'info')
            else:
                messagebox.showinfo("No Image", "No image found in clipboard")
        except Exception as e:
            self.status_bar.set_status(f"Clipboard error: {e}", 'error')
    
    # ===== DECODING =====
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
        
        # Check if this is a WiFi QR code and offer to connect
        if WiFiHandler.is_wifi_qr(record['data']):
            self.handle_wifi_qr(record['data'])
        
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
                
                # Update canvas
                self.preview_canvas.delete('all')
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
        cameras = self.camera_manager.get_available_cameras()
        
        if cameras:
            self.camera_combo['values'] = cameras
            self.camera_combo.current(0)
        else:
            self.camera_combo['values'] = ['(No cameras found)']
            self.camera_combo.set('(No cameras found)')
    
    def on_camera_selected(self, event):
        """Handle camera selection change"""
        selection = self.camera_combo.get()
        if selection.startswith('Camera'):
            try:
                camera_index = int(selection.split()[1])
                self.camera_manager.set_camera_index(camera_index)
                if self.camera_manager.is_running():
                    self.stop_camera()
                    self.root.after(500, self.start_camera)
            except:
                pass
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if self.camera_manager.is_running():
            self.stop_camera()
        else:
            self.start_camera()
    
    def start_camera(self):
        """Start camera capture with loading indicator"""
        # Show loading status
        self.camera_btn.configure(state='disabled', text="⏳ Starting...")
        self.status_bar.set_status("Initializing camera...", 'info')
        
        # Start camera in background thread to prevent UI freeze
        def _start_async():
            success = self.camera_manager.start_camera()
            # Update UI in main thread
            self.root.after(0, self._camera_started, success)
        
        threading.Thread(target=_start_async, daemon=True).start()
    
    def _camera_started(self, success):
        """Called when camera initialization completes"""
        self.camera_btn.configure(state='normal')
        if success:
            self.camera_btn.configure(text="⏸️ Stop Camera")
            self.status_bar.set_status("Camera started", 'success')
        else:
            self.camera_btn.configure(text="▶️ Start Camera")
            self.status_bar.set_status("Failed to start camera", 'error')
    
    def stop_camera(self):
        """Stop camera capture"""
        self.camera_manager.stop_camera()
        self.camera_btn.configure(text="▶️ Start Camera")
        self.status_bar.set_status("Camera stopped", 'info')
    
    def update_camera_preview(self, img):
        """Update preview with camera frame"""
        if not self.animation_running:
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
        QRGenerator.open_generator(self.root, self.status_bar)
    
    # ===== RESULT OPERATIONS =====
    def copy_result(self):
        """Copy result text to clipboard"""
        text = self.result_text.get('1.0', 'end').strip()
        if text:
            if safe_clipboard_copy(text):
                self.status_bar.set_status("Copied to clipboard", 'success')
            else:
                self.status_bar.set_status("Failed to copy", 'error')
    
    def handle_wifi_qr(self, data):
        """Handle WiFi QR code - parse and offer to connect"""
        wifi_data = WiFiHandler.parse_wifi_qr(data)
        
        if not wifi_data:
            return
        
        # Skip if auto-connect is disabled
        if not self.auto_wifi_var.get():
            return
        
        ssid = wifi_data.get('ssid', 'Unknown')
        auth = wifi_data.get('auth', 'WPA')
        has_password = bool(wifi_data.get('password'))
        
        # Check for admin rights on Windows
        if platform.system() == 'Windows' and not WiFiHandler.is_admin():
            info_msg = f"📶 WiFi Network Detected: {ssid}\n\n"
            info_msg += "⚠️ Administrator rights required to connect to WiFi networks.\n\n"
            info_msg += "Please restart the application as Administrator:\n"
            info_msg += "1. Close this app\n"
            info_msg += "2. Right-click main.py or the app\n"
            info_msg += "3. Select 'Run as administrator'\n\n"
            info_msg += "Would you like to see the network details?"
            
            if messagebox.askyesno("Admin Rights Required", info_msg, icon='warning'):
                details = f"Network Name (SSID): {ssid}\n"
                details += f"Security Type: {auth}\n"
                if has_password:
                    details += f"Password: {wifi_data.get('password', '')}\n"
                details += "\nYou can manually connect to this network using these details."
                messagebox.showinfo("WiFi Network Details", details)
            return
        
        # Create info message
        info_msg = f"📶 WiFi Network Detected!\n\n"
        info_msg += f"Network: {ssid}\n"
        info_msg += f"Security: {auth}"
        if not has_password and auth.upper() in ['NOPASS', '', 'OPEN']:
            info_msg += " (Open Network)"
        info_msg += "\n\n"
        info_msg += "Would you like to connect to this network?"
        
        # Ask user if they want to connect
        if messagebox.askyesno("WiFi Network Found", info_msg, icon='question'):
            self.status_bar.set_status(f"Connecting to {ssid}...", 'info')
            self.root.update()
            
            # Attempt connection
            success, message = WiFiHandler.connect_to_wifi(
                ssid, 
                wifi_data.get('password', ''),
                auth
            )
            
            if success:
                messagebox.showinfo("Connection Successful", message)
                self.status_bar.set_status(f"✓ Connected to {ssid}", 'success')
            else:
                messagebox.showerror("Connection Failed", message)
                self.status_bar.set_status(f"Failed to connect to {ssid}", 'error')
    
    def open_url(self):
        """Open URL from result"""
        text = self.result_text.get('1.0', 'end')
        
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
            record = self.history[0]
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
        """Play success sound"""
        if platform.system() == 'Windows':
            try:
                import winsound
                # Play a more noticeable beep (frequency, duration)
                winsound.Beep(1000, 200)  # 1000 Hz for 200ms
            except:
                try:
                    # Fallback to system sound
                    import winsound
                    winsound.MessageBeep(winsound.MB_OK)
                except:
                    pass
        else:
            # For other platforms, print to console (can be extended)
            print('\a')  # ASCII bell character
    
    def on_resize(self, event):
        """Handle window resize"""
        if event.widget == self.root:
            # Redraw preview if needed
            if not self.camera_manager.is_running() and not self.preview_image_ref:
                self.root.after(100, self.show_preview_placeholder)
    
    def on_close(self):
        """Handle window close"""
        if self.camera_manager.is_running():
            self.stop_camera()
            time.sleep(0.2)
        
        self.root.destroy()
    
    def run(self):
        """Start the application"""
        self.status_bar.set_status("Ready - Drop images or start camera", 'success')
        self.root.mainloop()
