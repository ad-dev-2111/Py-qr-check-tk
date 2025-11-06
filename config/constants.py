"""
Constants and Configuration
All application-wide constants and color schemes
"""

# Application metadata
APP_TITLE = " QR Studio"
APP_VERSION = "2.1 Windows 11"
DEFAULT_SIZE = "1400x900"
MIN_SIZE = (1200, 750)
HISTORY_LIMIT = 1000

# Windows 11 Design Language
# Inspired by Fluent Design System with Mica/Acrylic materials
COLORS = {
    'dark': {
        # Background layers with transparency for Mica/Acrylic
        'bg': '#202020',              # Main background (semi-transparent)
        'bg_solid': '#1c1c1c',        # Solid background fallback
        'surface': '#2b2b2b',         # Elevated surface (cards, panels)
        'surface_light': '#333333',   # Lighter surface variant
        'surface_elevated': '#3a3a3a', # Higher elevation (buttons, inputs)
        'surface_hover': '#404040',   # Hover state surfaces
        
        # Accent colors - Windows 11 blue
        'accent': '#60cdff',          # Primary accent (Win11 blue)
        'accent_light': '#7fd9ff',    # Light variant
        'accent_hover': '#4fb3e8',    # Hover state
        'accent_pressed': '#3a9fd4',  # Pressed/active state
        'accent_disabled': '#4a5f6f', # Disabled state
        
        # Text hierarchy
        'text': '#ffffff',            # Primary text
        'text_secondary': '#b4b4b4',  # Secondary text
        'text_tertiary': '#8a8a8a',   # Tertiary text (hints)
        'text_disabled': '#5a5a5a',   # Disabled text
        
        # Borders and dividers
        'border': '#3d3d3d',          # Standard borders
        'border_light': '#4d4d4d',    # Light borders
        'divider': '#333333',         # Dividers
        
        # Semantic colors
        'success': '#6ccb5f',         # Success green
        'warning': '#ffc83d',         # Warning amber
        'error': '#ff99a4',           # Error red
        'info': '#60cdff',            # Info blue
        
        # Special materials
        'card_bg': '#2b2b2b',         # Card backgrounds with slight elevation
        'overlay': '#00000066',       # Modal overlays
        'hover_overlay': '#ffffff0f', # Subtle hover effect (15% white)
        'pressed_overlay': '#ffffff1a', # Pressed effect (26% white)
        
        # Shadows (for layering)
        'shadow_light': '#00000033',
        'shadow_medium': '#00000066',
        'shadow_heavy': '#000000aa',
    },
    'light': {
        # Background layers with transparency for Mica/Acrylic
        'bg': '#f3f3f3',              # Main background (semi-transparent)
        'bg_solid': '#fafafa',        # Solid background fallback
        'surface': '#ffffff',         # Elevated surface (cards, panels)
        'surface_light': '#fcfcfc',   # Lighter surface variant
        'surface_elevated': '#f8f8f8', # Higher elevation
        'surface_hover': '#f0f0f0',   # Hover state surfaces
        
        # Accent colors - Windows 11 blue
        'accent': '#0078d4',          # Primary accent
        'accent_light': '#4da3e8',    # Light variant
        'accent_hover': '#106ebe',    # Hover state
        'accent_pressed': '#005a9e',  # Pressed/active state
        'accent_disabled': '#c7e0f4', # Disabled state
        
        # Text hierarchy
        'text': '#1c1c1c',            # Primary text
        'text_secondary': '#5a5a5a',  # Secondary text
        'text_tertiary': '#8a8a8a',   # Tertiary text (hints)
        'text_disabled': '#b4b4b4',   # Disabled text
        
        # Borders and dividers
        'border': '#d1d1d1',          # Standard borders
        'border_light': '#e0e0e0',    # Light borders
        'divider': '#ededed',         # Dividers
        
        # Semantic colors
        'success': '#107c10',         # Success green
        'warning': '#ffc83d',         # Warning amber
        'error': '#d13438',           # Error red
        'info': '#0078d4',            # Info blue
        
        # Special materials
        'card_bg': '#ffffff',         # Card backgrounds
        'overlay': '#00000033',       # Modal overlays
        'hover_overlay': '#0000000a', # Subtle hover effect (10% black)
        'pressed_overlay': '#00000014', # Pressed effect (20% black)
        
        # Shadows (for layering)
        'shadow_light': '#00000014',
        'shadow_medium': '#00000029',
        'shadow_heavy': '#0000004d',
    }
}

# Windows 11 Design Tokens
BORDER_RADIUS = {
    'small': 4,    # Buttons, small elements
    'medium': 8,   # Cards, panels
    'large': 12,   # Large containers
    'xlarge': 16,  # Dialogs, modals
}

SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 12,
    'lg': 16,
    'xl': 24,
    'xxl': 32,
}

ELEVATION = {
    'flat': 0,
    'low': 2,
    'medium': 4,
    'high': 8,
}

# Typography (Segoe UI - Windows 11 default)
FONTS = {
    'title': ('Segoe UI', 20, 'bold'),
    'heading': ('Segoe UI', 16, 'bold'),
    'subheading': ('Segoe UI', 14, 'bold'),
    'body': ('Segoe UI', 10),
    'body_strong': ('Segoe UI', 10, 'bold'),
    'caption': ('Segoe UI', 9),
    'code': ('Consolas', 9),
}
