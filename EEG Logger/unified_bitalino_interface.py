#!/usr/bin/env python3
"""
Modified BITalino Interface with OpenSignals fallback
This provides a unified interface that tries direct serial first,
then falls back to OpenSignals integration
"""

from bitalino_interface import BITalinoInterface
from opensignals_interface import OpenSignalsBITalinoInterface
import time

class UnifiedBITalinoInterface:
    """Unified interface that tries direct serial, then OpenSignals"""
    
    def __init__(self):
        self.direct_interface = BITalinoInterface()
        self.opensignals_interface = OpenSignalsBITalinoInterface()
        self.active_interface = None
        self.mode = None
        
    def connect(self, address, sampling_rate=1000):
        """Try direct serial first, then OpenSignals"""
        print("🔗 Attempting BITalino connection...")
        
        # Try direct serial first
        print("   Trying direct serial...")
        if self.direct_interface.connect(address, sampling_rate):
            # Test if device actually responds
            self.direct_interface.start_acquisition([0, 1])
            time.sleep(0.5)
            test_data = self.direct_interface.read_data(5)
            self.direct_interface.stop_acquisition()
            
            if test_data is not None and len(test_data) > 0:
                print("✅ Direct serial connection working!")
                self.active_interface = self.direct_interface
                self.mode = "direct_serial"
                return True
            else:
                print("⚠️  Direct serial connected but no data received")
                self.direct_interface.disconnect()
        
        # Fall back to OpenSignals
        print("   Falling back to OpenSignals...")
        if self.opensignals_interface.connect(address, sampling_rate):
            print("✅ OpenSignals interface ready!")
            print("   📋 INSTRUCTIONS:")
            print("   1. In OpenSignals app: Device → BITalino → Connect")
            print("   2. Set sampling rate to", sampling_rate, "Hz")
            print("   3. Enable channels you want to record")
            print("   4. Click 'Start' in OpenSignals")
            print("   5. Then start recording in this application")
            
            self.active_interface = self.opensignals_interface
            self.mode = "opensignals"
            return True
        
        print("❌ Both connection methods failed")
        return False
    
    def start_acquisition(self, channels):
        """Start acquisition with active interface"""
        if self.active_interface:
            return self.active_interface.start_acquisition(channels)
        return False
    
    def read_data(self, num_samples):
        """Read data from active interface"""
        if self.active_interface:
            return self.active_interface.read_data(num_samples)
        return None
    
    def stop_acquisition(self):
        """Stop acquisition"""
        if self.active_interface:
            return self.active_interface.stop_acquisition()
    
    def disconnect(self):
        """Disconnect from active interface"""
        if self.active_interface:
            result = self.active_interface.disconnect()
            self.active_interface = None
            self.mode = None
            return result
        return True
    
    def set_led(self, on):
        """LED control (only works with direct serial)"""
        if self.active_interface and self.mode == "direct_serial":
            return self.active_interface.set_led(on)
    
    def get_device_info(self):
        """Get device info"""
        if self.active_interface:
            info = self.active_interface.get_device_info()
            if info:
                info['connection_mode'] = self.mode
            return info
        return None
    
    @property
    def connected(self):
        """Check if connected"""
        return self.active_interface is not None and getattr(self.active_interface, 'connected', False)
    
    @property
    def is_acquiring(self):
        """Check if acquiring"""
        return self.active_interface is not None and getattr(self.active_interface, 'is_acquiring', False)


# Test the unified interface
if __name__ == "__main__":
    print("🔗 Testing Unified BITalino Interface")
    print("=" * 50)
    
    interface = UnifiedBITalinoInterface()
    
    if interface.connect('/dev/tty.BITalino-78-E7', 1000):
        print(f"\n✅ Connected via: {interface.mode}")
        
        info = interface.get_device_info()
        if info:
            print(f"Device info: {info}")
        
        # Test data acquisition
        interface.start_acquisition([0, 1])
        time.sleep(2)
        
        data = interface.read_data(10)
        if data is not None:
            print(f"✅ Data received: {data.shape}")
        else:
            print("ℹ️  No data received")
            
        interface.stop_acquisition()
        interface.disconnect()
    else:
        print("❌ Connection failed")