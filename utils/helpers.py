"""
Utility Helper Functions
Common utility functions used throughout the application
"""
import platform
import tkinter as tk

try:
    import pyperclip
except ImportError:
    pyperclip = None


def is_windows_11():
    """Check if running on Windows 11"""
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
    """Create a rounded rectangle on canvas"""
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
