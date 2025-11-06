# 📷 QR Code & Barcode Scanner

A modern, feature-rich QR code and barcode scanner application with Windows 11 Fluent Design UI, WiFi QR code support, and real-time camera scanning.

![Windows 11 UI](https://img.shields.io/badge/Windows%2011-Fluent%20Design-0078D4?logo=windows11)
![Python](https://img.shields.io/badge/Python-3.7+-3776AB?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

### 🎨 Modern Windows 11 UI
- **Fluent Design System** with Mica/Acrylic backdrop effects
- **Dark & Light Themes** with smooth transitions
- **Responsive Layout** optimized for 1400x900 resolution
- **Custom Windows 11-styled scrollbars** and buttons
- **Accent-based color system** matching Windows theme

### 📷 Advanced Camera Scanning
- **Real-time QR/Barcode Detection** with live camera preview
- **Multi-camera Support** (Camera 0 and Camera 1)
- **Auto-brightness Enhancement** for better QR detection
- **Async Camera Initialization** - no UI freezing
- **Optimized Performance** with DirectShow backend on Windows

### 🔐 WiFi QR Code Support
- **Automatic WiFi Connection** from QR codes
- **Support for WEP, WPA, WPA2** security types
- **Hidden SSID Support**
- **One-click connect** functionality

### 📊 QR Code Generation
- **Generate QR Codes** from any text
- **Custom Size & Error Correction** options
- **Save as PNG** with high quality
- **Real-time Preview** of generated codes

### 📝 Smart Features
- **Decode History** with timestamps
- **Export to CSV/JSON** for data analysis
- **Auto-copy Results** to clipboard
- **URL Auto-open** in browser
- **Batch Processing** from screenshots
- **Audio Feedback** on successful scan

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Webcam/Camera device
- Windows 10/11 (recommended for best UI experience)

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/ad-dev-2111/Py-qr-check-tk.git
cd Py-qr-check-tk
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Run the application:**
```bash
python main.py
```

### Quick Dependencies Install
If you encounter missing dependencies, the app will auto-prompt to install them:
- OpenCV (`opencv-python`)
- Pillow (`pillow`)
- pyzbar (`pyzbar`)
- qrcode (`qrcode`)
- win32mica (Windows 11 effects)

## 📖 Usage Guide

### Scanning QR Codes

1. **Select Camera:**
   - Choose between Camera 0 or Camera 1 from the dropdown
   - Click **▶️ Start Camera** to begin scanning

2. **Auto-Detection:**
   - Point your camera at any QR code or barcode
   - Results appear instantly in the **Decoded Results** panel
   - Audio feedback confirms successful scan

3. **Enhanced Detection:**
   - Enable **🔆 Auto Brightness** for better detection in low light
   - Enable **🔊 Audio Feedback** for scan confirmation

### Generating QR Codes

1. **Enter Content:**
   - Type or paste text in the input field
   - Supports URLs, plain text, WiFi credentials, etc.

2. **Customize:**
   - **Size:** 200px to 1000px
   - **Error Correction:** L (7%), M (15%), Q (25%), H (30%)

3. **Generate & Save:**
   - Click **Generate QR Code**
   - Preview appears in the canvas
   - Click **Save QR** to export as PNG

### WiFi QR Codes

**Format:**
```
WIFI:T:WPA;S:NetworkName;P:Password;H:false;;
```

**Supported Parameters:**
- `T:` - Security type (WPA, WEP, nopass)
- `S:` - Network SSID
- `P:` - Password
- `H:` - Hidden network (true/false)

**Auto-Connect:**
When a WiFi QR is scanned, click **Connect** to automatically join the network.

### History & Export

- **View History:** All scanned codes appear in the History panel with timestamps
- **Open Source:** Click to open URLs in your browser
- **Delete Entry:** Remove individual history items
- **Export Data:**
  - **CSV:** For spreadsheet analysis
  - **JSON:** For programmatic processing
- **Clear All:** Wipe entire history

## 🏗️ Project Structure

```
Py-qr-check-tk/
├── main.py                 # Application entry point
├── config/
│   ├── __init__.py
│   └── constants.py        # Design tokens, colors, spacing, fonts
├── core/
│   ├── __init__.py
│   ├── camera.py           # Camera management & frame processing
│   ├── decoder.py          # QR/Barcode decoding logic
│   ├── qr_generator.py     # QR code generation
│   └── wifi_handler.py     # WiFi QR parsing & connection
├── ui/
│   ├── __init__.py
│   ├── main_window.py      # Main application window
│   └── widgets.py          # Custom UI components
└── utils/
    ├── __init__.py
    ├── helpers.py          # Utility functions
    └── installer.py        # Dependency auto-installer
```

## ⚙️ Configuration

### Design Tokens (config/constants.py)

**Colors:**
- Dark Mode: Deep blacks with vibrant accents
- Light Mode: Clean whites with subtle shadows
- Accent: System-matched blue (#0078D4)

**Spacing Scale:**
- `xs`: 4px, `sm`: 8px, `md`: 12px
- `lg`: 16px, `xl`: 20px, `xxl`: 32px

**Typography:**
- Title: Segoe UI Semibold 14pt
- Body: Segoe UI Regular 10pt
- Code: Consolas 9pt

### Camera Settings

**Default Resolution:** 640x480 @ 30 FPS  
**Buffer Size:** 1 frame (low latency)  
**Backend:** DirectShow (Windows) / Default (Linux/Mac)

## 🔧 Advanced Features

### Auto-Brightness Algorithm
Enhances image contrast for better QR detection:
1. Convert to grayscale
2. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
3. Bilateral filtering for noise reduction
4. Adaptive thresholding

### Decode Queue System
Multi-threaded architecture:
- Camera thread captures frames
- Decoder thread processes QR codes
- UI thread updates display
- Queue-based communication prevents blocking

### Theme System
Dynamic theme switching:
- All widgets recursively updated
- Mica/Acrylic effects reapplied
- Custom ttk styles regenerated
- Smooth color transitions

## 🐛 Troubleshooting

### Camera Not Starting
- **Check permissions:** Ensure app has camera access
- **Try different camera:** Switch between Camera 0 and 1
- **Close other apps:** Camera might be in use by another program
- **Restart app:** Some cameras need a fresh connection

### QR Code Not Detected
- **Enable Auto-Brightness:** Improves detection in poor lighting
- **Hold steady:** Keep QR code in frame for 1-2 seconds
- **Clean lens:** Wipe camera for clearer image
- **Optimal distance:** 10-30cm from camera

### WiFi Connection Failed
- **Run as Administrator:** Required for WiFi profile creation
- **Check password:** Verify QR code has correct credentials
- **Network range:** Ensure WiFi network is in range
- **Security type:** WPA/WPA2 supported, WEP limited

### Mica Effect Not Showing
- **Windows 11 required:** Mica only available on Windows 11
- **DWM enabled:** Desktop Window Manager must be running
- **Restart app:** Theme effects applied after window renders

## 🛠️ Development

### Running from Source
```bash
# Install dev dependencies
pip install -r requirements.txt

# Run with debug output
python main.py
```

### Building Executable
```bash
# Install PyInstaller
pip install pyinstaller

# Build single-file executable
pyinstaller --onefile --windowed --icon=icon.ico main.py
```

### Adding New Features

**New UI Component:**
1. Create widget class in `ui/widgets.py`
2. Import in `ui/main_window.py`
3. Add to `build_ui()` method
4. Update `apply_theme()` for theme support

**New Decoder:**
1. Add function to `core/decoder.py`
2. Integrate in camera decode loop
3. Update result display logic

## 📦 Dependencies

### Core Libraries
- **opencv-python** (4.8+): Camera capture & image processing
- **pillow** (10.0+): Image manipulation & display
- **pyzbar** (0.1+): QR/Barcode decoding engine
- **qrcode** (7.4+): QR code generation

### Windows-Specific
- **win32mica**: Windows 11 Mica/Acrylic effects
- **pywin32**: WiFi connection management

### Built-in
- **tkinter**: GUI framework (included with Python)
- **threading**: Async operations
- **queue**: Inter-thread communication

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Fluent Design System** by Microsoft
- **pyzbar** library for robust QR decoding
- **OpenCV** community for computer vision tools
- **win32mica** for Windows 11 integration

## 📧 Contact

**Developer:** ad-dev-2111  
**Repository:** [github.com/ad-dev-2111/Py-qr-check-tk](https://github.com/ad-dev-2111/Py-qr-check-tk)

---

**Made with ❤️ using Python & Windows 11 Fluent Design**
