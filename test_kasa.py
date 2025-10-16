#!/usr/bin/env python3
"""
Test script for Kasa smart plug connection
Run this first to verify your smart plug is accessible
"""

from kasa_controller import KasaController, test_kasa_connection

# address = "192.168.0.21"
address = "192.168.0.214"

def main():
    print("Testing Kasa Smart Plug Connection")
    print("=" * 40)
    
    # Test connection
    if test_kasa_connection(address):
        print("\n✓ Connection successful! Your smart plug is ready.")
        print("\nYou can now run the voice assistant with:")
        print("python voice_assistant.py")
    else:
        print("\n✗ Connection failed!")
        print("\nTroubleshooting:")
        print("1. Make sure your smart plug is connected to WiFi")
        print("2. Check that the IP address 192.168.0.21 is correct")
        print("3. Ensure your computer and smart plug are on the same network")
        print("4. Try using the Kasa app to verify the plug is working")

if __name__ == "__main__":
    main()
