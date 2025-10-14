#!/bin/bash
# BITalino EEG Logger Quick Start Script

echo "🧠 BITalino EEG Logger - Quick Start"
echo "=================================="

# Check if OpenSignals is installed
if [ ! -d "/Applications/OpenSignals (r)evolution.app" ]; then
    echo "⚠️  WARNING: OpenSignals not found!"
    echo "   Please install OpenSignals (r)evolution from:"
    echo "   https://www.bitalino.com/en/software"
    echo ""
fi

# Check Python dependencies
echo "Checking Python dependencies..."
python3 -c "
import tkinter, numpy, matplotlib, serial, pandas
print('✅ All dependencies available')
" 2>/dev/null || {
    echo "❌ Missing dependencies. Installing..."
    pip3 install -r requirements.txt
}

echo ""
echo "🚀 Starting BITalino EEG Logger..."
echo ""
echo "Connection Tips:"
echo "1. Power on your BITalino device"
echo "2. Pair via Bluetooth (System Settings → Bluetooth)"
echo "3. Use serial port: /dev/tty.BITalino-XX-XX"
echo "4. If direct serial fails, app will use OpenSignals integration"
echo ""

# Launch the application
python3 main.py