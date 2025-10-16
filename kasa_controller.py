#!/usr/bin/env python3
"""
Kasa Smart Plug Controller
Handles communication with TP-Link Kasa smart plugs
"""

import socket
import json
import time
import struct

class KasaController:
    def __init__(self, ip_address, port=9999):
        self.ip = ip_address
        self.port = port
        
    def encrypt(self, string):
        """Encrypt string using Kasa's encryption method"""
        key = 171
        result = struct.pack('>I', len(string))
        for i in string.encode('utf-8'):
            a = key ^ i
            key = a
            result += bytes([a])
        return result
    
    def decrypt(self, string):
        """Decrypt string using Kasa's decryption method"""
        key = 171
        result = ""
        for i in string:
            a = key ^ i
            key = i
            result += chr(a)
        return result
    
    def send_command(self, command):
        """Send command to Kasa device"""
        try:
            # Create socket connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            print(f"Attempting to connect to {self.ip}:{self.port}...")
            sock.connect((self.ip, self.port))
            print("✓ Connected to Kasa device")
            
            # Encrypt and send command
            command_json = json.dumps(command)
            print(f"Sending command: {command_json}")
            encrypted_command = self.encrypt(command_json)
            sock.send(encrypted_command)
            print("✓ Command sent")
            
            # Receive response
            response = sock.recv(4096)
            print(f"Received {len(response)} bytes")
            sock.close()
            
            if len(response) == 0:
                print("✗ No response received")
                return None
            
            # Decrypt response
            decrypted_response = self.decrypt(response)
            print(f"Decrypted response: {decrypted_response}")
            
            if not decrypted_response.strip():
                print("✗ Empty response after decryption")
                return None
            
            # Find the JSON part (skip any binary prefix)
            json_start = decrypted_response.find('{')
            if json_start == -1:
                print("✗ No JSON found in response")
                return None
            
            json_response = decrypted_response[json_start:]
            
            # Find the end of the JSON (look for the last closing brace)
            json_end = json_response.rfind('}')
            if json_end != -1:
                json_response = json_response[:json_end + 1]
            
            print(f"Extracted JSON: {json_response}")
            
            # Parse the JSON
            parsed_json = json.loads(json_response)
            
            # If the response is missing the outer "system" wrapper, add it
            if "system" not in parsed_json and "get_sysinfo" in parsed_json:
                parsed_json = {"system": parsed_json}
            
            return parsed_json
            
        except socket.timeout:
            print(f"✗ Connection timeout to {self.ip}:{self.port}")
            return None
        except socket.error as e:
            print(f"✗ Socket error: {e}")
            return None
        except json.JSONDecodeError as e:
            print(f"✗ JSON decode error: {e}")
            print(f"Raw response: {decrypted_response}")
            return None
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return None
    
    def get_info(self):
        """Get device information"""
        command = {
            "system": {
                "get_sysinfo": {}
            }
        }
        return self.send_command(command)
    
    def turn_on(self):
        """Turn on the smart plug"""
        command = {
            "system": {
                "set_relay_state": {
                    "state": 1
                }
            }
        }
        result = self.send_command(command)
        return result is not None
    
    def turn_off(self):
        """Turn off the smart plug"""
        command = {
            "system": {
                "set_relay_state": {
                    "state": 0
                }
            }
        }
        result = self.send_command(command)
        return result is not None
    
    def get_state(self):
        """Get current state of the smart plug"""
        info = self.get_info()
        if info and "system" in info and "get_sysinfo" in info["system"]:
            sysinfo = info["system"]["get_sysinfo"]
            return sysinfo.get("relay_state", 0) == 1
        return False

# Test function
def test_kasa_connection(ip_address):
    """Test connection to Kasa device"""
    controller = KasaController(ip_address)
    
    print(f"Testing connection to Kasa device at {ip_address}...")
    
    # Get device info
    info = controller.get_info()
    if info:
        print("✓ Connection successful!")
        if "system" in info and "get_sysinfo" in info["system"]:
            sysinfo = info["system"]["get_sysinfo"]
            print(f"Device: {sysinfo.get('alias', 'Unknown')}")
            print(f"Model: {sysinfo.get('model', 'Unknown')}")
            print(f"Current state: {'ON' if controller.get_state() else 'OFF'}")
        return True
    else:
        print("✗ Connection failed!")
        return False

if __name__ == "__main__":
    # Test the Kasa controller
    test_kasa_connection("192.168.0.21")
