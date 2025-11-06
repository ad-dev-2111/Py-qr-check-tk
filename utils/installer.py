"""
Auto-Installer Module
Automatically checks and installs missing packages
"""
import sys
import subprocess
import time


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
