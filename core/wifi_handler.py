"""
WiFi Handler Module
Handles WiFi QR code parsing and auto-connection
"""
import re
import subprocess
import platform
import tempfile
import os


class WiFiHandler:
    """Handles WiFi QR code detection and auto-connection"""
    
    @staticmethod
    def is_admin():
        """Check if running with administrator privileges (Windows)"""
        if platform.system() != 'Windows':
            return True  # Not applicable on non-Windows
        
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False  # Assume not admin if check fails
    
    @staticmethod
    def is_wifi_qr(data):
        """Check if the decoded data is a WiFi QR code"""
        if not data:
            return False
        # WiFi QR codes follow format: WIFI:T:<auth>;S:<ssid>;P:<password>;H:<hidden>;;
        return data.strip().upper().startswith('WIFI:')
    
    @staticmethod
    def parse_wifi_qr(data):
        """
        Parse WiFi QR code data
        Returns: dict with 'ssid', 'password', 'auth', 'hidden' or None if invalid
        """
        if not WiFiHandler.is_wifi_qr(data):
            return None
        
        try:
            # Remove WIFI: prefix
            wifi_data = data.strip()[5:]
            
            # Parse fields
            result = {
                'ssid': None,
                'password': None,
                'auth': 'WPA',  # Default
                'hidden': False
            }
            
            # Extract SSID
            ssid_match = re.search(r'S:([^;]*);', wifi_data)
            if ssid_match:
                result['ssid'] = WiFiHandler._unescape_wifi_string(ssid_match.group(1))
            
            # Extract Password
            password_match = re.search(r'P:([^;]*);', wifi_data)
            if password_match:
                result['password'] = WiFiHandler._unescape_wifi_string(password_match.group(1))
            
            # Extract Auth Type
            auth_match = re.search(r'T:([^;]*);', wifi_data)
            if auth_match:
                result['auth'] = auth_match.group(1).upper()
            
            # Extract Hidden flag
            hidden_match = re.search(r'H:([^;]*);', wifi_data)
            if hidden_match:
                result['hidden'] = hidden_match.group(1).upper() == 'TRUE'
            
            # SSID is required
            if not result['ssid']:
                return None
            
            return result
            
        except Exception as e:
            print(f"Error parsing WiFi QR: {e}")
            return None
    
    @staticmethod
    def _unescape_wifi_string(s):
        r"""Unescape WiFi QR code string (handles \, ;, : and ")"""
        if not s:
            return s
        # Replace escaped characters
        s = s.replace('\\\\', '\x00')  # Temporary placeholder
        s = s.replace('\\;', ';')
        s = s.replace('\\:', ':')
        s = s.replace('\\"', '"')
        s = s.replace('\x00', '\\')  # Restore backslash
        return s
    
    @staticmethod
    def connect_to_wifi(ssid, password, auth='WPA'):
        """
        Connect to WiFi network
        Returns: (success: bool, message: str)
        """
        system = platform.system()
        
        if system == 'Windows':
            return WiFiHandler._connect_windows(ssid, password, auth)
        elif system == 'Darwin':  # macOS
            return WiFiHandler._connect_macos(ssid, password)
        elif system == 'Linux':
            return WiFiHandler._connect_linux(ssid, password, auth)
        else:
            return False, f"Unsupported platform: {system}"
    
    @staticmethod
    def _connect_windows(ssid, password, auth):
        """Connect to WiFi on Windows using netsh"""
        try:
            # Map auth types to Windows authentication
            auth_map = {
                'WPA': 'WPA2PSK',
                'WPA2': 'WPA2PSK',
                'WEP': 'open',
                'NOPASS': 'open',
                '': 'open'
            }
            
            windows_auth = auth_map.get(auth.upper(), 'WPA2PSK')
            encryption = 'AES' if 'WPA' in auth.upper() else 'WEP' if auth.upper() == 'WEP' else 'none'
            
            # Create XML profile
            if password:
                xml_content = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>{windows_auth}</authentication>
                <encryption>{encryption}</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
            <sharedKey>
                <keyType>passPhrase</keyType>
                <protected>false</protected>
                <keyMaterial>{password}</keyMaterial>
            </sharedKey>
        </security>
    </MSM>
</WLANProfile>'''
            else:
                # Open network (no password)
                xml_content = f'''<?xml version="1.0"?>
<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1">
    <name>{ssid}</name>
    <SSIDConfig>
        <SSID>
            <name>{ssid}</name>
        </SSID>
    </SSIDConfig>
    <connectionType>ESS</connectionType>
    <connectionMode>auto</connectionMode>
    <MSM>
        <security>
            <authEncryption>
                <authentication>open</authentication>
                <encryption>none</encryption>
                <useOneX>false</useOneX>
            </authEncryption>
        </security>
    </MSM>
