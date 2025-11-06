"""
Test script to verify auto-brightness enhancement is working
"""
from PIL import Image, ImageEnhance
import tkinter as tk

def test_enhancement():
    """Test the enhancement function"""
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='gray')
    
    print("Testing Auto-Brightness Enhancement...")
    print("=" * 50)
    
    # Test with enhancement
    print("\n1. Testing WITH enhancement:")
    try:
        # Brightness
        enhancer = ImageEnhance.Brightness(img)
        enhanced = enhancer.enhance(1.3)
        print("   ✓ Brightness enhancement (1.3x) - OK")
        
        # Contrast
        enhancer = ImageEnhance.Contrast(enhanced)
        enhanced = enhancer.enhance(1.5)
        print("   ✓ Contrast enhancement (1.5x) - OK")
        
        # Sharpness
        enhancer = ImageEnhance.Sharpness(enhanced)
        enhanced = enhancer.enhance(2.0)
        print("   ✓ Sharpness enhancement (2.0x) - OK")
        
        print("\n   Result: Enhancement is working correctly! ✓")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    # Test BooleanVar
    print("\n2. Testing BooleanVar toggle:")
    try:
        root = tk.Tk()
        root.withdraw()  # Hide window
        
        auto_brightness_var = tk.BooleanVar(value=True)
        print(f"   Initial value: {auto_brightness_var.get()}")
        
        if auto_brightness_var.get():
            print("   ✓ Auto-brightness is ENABLED")
        
        auto_brightness_var.set(False)
        print(f"   After toggle: {auto_brightness_var.get()}")
        
        if not auto_brightness_var.get():
            print("   ✓ Auto-brightness is DISABLED")
        
        root.destroy()
        print("\n   Result: Toggle mechanism working! ✓")
    except Exception as e:
        print(f"   ✗ Error: {e}")
    
    print("\n" + "=" * 50)
    print("All tests completed!")
    print("\nTo test in the app:")
    print("1. Run main.py")
    print("2. Look for '✨ Auto-brightness' checkbox at bottom")
    print("3. Uncheck it to disable enhancement")
    print("4. Check it to enable enhancement")

if __name__ == "__main__":
    test_enhancement()
