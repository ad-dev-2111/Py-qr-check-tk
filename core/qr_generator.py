"""
QR Code Generator Module
Handles QR code generation with preview
"""
import os
import platform
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

try:
    import qrcode
except ImportError:
    qrcode = None

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None

from config.constants import COLORS
from utils.helpers import get_windows_theme, safe_clipboard_copy


class QRGenerator:
    """QR Code generator with GUI"""
    
    @staticmethod
    def open_generator(root, status_bar):
        """Open QR code generator dialog"""
        if not qrcode:
            messagebox.showerror("QRCode Required", 
                               "qrcode library required.\n\nInstall with: pip install qrcode[pil]")
            return
        
        dialog = tk.Toplevel(root)
        dialog.title("QR Code Generator")
        dialog.geometry("600x700")
        dialog.transient(root)
        
        colors = COLORS[get_windows_theme() or 'dark']
        dialog.configure(bg=colors['bg'])
        
        # Input frame
        input_frame = ttk.LabelFrame(dialog, text="Content", padding=12)
        input_frame.pack(fill='both', expand=True, padx=12, pady=12)
        
        ttk.Label(input_frame, text="Enter text or URL:").pack(anchor='w', pady=(0, 4))
        
        text_widget = ScrolledText(input_frame, height=8, font=('Segoe UI', 10))
        text_widget.pack(fill='both', expand=True, pady=(0, 8))
        
        # Options
        options_frame = ttk.Frame(input_frame)
        options_frame.pack(fill='x', pady=8)
        
        ttk.Label(options_frame, text="Size (px):").pack(side='left')
        size_var = tk.IntVar(value=512)
        size_spin = tk.Spinbox(options_frame, from_=128, to=2048, increment=64, 
                              textvariable=size_var, width=10)
        size_spin.pack(side='left', padx=8)
        
        ttk.Label(options_frame, text="Error Correction:").pack(side='left', padx=(16, 4))
        ec_var = tk.StringVar(value='M')
        ec_combo = ttk.Combobox(options_frame, textvariable=ec_var, 
                               values=['L', 'M', 'Q', 'H'], state='readonly', width=8)
        ec_combo.pack(side='left')
        
        # Preview
        preview_frame = ttk.LabelFrame(dialog, text="Preview", padding=12)
        preview_frame.pack(fill='both', expand=True, padx=12, pady=(0, 12))
        
        preview_canvas = tk.Canvas(preview_frame, width=400, height=400, 
                                  bg=colors['surface'], highlightthickness=0)
        preview_canvas.pack()
        
        preview_img_ref = [None]
        
        def generate_qr():
            content = text_widget.get('1.0', 'end').strip()
            if not content:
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
                img = img.resize((size_var.get(), size_var.get()), Image.LANCZOS)
                
                # Show preview
                preview_size = 380
                preview = img.copy()
                preview.thumbnail((preview_size, preview_size))
                
                photo = ImageTk.PhotoImage(preview)
                preview_canvas.delete('all')
                preview_canvas.create_image(200, 200, image=photo)
                preview_img_ref[0] = photo
                
                return img
            except Exception as e:
                messagebox.showerror("Generation Error", f"Failed to generate QR: {e}")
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
                    status_bar.set_status(f"QR code saved: {filepath}", 'success')
        
        def copy_qr():
            img = generate_qr()
            if img:
                temp_path = os.path.join(os.getcwd(), 'qr_temp.png')
                img.save(temp_path)
                
                # Try to copy image to clipboard (Windows)
                try:
                    if platform.system() == 'Windows':
                        from io import BytesIO
                        output = BytesIO()
                        img.convert('RGB').save(output, 'BMP')
                        data = output.getvalue()[14:]
                        output.close()
                        
                        import win32clipboard
                        win32clipboard.OpenClipboard()
                        win32clipboard.EmptyClipboard()
                        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
                        win32clipboard.CloseClipboard()
                        
                        status_bar.set_status("QR code copied to clipboard", 'success')
                    else:
                        safe_clipboard_copy(temp_path)
                        status_bar.set_status(f"QR saved to {temp_path}", 'success')
                except:
                    safe_clipboard_copy(temp_path)
                    status_bar.set_status(f"QR saved to {temp_path}", 'success')
        
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(fill='x', padx=12, pady=(0, 12))
        
        ttk.Button(btn_frame, text="🔄 Generate", command=generate_qr).pack(side='left', padx=4)
        ttk.Button(btn_frame, text="💾 Save", command=save_qr).pack(side='left', padx=4)
        ttk.Button(btn_frame, text="📋 Copy", command=copy_qr).pack(side='left', padx=4)
        ttk.Button(btn_frame, text="Close", command=dialog.destroy).pack(side='right', padx=4)
        
        # Auto-generate on text change
        text_widget.bind('<KeyRelease>', lambda e: generate_qr())
