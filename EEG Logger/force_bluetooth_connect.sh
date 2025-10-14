#!/bin/bash
# BITalino Bluetooth Connection Script
# This forces an active Bluetooth connection to wake up the device

echo "🔵 BITalino Connection Helper"
echo "=============================="

DEVICE_MAC="0C:43:14:24:78:E7"
DEVICE_NAME="BITalino-78-E7"

echo "Step 1: Checking current Bluetooth status..."
system_profiler SPBluetoothDataType | grep -A 10 "$DEVICE_NAME"

echo ""
echo "Step 2: Attempting to connect via Bluetooth..."
# Use blueutil if available, or manual system connection
if command -v blueutil &> /dev/null; then
    echo "Using blueutil..."
    blueutil --connect "$DEVICE_MAC"
else
    echo "⚠️  blueutil not found"
    echo "Please manually:"
    echo "1. Open System Settings → Bluetooth"
    echo "2. Click 'Connect' on $DEVICE_NAME"
    echo "3. Wait for 'Connected' status"
    echo "4. Run this script again"
    read -p "Press Enter after connecting..."
fi

echo ""
echo "Step 3: Verifying connection..."
sleep 2
system_profiler SPBluetoothDataType | grep -A 5 "$DEVICE_NAME"

echo ""
echo "Step 4: Testing serial communication..."
python3 << 'EOF'
import serial
import time

try:
    ser = serial.Serial('/dev/tty.BITalino-78-E7', 115200, timeout=2)
    print("✅ Serial port opened")
    
    # Send version command
    ser.write(bytes([0x07]))
    time.sleep(0.5)
    response = ser.read(100)
    
    if response:
        print(f"✅ Device responded! ({len(response)} bytes)")
        print("🎉 BITalino is now actively connected!")
    else:
        print("❌ Still no response - try reconnecting Bluetooth")
    
    ser.close()
except Exception as e:
    print(f"❌ Serial error: {e}")
EOF

echo ""
echo "Done! If device responded, run your EEG Logger now."