# BITalino EEG Logger

A comprehensive EEG data acquisition system for BITalino devices with real-time visualization, multiple export formats, and web interface. Features **dual connection modes** for maximum compatibility.

## 🚀 Features

- **Dual Connection System**: Direct serial + OpenSignals integration
- Real-time EEG signal visualization
- Multiple export formats (CSV, HDF5, EDF)
- Web interface for remote control
- Device profile management
- Custom session naming
- Responsive GUI with progress tracking

## 📋 Requirements

- Python 3.7+
- BITalino (r)evolution device
- **OpenSignals (r)evolution software** (download from BITalino website)
- Required Python packages (see requirements.txt)

## 🔧 Installation

1. **Install OpenSignals**:
   - Download from [BITalino website](https://www.bitalino.com/en/software)
   - Install OpenSignals (r)evolution.app

2. **Setup Python Environment**:
   ```bash
   git clone <repository-url>
   cd "EEG Logger"
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   ```bash
   python3 main.py
   ```

## 🎯 Connection Methods

The system automatically tries two connection methods:

### Method 1: Direct Serial (Preferred)
- Connects directly to BITalino via Bluetooth serial
- Faster, lower latency
- Works with compatible BITalino firmware

### Method 2: OpenSignals Integration (Fallback)
- Uses OpenSignals software as data source
- Works with ALL BITalino models
- More reliable for newer devices

## 📖 Usage Guide

### 🔌 Initial Setup

1. **Power on your BITalino device**
2. **Pair via Bluetooth**:
   - macOS: System Settings → Bluetooth → Pair BITalino-XX-XX
   - Wait for "Paired" status

### 🖥️ Using the Application

#### Connection Tab:
1. **Enter device info**:
   - Serial Port: `/dev/tty.BITalino-XX-XX` (replace XX-XX with your device ID)
   - MAC Address: `XX:XX:XX:XX:XX:XX` (if using MAC connection)
   - Sampling Rate: `1000` Hz (recommended)

2. **Click "Connect"**:
   - System will try direct serial first
   - If that fails, switches to OpenSignals mode
   - Status shows which method is active

#### If Using OpenSignals Mode:
When connected via OpenSignals, you'll see additional instructions:

1. **Open OpenSignals app**
2. **In OpenSignals**:
   - Device → BITalino → Connect
   - Set sampling rate to match your app setting (1000 Hz)
   - Enable channels you want to record (usually channels 0,1 for EEG)
   - Click "Start" to begin acquisition

3. **Return to EEG Logger app**:
   - Channels and settings should match OpenSignals
   - Start recording normally

#### Recording Tab:
1. **Configure recording**:
   - Duration: How long to record (seconds)
   - Channels: `0,1` (for EEG on analog channels A0, A1)

2. **Start Recording**:
   - Click "Start Recording"
   - Watch real-time visualization
   - Timer shows elapsed/total time

3. **Stop Recording**:
   - Click "Stop Recording" or wait for auto-stop
   - Data is automatically stored

#### Data Management Tab:
1. **Export Options**:
   - Session Name: Custom name for your recording
   - Format: CSV (recommended), HDF5, or EDF
   - Directory: Where to save files

2. **Export Data**:
   - Click "Export Data"
   - Files saved with timestamp and session name

#### Device Profiles Tab:
- **Save profiles** for quick setup
- **Load profiles** for repeated experiments
- **Delete unused profiles**

#### Web Interface Tab (Optional):
- **Start Web Server** for remote control
- **Access via browser** at localhost:5000
- **Remote start/stop recording**

## 🔍 Troubleshooting

### ❌ "No data received from device"

**For Direct Serial Mode:**
1. Ensure BITalino shows "Connected" (not just "Paired") in Bluetooth settings
2. Try different serial port paths:
   - `/dev/tty.BITalino-XX-XX-DevB`
   - `/dev/tty.BITalino-XX-XX`
3. Power cycle the BITalino device
4. Re-pair Bluetooth connection

**For OpenSignals Mode:**
1. Verify OpenSignals can connect to your BITalino
2. Start acquisition in OpenSignals before recording in EEG Logger
3. Ensure sampling rates match between both applications
4. Check that export directory exists in OpenSignals settings

### ⚠️ Connection Issues

1. **Device not found**:
   - Check BITalino is powered on
   - Verify Bluetooth pairing
   - Try forgetting and re-pairing device

2. **OpenSignals not launching**:
   - Ensure OpenSignals is installed in `/Applications/`
   - Try launching OpenSignals manually first
   - Check macOS permissions for OpenSignals

3. **No data in exports**:
   - Verify channels are correctly configured
   - Check that recording actually started (timer moving)
   - Ensure sufficient recording duration

### 🔧 Advanced Troubleshooting

Run diagnostic scripts:
```bash
# Test direct serial connection
python3 test_bitalino_connection.py

# Test unified interface
python3 unified_bitalino_interface.py

# Test OpenSignals integration
python3 opensignals_interface.py
```

## 📁 File Structure

```
EEG Logger/
├── main.py                          # Main GUI application
├── unified_bitalino_interface.py    # Dual connection system
├── bitalino_interface.py           # Direct serial communication
├── opensignals_interface.py        # OpenSignals integration
├── data_manager.py                 # Data export functionality
├── web_server.py                   # Web interface server
├── test_*.py                       # Diagnostic tools
└── requirements.txt                # Python dependencies
```

## 🎓 Best Practices

### For EEG Recording:
1. **Electrode Placement**: Follow standard EEG electrode positioning
2. **Skin Preparation**: Clean skin, use conductive gel if needed
3. **Sampling Rate**: Use 1000 Hz for EEG (captures up to 500 Hz frequencies)
4. **Recording Duration**: Start with short tests (10-30 seconds)
5. **Artifact Reduction**: Minimize movement during recording

### For Data Quality:
1. **Check Signal**: Monitor real-time visualization for artifacts
2. **Baseline Recording**: Record 5-10 seconds of quiet baseline first
3. **Multiple Sessions**: Use device profiles for consistent setup
4. **Export Immediately**: Save data right after recording

### For Research Use:
1. **Session Notes**: Use descriptive session names
2. **Metadata**: Export includes timestamp, settings, and parameters
3. **Multiple Formats**: Export to both CSV (analysis) and EDF (clinical)
4. **Backup**: Keep copies of important recordings

## 🔗 Additional Resources

- [BITalino Documentation](https://www.bitalino.com/en/learn)
- [OpenSignals User Manual](https://www.bitalino.com/en/software)
- [EEG Signal Processing Guide](https://github.com/BITalinoWorld/python-notebooks)

## 🆘 Support

If you encounter issues:
1. Check this troubleshooting guide
2. Run diagnostic scripts
3. Check BITalino/OpenSignals documentation
4. Verify hardware is functioning with OpenSignals first