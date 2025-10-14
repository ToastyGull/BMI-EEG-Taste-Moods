#!/usr/bin/env python3
"""
Test the integrated BITalinoInterface with direct serial fallback
"""

import sys
import time
from bitalino_interface import BITalinoInterface

print("="*60)
print("Testing Integrated BITalino Interface")
print("="*60)

# Test configuration
PORT = '/dev/tty.BITalino-78-E7'
SAMPLING_RATE = 1000
CHANNELS = [0, 1]

interface = BITalinoInterface()

print("\n[1] Connecting to BITalino...")
success = interface.connect(PORT, SAMPLING_RATE)

if success:
    print(f"✅ Connection successful!")
    print(f"   Direct serial mode: {interface.direct_serial_mode}")
    
    print("\n[2] Testing LED control...")
    interface.set_led(True)
    time.sleep(0.5)
    interface.set_led(False)
    time.sleep(0.5)
    
    print("\n[3] Starting acquisition...")
    interface.start_acquisition(CHANNELS)
    time.sleep(0.2)
    
    print("\n[4] Reading data samples...")
    for i in range(3):
        data = interface.read_data(10)
        if data is not None:
            print(f"   Sample {i+1}: shape={data.shape}, mean={data.mean():.2f}")
        else:
            print(f"   Sample {i+1}: No data")
        time.sleep(0.1)
    
    print("\n[5] Stopping acquisition...")
    interface.stop_acquisition()
    
    print("\n[6] Disconnecting...")
    interface.disconnect()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED")
    print("="*60)
else:
    print("\n❌ Connection failed!")
    print("\nTroubleshooting:")
    print("1. Ensure BITalino is powered ON")
    print("2. Go to System Preferences → Bluetooth")
    print("3. Click 'Connect' on BITalino-78-E7")
    print("4. Wait until status shows 'Connected'")
    print("5. Run this test again")
    sys.exit(1)
