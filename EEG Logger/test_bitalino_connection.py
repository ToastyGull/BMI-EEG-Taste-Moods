#!/usr/bin/env python3
"""
BITalino Connection Troubleshooting Script
Run this to diagnose and test your BITalino connection
"""

import sys
import time
import serial
import subprocess

PORT = '/dev/tty.BITalino-78-E7'
MAC = '0C:43:14:24:78:E7'

print("="*60)
print("BITalino Connection Troubleshooter")
print("="*60)

# Step 1: Check if port exists
print("\n[1/5] Checking if serial port exists...")
try:
    import os
    if os.path.exists(PORT):
        print(f"   ✅ Port exists: {PORT}")
    else:
        print(f"   ❌ Port not found: {PORT}")
        print("   → Make sure BITalino is paired in Bluetooth settings")
        sys.exit(1)
except Exception as e:
    print(f"   ❌ Error: {e}")
    sys.exit(1)

# Step 2: Check Bluetooth pairing
print("\n[2/5] Checking Bluetooth pairing status...")
try:
    result = subprocess.run(
        ['system_profiler', 'SPBluetoothDataType'],
        capture_output=True,
        text=True,
        timeout=5
    )
    if 'BITalino-78-E7' in result.stdout:
        print("   ✅ BITalino is paired")
        if 'Connected: Yes' in result.stdout:
            print("   ✅ BITalino is actively connected")
        else:
            print("   ⚠️  BITalino is paired but not connected")
            print("   → Try: System Preferences → Bluetooth → Click 'Connect' on BITalino")
    else:
        print("   ❌ BITalino not found in Bluetooth devices")
except Exception as e:
    print(f"   ⚠️  Could not check Bluetooth status: {e}")

# Step 3: Test raw serial port access
print("\n[3/5] Testing raw serial port access...")
try:
    ser = serial.Serial(PORT, baudrate=115200, timeout=1)
    print(f"   ✅ Can open serial port")
    time.sleep(0.5)
    print(f"   Bytes available: {ser.in_waiting}")
    ser.close()
except Exception as e:
    print(f"   ❌ Cannot open serial port: {e}")
    sys.exit(1)

# Step 4: Test BITalino library import
print("\n[4/5] Testing BITalino library...")
try:
    import bitalino
    print("   ✅ BITalino library imported")
except ImportError:
    print("   ❌ BITalino library not installed")
    print("   → Run: pip install bitalino")
    sys.exit(1)

# Step 5: Attempt BITalino connection
print("\n[5/5] Attempting BITalino connection...")
print("   This may take up to 10 seconds...")
print("   If your BITalino has a button, press it now!")

try:
    import bitalino
    device = bitalino.BITalino(PORT, timeout=10)
    print("   ✅ BITalino connected successfully!")
    
    try:
        version = device.version()
        print(f"   ✅ Firmware version: {version}")
    except:
        print("   ⚠️  Could not read version (but connection OK)")
    
    print("\n   Testing data acquisition...")
    device.start(1000, [0, 1])
    time.sleep(0.1)
    data = device.read(10)
    print(f"   ✅ Read data: shape={data.shape}")
    device.stop()
    device.close()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("   Your BITalino is working correctly.")
    print("   You can now use it in the EEG Logger application.")
    print("="*60)
    
except Exception as e:
    print(f"   ❌ Connection failed: {e}")
    print("\n" + "="*60)
    print("❌ CONNECTION FAILED")
    print("\nTroubleshooting steps:")
    print("1. In System Preferences → Bluetooth:")
    print("   - Find 'BITalino-78-E7'")
    print("   - Click 'Connect' (not just paired)")
    print("   - Wait for 'Connected' status")
    print("\n2. Power cycle your BITalino:")
    print("   - Turn it OFF")
    print("   - Wait 5 seconds")
    print("   - Turn it ON")
    print("   - Run this script again immediately")
    print("\n3. If it has a button, press it to wake it up")
    print("\n4. Try disconnecting and reconnecting Bluetooth on your Mac")
    print("="*60)
    sys.exit(1)