</WLANProfile>'''
            
            # Save XML to temp file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False) as f:
                xml_path = f.name
                f.write(xml_content)
            
            try:
                # Add profile
                cmd_add = f'netsh wlan add profile filename="{xml_path}"'
                result_add = subprocess.run(cmd_add, shell=True, capture_output=True, text=True)
                
                if result_add.returncode != 0:
                    # Check if it's a permission error
                    if "access is denied" in result_add.stderr.lower() or "access is denied" in result_add.stdout.lower():
                        return False, "Access denied. Please run the application as Administrator.\n\nRight-click the app → 'Run as administrator'"
                    
                    # Profile might exist, try to delete and re-add
                    subprocess.run(f'netsh wlan delete profile name="{ssid}"', shell=True, capture_output=True)
                    result_add = subprocess.run(cmd_add, shell=True, capture_output=True, text=True)
                    
                    if result_add.returncode != 0:
                        error_msg = result_add.stderr or result_add.stdout
                        if "access is denied" in error_msg.lower():
                            return False, "Access denied. Please run the application as Administrator.\n\nRight-click the app → 'Run as administrator'"
                        return False, f"Failed to add WiFi profile: {error_msg}"
                
                # Connect to network
                cmd_connect = f'netsh wlan connect name="{ssid}"'
                result_connect = subprocess.run(cmd_connect, shell=True, capture_output=True, text=True)
                
                if result_connect.returncode == 0:
                    return True, f"Successfully connected to {ssid}"
                else:
                    error_msg = result_connect.stderr or result_connect.stdout
                    # Check for common errors
                    if "network is not available" in error_msg.lower():
                        return False, f"Network '{ssid}' is not in range or not broadcasting."
                    elif "access is denied" in error_msg.lower():
                        return False, "Access denied. Please run the application as Administrator."
                    else:
                        return False, f"Failed to connect: {error_msg.strip()}"
                    
            finally:
                # Clean up temp file
                try:
                    os.unlink(xml_path)
                except:
                    pass
                    
        except Exception as e:
            return False, f"Windows connection error: {str(e)}"
    
    @staticmethod
    def _connect_macos(ssid, password):
        """Connect to WiFi on macOS using networksetup"""
        try:
            # Get the Wi-Fi interface name (usually en0)
            cmd_interface = "networksetup -listallhardwareports | awk '/Wi-Fi/{getline; print $2}'"
            result = subprocess.run(cmd_interface, shell=True, capture_output=True, text=True)
            interface = result.stdout.strip() or 'en0'
            
            # Connect to network
            if password:
                cmd = f'networksetup -setairportnetwork {interface} "{ssid}" "{password}"'
            else:
                cmd = f'networksetup -setairportnetwork {interface} "{ssid}"'
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, f"Successfully connected to {ssid}"
            else:
                return False, f"Failed to connect: {result.stderr or 'Unknown error'}"
                
        except Exception as e:
            return False, f"macOS connection error: {str(e)}"
    
    @staticmethod
    def _connect_linux(ssid, password, auth):
        """Connect to WiFi on Linux using nmcli"""
        try:
            # Try using nmcli (NetworkManager)
            if password:
                cmd = f'nmcli device wifi connect "{ssid}" password "{password}"'
            else:
                cmd = f'nmcli device wifi connect "{ssid}"'
            
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, f"Successfully connected to {ssid}"
            else:
                # Try alternative method with nmcli
                if password:
                    cmd_alt = f'nmcli dev wifi connect "{ssid}" password "{password}" name "{ssid}"'
                    result_alt = subprocess.run(cmd_alt, shell=True, capture_output=True, text=True)
                    if result_alt.returncode == 0:
                        return True, f"Successfully connected to {ssid}"
                
                return False, f"Failed to connect: {result.stderr or result.stdout}"
                
        except Exception as e:
            return False, f"Linux connection error: {str(e)}"
    
    @staticmethod
    def get_wifi_info_string(wifi_data):
        """Get a formatted string describing the WiFi network"""
        if not wifi_data:
            return None
        
        ssid = wifi_data.get('ssid', 'Unknown')
        auth = wifi_data.get('auth', 'Unknown')
        has_password = bool(wifi_data.get('password'))
        hidden = wifi_data.get('hidden', False)
        
        info = f"📶 WiFi Network: {ssid}\n"
        info += f"🔒 Security: {auth}"
        if not has_password and auth.upper() in ['NOPASS', '', 'OPEN']:
            info += " (Open Network)"
        info += "\n"
        if hidden:
            info += "👁️ Hidden Network\n"
        
        return info
