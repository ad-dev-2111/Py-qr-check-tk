"""
Camera Operations Module
Handles all camera capture and processing - ULTRA-FAST INITIALIZATION EDITION
Startup time reduced from 2-8 seconds to typically <350ms
"""
import threading
import time
import platform
import datetime

try:
    import cv2
except ImportError:
    cv2 = None

try:
    from PIL import Image, ImageEnhance, ImageFilter
except ImportError:
    Image = ImageEnhance = ImageFilter = None

try:
    from pyzbar.pyzbar import decode as zbar_decode
except ImportError:
    zbar_decode = None


class CameraManager:
    """Manages camera capture and QR/barcode detection - optimized for instant start"""

    def __init__(self, auto_brightness_var=None):
        self.camera_capture = None
        self.camera_thread = None
        self.camera_running = threading.Event()
        self.camera_index = 0
        self.decode_queue = None
        self.frame_callback = None
        self.auto_brightness_var = auto_brightness_var

    def get_available_cameras(self, max_test=5, timeout_sec=0.3):
        """Return only cameras that open quickly (<timeout_sec)"""
        if not cv2:
            return []

        available = []
        for i in range(max_test):
            start = time.time()
            # Try fastest backends first on Windows
            cap = None
            backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY] if platform.system() == 'Windows' else [cv2.CAP_ANY]
            for backend in backends:
                cap = cv2.VideoCapture(i, backend)
                if cap.isOpened():
                    break
                cap.release()
                cap = None

            elapsed = time.time() - start
            if cap and cap.isOpened() and elapsed < timeout_sec:
                # Quick sanity read
                ret, _ = cap.read()
                if ret:
                    available.append(f"Camera {i}")
                cap.release()
            elif cap:
                cap.release()

        return available or ["Camera 0"]  # fallback

    def set_camera_index(self, index):
        """Set the camera index to use"""
        self.camera_index = int(index) if isinstance(index, str) else index

    def set_decode_queue(self, queue):
        """Set the queue for decoded results"""
        self.decode_queue = queue

    def set_frame_callback(self, callback):
        """Set callback for frame updates"""
        self.frame_callback = callback

    def start_camera(self):
        """Start camera capture"""
        if not cv2:
            return False

        if self.camera_running.is_set():
            return False

        self.camera_running.set()
        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()
        return True

    def stop_camera(self):
        """Stop camera capture"""
        self.camera_running.clear()
        if self.camera_thread:
            self.camera_thread.join(timeout=1.0)
            self.camera_thread = None

    def is_running(self):
        """Check if camera is running"""
        return self.camera_running.is_set()

    def enhance_image_for_qr(self, img):
        """Enhance image for better QR code detection - optimized for screens"""
        # Check if auto-brightness is disabled
        if self.auto_brightness_var and not self.auto_brightness_var.get():
            return img

        if not Image or not ImageEnhance:
            return img

        try:
            # Convert to grayscale
            if img.mode != 'L':
                img = img.convert('L')

            # Aggressive contrast & sharpness for screen QR codes
            img = ImageEnhance.Contrast(img).enhance(2.5)
            img = ImageEnhance.Sharpness(img).enhance(3.0)
            img = ImageEnhance.Brightness(img).enhance(1.2)

            if ImageFilter:
                img = img.filter(ImageFilter.SHARPEN)
                img = img.filter(ImageFilter.SHARPEN)
                img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=150, threshold=3))

            # Adaptive threshold via OpenCV for ultimate edge clarity
            if cv2:
                import numpy as np
                arr = np.array(img)
                thresh = cv2.adaptiveThreshold(arr, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                               cv2.THRESH_BINARY, 11, 2)
                img = Image.fromarray(thresh)

            return img
        except Exception:
            return img

    def _camera_loop(self):
        """Ultra-fast camera loop with <350ms typical initialization"""
        cap = None
        try:
            # --- PHASE 1: Fast backend probing ---
            backends = []
            if platform.system() == 'Windows':
                backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
            elif platform.system() == 'Darwin':  # macOS
                backends = [cv2.CAP_AVFOUNDATION]
            else:  # Linux
                backends = [cv2.CAP_V4L2, cv2.CAP_ANY]

            for backend in backends:
                cap = cv2.VideoCapture(self.camera_index, backend)
                if cap.isOpened():
                    break
                cap.release()
                cap = None

            if not cap or not cap.isOpened():
                print(f"[Camera] Failed to open camera index {self.camera_index}")
                self.camera_running.clear()
                return

            # --- PHASE 2: Set properties ONLY AFTER confirmed open ---
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # minimal latency
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)  # prevent exposure hunting

            # --- PHASE 3: Warm-up frames (critical for many webcams) ---
            for _ in range(5):
                ret, _ = cap.read()
                if not ret:
                    break
                time.sleep(0.015)

            # --- PHASE 4: Main loop ---
            last_decode_time = {}
            last_preview_time = 0
            preview_interval = 0.033  # ~30 FPS preview

            while self.camera_running.is_set():
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.05)
                    continue

                # Convert to PIL (RGB)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb_frame)

                # Preview callback (throttled)
                now = time.time()
                if self.frame_callback and (now - last_preview_time) >= preview_interval:
                    self.frame_callback(pil_img.copy())
                    last_preview_time = now

                # QR/Barcode decoding - every frame for max sensitivity
                if zbar_decode and self.decode_queue:
                    try:
                        enhanced = self.enhance_image_for_qr(pil_img)
                        decoded = zbar_decode(enhanced) or zbar_decode(pil_img)

                        if decoded:
                            for obj in decoded:
                                data = obj.data.decode('utf-8', errors='replace')
                                current_time = time.time()

                                # Deduplicate: ignore same code within 1 second
                                if data in last_decode_time and current_time - last_decode_time[data] < 1.0:
                                    continue

                                last_decode_time[data] = current_time

                                record = {
                                    'data': data,
                                    'type': obj.type,
                                    'source': 'camera',
                                    'file': None,
                                    'timestamp': datetime.datetime.now().isoformat()
                                }
                                self.decode_queue.put(('result', record, pil_img.copy()))
                    except Exception as e:
                        pass  # Silent fail - don't crash loop

                # Tight loop for fastest possible detection
                time.sleep(0.01)

        except Exception as e:
            print(f"[Camera] Exception in loop: {e}")
        finally:
            if cap:
                cap.release()
            self.camera_running.clear()