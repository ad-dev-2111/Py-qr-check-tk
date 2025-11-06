"""
Mica QR Studio - Enhanced Edition
A beautiful, modern QR/Barcode scanner with Windows 11 Mica effects and smooth animations

Features:
 ✨ Windows 11 Mica/Acrylic effects with dynamic transparency
 🎨 Smooth animations and transitions
 📱 Responsive, resizable layout with adaptive components
 📷 Live camera scanning with real-time preview
 🖼️  Drag & drop support for images
 📋 Auto-install missing dependencies
 💾 Smart history management with export
 🎯 QR code generation with live preview
 ⚡ Optimized performance with threading

Auto-Installation:
    Run this script and it will automatically install all required packages!
    python main.py

Manual Installation:
    pip install pillow pyzbar pyperclip opencv-python qrcode[pil] win32mica tkinterdnd2
"""

import traceback

# Import and run auto-installer
from utils.installer import check_and_install_packages
check_and_install_packages()

# Import main application
from ui.main_window import MicaQRStudioApp
from config.constants import APP_TITLE, APP_VERSION


def main():
    """Main entry point with dependency checks"""
    print(f"\n{'='*60}")
    print(f"  {APP_TITLE} {APP_VERSION}")
    print(f"{'='*60}\n")
    
    # Import optional dependencies for checking
    try:
        from pyzbar.pyzbar import decode as zbar_decode
    except ImportError:
        zbar_decode = None
    
    try:
        import cv2
    except ImportError:
        cv2 = None
    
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
        from tkinterdnd2 import TkinterDnD
        _have_tkdnd = True
    except ImportError:
        _have_tkdnd = False
    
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
