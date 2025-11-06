"""
Custom Animated Widgets
Modern UI widgets with animations and effects following Windows 11 Fluent Design
"""
import tkinter as tk
from tkinter import ttk
from config.constants import COLORS, BORDER_RADIUS, FONTS, SPACING
from utils.helpers import get_windows_theme, create_rounded_rectangle


class AnimatedButton(tk.Canvas):
    """Custom button with Windows 11 Fluent Design hover animations and acrylic-style effects"""
    def __init__(self, parent, text="Button", command=None, width=140, height=40, 
                 style='accent', **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kwargs)
        self.text = text
        self.command = command
        self.width = width
        self.height = height
        self.style_type = style  # 'accent', 'subtle', 'outline'
        self.hover = False
        self.pressed = False
        self.enabled = True
        
        self.rect = None
        self.text_id = None
        self.shadow_id = None
        
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        self.bind('<Button-1>', self.on_press)
        self.bind('<ButtonRelease-1>', self.on_release)
        
        self.draw()
    
    def draw(self):
        """Redraw button with current state using Windows 11 design language"""
        self.delete('all')
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        
        w, h = self.width, self.height
        radius = BORDER_RADIUS['small']
        
        # Determine colors based on style and state
        if not self.enabled:
            bg_color = colors['accent_disabled']
            text_color = colors['text_disabled']
        elif self.style_type == 'accent':
            if self.pressed:
                bg_color = colors['accent_pressed']
            elif self.hover:
                bg_color = colors['accent_hover']
            else:
                bg_color = colors['accent']
            text_color = '#ffffff'
        elif self.style_type == 'subtle':
            if self.pressed:
                bg_color = colors['surface_hover']
            elif self.hover:
                bg_color = colors['surface_elevated']
            else:
                bg_color = colors['surface']
            text_color = colors['text']
        else:  # outline
            bg_color = 'transparent' if not self.hover else colors['surface_hover']
            text_color = colors['accent']
        
        # Draw shadow for depth (Windows 11 elevation)
        if self.hover and self.enabled:
            shadow_offset = 2
            self.shadow_id = create_rounded_rectangle(
                self, 2, 2 + shadow_offset, w - 2, h - 2 + shadow_offset,
                radius=radius, fill=colors['shadow_light'], outline=''
            )
        
        # Draw main button with rounded corners
        if bg_color != 'transparent':
            self.rect = create_rounded_rectangle(
                self, 2, 2, w - 2, h - 2, radius=radius,
                fill=bg_color, outline=''
            )
        else:
            # Outline style
            self.rect = create_rounded_rectangle(
                self, 2, 2, w - 2, h - 2, radius=radius,
                fill='', outline=colors['accent'], width=2
            )
        
        # Hover overlay effect (acrylic-like)
        if self.hover and self.enabled and self.style_type != 'accent':
            overlay_color = colors['hover_overlay']
            create_rounded_rectangle(
                self, 2, 2, w - 2, h - 2, radius=radius,
                fill=overlay_color, outline=''
            )
        
        # Draw text
        self.text_id = self.create_text(
            w/2, h/2, text=self.text,
            fill=text_color, font=FONTS['body_strong']
        )
    
    def on_enter(self, event):
        """Handle mouse enter with smooth animation"""
        if not self.enabled:
            return
        self.hover = True
        self.animate_hover(True)
    
    def on_leave(self, event):
        """Handle mouse leave"""
        self.hover = False
        self.pressed = False
        self.animate_hover(False)
    
    def on_press(self, event):
        """Handle button press"""
        if not self.enabled:
            return
        self.pressed = True
        self.draw()
    
    def on_release(self, event):
        """Handle button release"""
        if not self.enabled:
            return
        self.pressed = False
        self.draw()
        if self.command:
            self.command()
    
    def animate_hover(self, entering):
        """Smooth hover animation"""
        # Simple redraw for now - can be enhanced with scale/opacity animations
        self.draw()
    
    def set_enabled(self, enabled):
        """Enable or disable the button"""
        self.enabled = enabled
        self.draw()


