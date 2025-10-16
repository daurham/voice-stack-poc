#!/usr/bin/env python3
"""
Simple test to verify Kasa JSON parsing
"""

from kasa_controller import KasaController

def test_simple():
    # Test with the discovered devices
    devices = ["192.168.0.44", "192.168.0.250"]
    
    for ip in devices:
        print(f"\nTesting device at {ip}:")
        controller = KasaController(ip)
        
        # Test get_info
        info = controller.get_info()
        if info:
            print("✓ get_info() successful")
            if "system" in info and "get_sysinfo" in info["system"]:
                sysinfo = info["system"]["get_sysinfo"]
                print(f"  Device: {sysinfo.get('alias', 'Unknown')}")
                print(f"  Model: {sysinfo.get('model', 'Unknown')}")
                print(f"  Current state: {'ON' if controller.get_state() else 'OFF'}")
                
                # Test turning off and on
                print("  Testing turn_off()...")
                if controller.turn_off():
                    print("  ✓ Turned OFF successfully")
                else:
                    print("  ✗ Failed to turn OFF")
                
                print("  Testing turn_on()...")
                if controller.turn_on():
                    print("  ✓ Turned ON successfully")
                else:
                    print("  ✗ Failed to turn ON")
        else:
            print("✗ get_info() failed")

if __name__ == "__main__":
    test_simple()
