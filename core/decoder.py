"""
Image Decoder Module
Handles QR/Barcode decoding from images
"""
import threading
import datetime

try:
    from PIL import Image, ImageEnhance, ImageFilter
except ImportError:
    Image = ImageEnhance = ImageFilter = None

try:
    from pyzbar.pyzbar import decode as zbar_decode
except ImportError:
    zbar_decode = None


class ImageDecoder:
    """Handles decoding QR/Barcodes from images"""
    
    def __init__(self, decode_queue, auto_brightness_var=None):
        self.decode_queue = decode_queue
        self.auto_brightness_var = auto_brightness_var
    
    def enhance_image_for_qr(self, img):
        """Enhance image for better QR detection - optimized for screens"""
        # Check if auto-brightness is disabled
        if self.auto_brightness_var and not self.auto_brightness_var.get():
            return img
            
        if not ImageEnhance:
            return img
        
        try:
            # Convert to grayscale first for better QR detection
            if img.mode != 'L':
                img = img.convert('L')
            
            # Very aggressive contrast for screen QR codes (chained for speed)
            img = ImageEnhance.Contrast(img).enhance(2.5)
            
            # Aggressive sharpening for crisp edges
            img = ImageEnhance.Sharpness(img).enhance(3.0)
            
            # Apply brightness adjustment
            img = ImageEnhance.Brightness(img).enhance(1.2)
            
            # Additional sharpening passes for screen QR codes (chained)
            if ImageFilter:
                img = img.filter(ImageFilter.SHARPEN).filter(ImageFilter.SHARPEN)
                img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))
            
            # Try adaptive thresholding with OpenCV if available
            try:
                import cv2
                import numpy as np
                img_array = np.array(img)
                # Apply adaptive threshold for better edge detection on screens
                thresh = cv2.adaptiveThreshold(img_array, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                               cv2.THRESH_BINARY, 11, 2)
                img = Image.fromarray(thresh)
            except:
                pass
            
            return img
        except:
            return img
    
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
                
                # Decode with enhancement
                results = []
                if zbar_decode:
                    # Try with enhanced image first
                    try:
                        enhanced_img = self.enhance_image_for_qr(img.copy())
                        decoded = zbar_decode(enhanced_img)
                        results.extend(decoded)
                    except:
                        pass
                    
                    # If no results, try original image
                    if not results:
                        try:
                            decoded = zbar_decode(img)
                            results.extend(decoded)
                        except:
                            # Try grayscale as last resort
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
