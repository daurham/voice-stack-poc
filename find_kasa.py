#!/usr/bin/env python3
"""
Kasa Device Discovery Script
Scans the local network to find Kasa smart plugs
"""

import socket
import threading
import time
from kasa_controller import KasaController

def scan_ip(ip, results):
    """Test if a Kasa device is at the given IP"""
    try:
        controller = KasaController(ip)
        info = controller.get_info()
        if info:
            results.append(ip)
            print(f"✓ Found Kasa device at {ip}")
            if "system" in info and "get_sysinfo" in info["system"]:
                sysinfo = info["system"]["get_sysinfo"]
                print(f"  Device: {sysinfo.get('alias', 'Unknown')}")
                print(f"  Model: {sysinfo.get('model', 'Unknown')}")
    except:
        pass  # Silently continue if device not found

def discover_kasa_devices():
    """Scan local network for Kasa devices"""
    print("Scanning network for Kasa devices...")
    print("This may take a few minutes...")
    
    # Get local IP to determine network range
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    except:
        local_ip = "192.168.1.1"  # Default fallback
    finally:
        s.close()
    
    # Extract network prefix (e.g., 192.168.1 from 192.168.1.100)
    network_prefix = ".".join(local_ip.split(".")[:-1])
    
    print(f"Scanning network: {network_prefix}.x")
    
    results = []
    threads = []
    
    # Scan common IP ranges
    for i in range(1, 255):
        ip = f"{network_prefix}.{i}"
        thread = threading.Thread(target=scan_ip, args=(ip, results))
        thread.start()
        threads.append(thread)
        
        # Limit concurrent threads
        if len(threads) >= 50:
            for t in threads:
                t.join()
            threads = []
    
    # Wait for remaining threads
    for thread in threads:
        thread.join()
    
    if results:
        print(f"\n✓ Found {len(results)} Kasa device(s):")
        for ip in results:
            print(f"  - {ip}")
        print(f"\nUpdate your voice_assistant.py with: {results[0]}")
    else:
        print("\n✗ No Kasa devices found on the network")
        print("\nTroubleshooting:")
        print("1. Make sure your smart plug is connected to WiFi")
        print("2. Ensure your computer and smart plug are on the same network")
        print("3. Try using the Kasa app to verify the plug is working")
        print("4. Check if the plug's IP address changed")

if __name__ == "__main__":
    discover_kasa_devices()
