#!/usr/bin/env python3
"""
Quick test after connecting BITalino in Bluetooth settings
Run this IMMEDIATELY after clicking 'Connect' in System Settings
"""

import serial
import time

PORT = '/dev/tty.BITalino-78-E7'

print("="*60)
print("🔵 BITalino Active Connection Test")
print("="*60)
print("\n⚠️  Make sure you:")
print("   1. Opened System Settings → Bluetooth")
print("   2. Clicked 'Connect' on BITalino-78-E7")
print("   3. Saw status change to 'Connected'")
print("   4. Are running this within 30 seconds of connecting\n")

input("Press Enter when BITalino shows 'Connected'...")

print("\nOpening serial connection...")
ser = serial.Serial(PORT, 115200, timeout=2)
time.sleep(2)

ser.reset_input_buffer()
ser.reset_output_buffer()

# Test 1: Version query
print("\n[Test 1] Querying device version...")
ser.write(bytes([0x07]))
time.sleep(0.5)
version_response = ser.read(100)

if version_response:
    print(f"✅ Device responded! ({len(version_response)} bytes)")
    print(f"   Response: {version_response[:30]}")
else:
    print("❌ No version response")

# Test 2: Start acquisition
print("\n[Test 2] Starting acquisition...")
start_byte = 0x01 | (0 << 4) | 0b00000011  # 1000Hz, channels 0,1
ser.write(bytes([start_byte]))
time.sleep(0.5)

# Test 3: Read data
print("\n[Test 3] Reading data frames...")
for i in range(5):
    data = ser.read(100)
    if len(data) > 0:
        print(f"   Frame {i+1}: ✅ {len(data)} bytes - {data[:15].hex()}...")
    else:
        print(f"   Frame {i+1}: ❌ No data")
    time.sleep(0.2)

# Test 4: LED
print("\n[Test 4] LED test (watch device)...")
for i in range(3):
    ser.write(bytes([0xB3, 0b1000]))
    print(f"   ● LED ON")
    time.sleep(0.4)
    ser.write(bytes([0xB3, 0x00]))
    print(f"   ○ LED OFF")
    time.sleep(0.3)

print("\nStopping acquisition...")
ser.write(bytes([0x00]))
time.sleep(0.1)
ser.close()

print("\n" + "="*60)
print("✅ Test complete!")
print("="*60)
