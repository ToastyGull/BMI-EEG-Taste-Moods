# BITalino EEG Logger - File Structure

## 📁 Core Application Files

### **main.py** - Main GUI Application
- Primary tkinter interface
- Handles all user interactions
- Manages recording workflow
- Integrates all components

### **unified_bitalino_interface.py** - Connection Manager
- Dual connection system (Direct Serial + OpenSignals)
- Automatically tries best connection method
- Unified interface for both connection types
- Primary hardware abstraction layer

### **bitalino_interface.py** - Direct Serial Communication
- Direct Bluetooth serial communication
- Low-level BITalino protocol implementation
- Used by unified interface as first option
- Hardware-specific command handling

### **opensignals_interface.py** - OpenSignals Integration
- Integration with OpenSignals software
- File-based data monitoring
- Used by unified interface as fallback
- Compatible with all BITalino models

### **data_manager.py** - Data Export & Management
- Multiple format support (CSV, HDF5, EDF)
- Metadata generation
- File naming and organization
- Export workflow management

### **web_server.py** - Web Interface
- Flask-based local web server
- Remote control capabilities
- Browser-based interface
- API endpoints for external control

## 📋 Configuration Files

### **requirements.txt** - Python Dependencies
- All required Python packages
- Version specifications
- Installation instructions

### **start_eeg_logger.sh** - Quick Start Script
- Automated startup sequence
- Dependency checking
- User-friendly launcher

### **INSTALLATION.md** - Technical Setup Guide
- Installation instructions
- System requirements
- Setup procedures

### **README.md** - User Manual
- Complete usage guide
- Troubleshooting information
- Best practices
- Feature documentation

## 🎯 Clean Architecture

This directory now contains only **actively used, functional files**:

✅ **All files are imported and used**
✅ **No redundant code**
✅ **No test scripts or deprecated files**
✅ **Clear separation of concerns**
✅ **Minimal, focused codebase**

## 🚀 Ready for Production

The codebase is now clean, efficient, and ready for:
- User deployment
- Further development
- Code maintenance
- Version control commits