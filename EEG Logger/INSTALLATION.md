# BITalino EEG Recorder - Installation Instructions

## System Requirements
- Python 3.7 or higher
- macOS, Windows, or Linux
- BITalino (r)evolution device

## Installation Steps

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Alternative Installation (individual packages)
```bash
# Core packages
pip install bitalino pyserial numpy matplotlib flask

# Data export formats
pip install h5py pyedflib

# For Bluetooth on Windows/Linux (optional)
pip install pybluez
```

### 3. macOS Specific Setup
No additional setup required. The application uses serial port communication.

### 4. Windows/Linux Bluetooth Setup (if using Bluetooth)
- Install Bluetooth drivers
- Pair BITalino device before running application

## Running the Application

### Desktop GUI Application
```bash
python main.py
```

### Web Interface Only
```bash
python web_server.py
```
Then open http://localhost:5000 in your browser.

## Usage Instructions

### Connection
1. For macOS: Use serial port format `/dev/tty.BITalino-XX-XX-DevB`
2. For Windows/Linux: Use MAC address `XX:XX:XX:XX:XX:XX`
3. Select sampling rate (10, 100, or 1000 Hz)
4. Click Connect

### Recording
1. Set recording duration (5-3600 seconds)
2. Enter session notes
3. Click Start Recording
4. LED on BITalino will illuminate during recording
5. Real-time EEG signals displayed
6. Recording stops automatically or click Stop

### Data Export
1. Select export format:
   - CSV: Comma-separated values with metadata
   - HDF5: Hierarchical data format (.h5)
   - EDF: European Data Format
   - All Formats: Export in all available formats
2. Choose export directory
3. Click Export Data

## File Formats

### CSV Export
- `EEG_Recording_YYYYMMDD_HHMMSS.csv`: Raw data
- `EEG_Recording_YYYYMMDD_HHMMSS_metadata.json`: Session metadata

### HDF5 Export (.h5)
- Compressed data storage
- Includes all metadata and channel information
- Compatible with MATLAB, Python, R

### EDF Export
- Standard format for EEG data
- Compatible with medical software
- Includes proper channel labeling and metadata

## Troubleshooting

### Connection Issues
- Ensure BITalino is powered on
- Check device address format
- Try different sampling rates
- On macOS, verify serial port path in System Information

### Import Errors
- Install missing packages: `pip install <package_name>`
- For EDF support: `pip install pyedflib`
- For HDF5 support: `pip install h5py`

### Recording Issues
- Check device connection
- Ensure sufficient disk space
- Try lower sampling rates if performance issues occur

## Technical Notes

### LED Control
- LED turns ON when recording starts
- LED turns OFF when recording stops
- Uses BITalino trigger command: `device.trigger([0,0,1,0])`

### Data Processing
- Real-time filtering and visualization
- Automatic artifact detection in simulation mode
- Multi-channel support (up to 6 analog channels)

### Web Interface
- Local server at http://localhost:5000
- Accessible from other devices on network
- Same functionality as desktop application

## Support
- Check BITalino documentation: https://support.pluxbiosignals.com/
- GitHub issues for software problems
- Hardware support: PLUX Biosignals
