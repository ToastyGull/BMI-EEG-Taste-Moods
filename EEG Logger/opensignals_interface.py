#!/usr/bin/env python3
"""
BITalino Data Collection via OpenSignals Integration
Since direct serial commands aren't working, this approach:
1. Uses OpenSignals to handle BITalino communication
2. Monitors OpenSignals export files for real-time data
3. Provides the same interface as direct serial
"""

import os
import time
import pandas as pd
import numpy as np
from pathlib import Path
import subprocess
import glob

class OpenSignalsBITalinoInterface:
    """BITalino interface via OpenSignals software"""
    
    def __init__(self):
        self.connected = False
        self.is_acquiring = False
        self.sampling_rate = 1000
        self.channels = []
        self.opensignals_path = "/Applications/OpenSignals (r)evolution.app"
        self.data_directory = os.path.expanduser("~/Documents/OpenSignals")
        self.current_session = None
        
    def connect(self, address, sampling_rate=1000):
        """Connect via OpenSignals software"""
        print(f"🔗 Connecting to BITalino via OpenSignals...")
        
        # Check if OpenSignals is installed
        if not os.path.exists(self.opensignals_path):
            print("❌ OpenSignals not found! Please install OpenSignals (r)evolution")
            return False
            
        # Launch OpenSignals if not running
        try:
            # Check if OpenSignals is already running
            result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
            if 'OpenSignals' not in result.stdout:
                print("🚀 Launching OpenSignals...")
                subprocess.Popen(['open', self.opensignals_path])
                time.sleep(3)
            
            # Create data directory if it doesn't exist
            os.makedirs(self.data_directory, exist_ok=True)
            
            self.connected = True
            self.sampling_rate = sampling_rate
            print("✅ OpenSignals launched - please connect your BITalino in the app")
            print("   1. In OpenSignals: Device → BITalino → Connect")
            print("   2. Configure your channels and sampling rate")
            print("   3. Start acquisition in OpenSignals")
            return True
            
        except Exception as e:
            print(f"❌ Failed to launch OpenSignals: {e}")
            return False
    
    def start_acquisition(self, channels):
        """Start monitoring OpenSignals data"""
        if not self.connected:
            print("❌ Not connected - run connect() first")
            return
            
        self.channels = channels
        self.is_acquiring = True
        print(f"📊 Monitoring OpenSignals data for channels {channels}")
        print("   Start recording in OpenSignals app now!")
        
    def read_data(self, num_samples):
        """Read data from OpenSignals export files"""
        if not self.is_acquiring:
            return None
            
        try:
            # Look for recent OpenSignals files
            search_pattern = os.path.join(self.data_directory, "*.txt")
            files = glob.glob(search_pattern)
            
            if not files:
                print("⚠️ No OpenSignals data files found")
                return None
                
            # Get the most recent file
            latest_file = max(files, key=os.path.getctime)
            
            # Check if file was modified recently (within last 10 seconds)
            if time.time() - os.path.getmtime(latest_file) > 10:
                print("⚠️ No recent OpenSignals data")
                return None
                
            # Read the data
            try:
                data = pd.read_csv(latest_file, sep='\t', header=None)
                if len(data) >= num_samples:
                    # Return the last num_samples rows for the requested channels
                    selected_data = data.iloc[-num_samples:, self.channels].values
                    print(f"✅ Read {len(selected_data)} samples from OpenSignals")
                    return selected_data
                else:
                    print(f"⚠️ Only {len(data)} samples available, need {num_samples}")
                    return data.iloc[:, self.channels].values
                    
            except Exception as parse_error:
                print(f"❌ Error parsing OpenSignals file: {parse_error}")
                return None
                
        except Exception as e:
            print(f"❌ Error reading OpenSignals data: {e}")
            return None
    
    def stop_acquisition(self):
        """Stop monitoring"""
        self.is_acquiring = False
        print("✅ Stopped monitoring OpenSignals data")
        print("   You can stop recording in OpenSignals app")
    
    def disconnect(self):
        """Disconnect"""
        self.is_acquiring = False
        self.connected = False
        print("✅ Disconnected from OpenSignals interface")
    
    def set_led(self, on):
        """LED control not available via OpenSignals"""
        pass
    
    def get_device_info(self):
        """Get device info"""
        if self.connected:
            return {
                'version': 'OpenSignals Integration',
                'sampling_rate': self.sampling_rate,
                'channels': self.channels,
                'connected': True
            }
        return None


# Test the interface
if __name__ == "__main__":
    print("🔗 Testing OpenSignals BITalino Interface")
    print("=" * 50)
    
    interface = OpenSignalsBITalinoInterface()
    
    if interface.connect('/dev/tty.BITalino-78-E7', 1000):
        print("\n✅ Interface ready!")
        print("\nNext steps:")
        print("1. In OpenSignals app: Connect to your BITalino")
        print("2. Start recording")
        print("3. Run this test again to read data")
        
        # Test data reading
        interface.start_acquisition([0, 1])
        time.sleep(2)
        
        data = interface.read_data(10)
        if data is not None:
            print(f"✅ Successfully read data: {data.shape}")
        else:
            print("ℹ️  No data yet - start recording in OpenSignals")
            
        interface.stop_acquisition()
        interface.disconnect()