class StatusBar(tk.Frame):
    """Modern Windows 11 status bar with acrylic-style background and smooth animations"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.status_var = tk.StringVar(value="Ready")
        
        # Configure with Windows 11 styling
        self.configure(relief='flat', bd=0, height=36)
        
        # Icon with modern styling
        self.icon_label = tk.Label(
            self, text="●", font=('Segoe UI', 11)
        )
        self.icon_label.pack(side='left', padx=(SPACING['md'], SPACING['xs']))
        
        # Status text with modern font
        self.status_label = tk.Label(
            self, textvariable=self.status_var,
            font=FONTS['body'], anchor='w'
        )
        self.status_label.pack(side='left', fill='x', expand=True, padx=SPACING['xs'])
        
        self.timeout_id = None
        self.apply_theme()
    
    def apply_theme(self):
        """Apply current theme colors"""
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        
        self.configure(bg=colors['surface_elevated'])
        self.icon_label.configure(
            bg=colors['surface_elevated'],
            fg=colors['accent']
        )
        self.status_label.configure(
            bg=colors['surface_elevated'],
            fg=colors['text_secondary']
        )
    
    def set_status(self, text, status_type='info', timeout=3):
        """Set status message with icon and color"""
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        
        # Modern Windows 11 Fluent icons
        icons = {
            'info': '🔵',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌',
            'loading': '⏳'
        }
        
        self.status_var.set(text)
        self.icon_label.config(text=icons.get(status_type, '🔵'))
        
        # Modern color scheme based on status type
        if status_type == 'success':
            color = colors['success']
        elif status_type == 'warning':
            color = colors['warning']
        elif status_type == 'error':
            color = colors['error']
        else:
            color = colors['info']
        
        self.status_label.config(fg=color)
        
        # Cancel previous timeout
        if self.timeout_id:
            self.after_cancel(self.timeout_id)
        
        # Auto-reset after timeout
        if timeout:
            self.timeout_id = self.after(
                timeout * 1000,
                lambda: self._reset_status()
            )
    
    def _reset_status(self):
        """Reset to default status"""
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        self.status_var.set("Ready")
        self.icon_label.config(text='●')
        self.status_label.config(fg=colors['text_secondary'])


class ModernCard(tk.Frame):
    """Windows 11 style card with acrylic background and elevation"""
    def __init__(self, parent, title="", padding=SPACING['md'], **kwargs):
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        
        super().__init__(parent, bg=colors['surface'], relief='flat', bd=0, **kwargs)
        self.title = title
        self.padding = padding
        
        # Add subtle border for definition
        self.configure(highlightbackground=colors['border'], highlightthickness=1)
        
        # Title if provided
        if title:
            title_frame = tk.Frame(self, bg=colors['surface'])
            title_frame.pack(fill='x', padx=padding, pady=(padding, SPACING['xs']))
            
            title_label = tk.Label(
                title_frame, text=title,
                bg=colors['surface'], fg=colors['text'],
                font=FONTS['subheading']
            )
            title_label.pack(anchor='w')
            
            # Divider
            divider = tk.Frame(self, bg=colors['divider'], height=1)
            divider.pack(fill='x', padx=padding, pady=(0, SPACING['sm']))
        
        # Content frame
        self.content = tk.Frame(self, bg=colors['surface'])
        self.content.pack(fill='both', expand=True, padx=padding, pady=(0, padding))
    
    def apply_theme(self):
        """Update theme colors"""
        theme = get_windows_theme() or 'dark'
        colors = COLORS.get(theme, COLORS['dark'])
        
        self.configure(bg=colors['surface'], highlightbackground=colors['border'])
        for widget in self.winfo_children():
            if isinstance(widget, (tk.Frame, tk.Label)):
                widget.configure(bg=colors['surface'])
                if isinstance(widget, tk.Label):
                    widget.configure(fg=colors['text'])
