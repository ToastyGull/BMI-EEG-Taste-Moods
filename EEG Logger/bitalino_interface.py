#!/usr/bin/env python3
"""
BITalino Interface Module
Hardware communication and control for BITalino (r)evolution
"""

import numpy as np
import time
try:
    import bitalino
    print("BITalino library loaded successfully!")
except ImportError as e:
    print(f"Warning: BITalino library not installed ({e}). Using simulation mode.")
    bitalino = None
except Exception as e:
    print(f"Warning: BITalino library error ({e}). Using simulation mode.")
    bitalino = None

class BITalinoInterface:
    """Interface for BITalino (r)evolution device communication"""

    def __init__(self):
        self.device = None
        self.connected = False
        self.sampling_rate = 1000
        self.channels = []
        self.simulation_mode = bitalino is None

    def connect(self, address, sampling_rate=1000, timeout_sec=6):
        """Connect to BITalino device

        Args:
            address: MAC address or serial port path
            sampling_rate: Sampling rate in Hz (10, 100, or 1000)

        Returns:
            bool: True if connection successful
        """
        try:
            if self.simulation_mode:
                print(f"SIMULATION: Connecting to {address} at {sampling_rate}Hz")
                self.connected = True
                self.sampling_rate = sampling_rate
                return True

            # For real BITalino connection
            print(f"Attempting to connect to BITalino at {address} with {sampling_rate}Hz...")
            
            # Build the device with timeout parameter
            # The BITalino constructor itself can block, so pass timeout to it
            try:
                self.device = bitalino.BITalino(address, timeout=timeout_sec)
            except Exception as e:
                print(f"❌ Connection failed: {e}")
                self.connected = False
                self.device = None
                return False
            # Connection is established on initialization; no explicit open required
            # Store sampling rate for use during start_acquisition
            self.connected = True
            self.sampling_rate = sampling_rate

            # Test connection by getting version
            try:
                # Perform a quick version check in a short-lived thread to avoid hanging
                import threading
                ver_holder = {"v": None, "err": None}

                def _get_ver():
                    try:
                        ver_holder["v"] = self.device.version()
                    except Exception as e:
                        ver_holder["err"] = e

                vt = threading.Thread(target=_get_ver, daemon=True)
                vt.start()
                vt.join(timeout=2)
                if vt.is_alive():
                    print("✅ Connected to BITalino (version check timed out)")
                elif ver_holder["err"] is not None:
                    print(f"✅ Connected to BITalino (version read error: {ver_holder['err']})")
                else:
                    print(f"✅ Connected to BITalino version: {ver_holder['v']}")
            except Exception as _:
                print("✅ Connected to BITalino (version check not available)")

            return True

        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print(f"   Address: {address}")
            print(f"   Sampling rate: {sampling_rate}")
            print("   Make sure:")
            print("   1. BITalino device is powered on")
            print("   2. Device address is correct")
            print("   3. Device is not connected to other software")
            self.connected = False
            return False

    def disconnect(self):
        """Disconnect from BITalino device"""
        try:
            if self.simulation_mode:
                print("SIMULATION: Disconnecting from device")
                self.connected = False
                return

            if self.device and self.connected:
                self.device.close()
            self.connected = False
            self.device = None

        except Exception as e:
            print(f"Disconnection error: {e}")

    def start_acquisition(self, channels):
        """Start data acquisition

        Args:
            channels: List of channel numbers to acquire (e.g., [0, 1])
        """
        if not self.connected:
            raise Exception("Device not connected")

        self.channels = channels

        if self.simulation_mode:
            print(f"SIMULATION: Starting acquisition on channels {channels}")
            return

        # Start acquisition with sampling rate and channels (BITalino API)
        self.device.start(self.sampling_rate, channels)

    def stop_acquisition(self):
        """Stop data acquisition"""
        if not self.connected:
            return

        if self.simulation_mode:
            print("SIMULATION: Stopping acquisition")
            return

        if self.device:
            self.device.stop()

    def read_data(self, num_samples):
        """Read data samples from device

        Args:
            num_samples: Number of samples to read

        Returns:
            numpy.ndarray: Data samples [samples x channels]
        """
        if not self.connected:
            return None

        if self.simulation_mode:
            return self._generate_simulated_eeg(num_samples)

        try:
            data = self.device.read(num_samples)
            return self._process_raw_data(data)
        except Exception as e:
            print(f"Data read error: {e}")
            return None

    def set_led(self, on):
        """Control onboard LED

        Args:
            on: True to turn LED on, False to turn off
        """
        if not self.connected:
            return

        if self.simulation_mode:
            print(f"SIMULATION: LED {'ON' if on else 'OFF'}")
            return

        try:
            # BITalino LED control via trigger
            # Standard BITalino (r)evolution LED control
            if hasattr(self.device, 'trigger'):
                # LED is controlled by digital output - try different positions
                # Method 1: D3 (most common for LED)
                trigger_state = [0, 0, 0, 1 if on else 0]
                self.device.trigger(trigger_state)
                print(f"🔴 LED {'ON' if on else 'OFF'} - D3 trigger method")
            else:
                print("❌ LED control not available - no trigger method")
        except Exception as e:
            print(f"⚠️  LED control error with D3: {e}")
            # Try alternative positions
            try:
                # Method 2: Try D2 (some devices use this)
                trigger_state = [0, 0, 1 if on else 0, 0]
                self.device.trigger(trigger_state)
                print(f"🔴 LED {'ON' if on else 'OFF'} - D2 trigger method")
            except Exception as e2:
                try:
                    # Method 3: Try D1
                    trigger_state = [0, 1 if on else 0, 0, 0]
                    self.device.trigger(trigger_state)
                    print(f"🔴 LED {'ON' if on else 'OFF'} - D1 trigger method")
                except Exception as e3:
                    print(f"❌ All LED control methods failed: D3({e}), D2({e2}), D1({e3})")

    def set_battery_threshold(self, threshold):
        """Set battery threshold

        Args:
            threshold: Battery threshold (0-100)
        """
        if not self.connected or self.simulation_mode:
            return

        try:
            self.device.battery(threshold)
        except Exception as e:
            print(f"Battery threshold error: {e}")

    def _generate_simulated_eeg(self, num_samples):
        """Generate realistic EEG simulation data

        Args:
            num_samples: Number of samples to generate

        Returns:
            numpy.ndarray: Simulated EEG data
        """
        t = np.linspace(0, num_samples/self.sampling_rate, num_samples)
        num_channels = len(self.channels)

        # Generate multi-channel EEG-like signals
        data = np.zeros((num_samples, num_channels))

        for i in range(num_channels):
            # Create realistic EEG with multiple frequency components
            alpha = 50 * np.sin(2 * np.pi * 10 * t + i * np.pi/4)  # 10 Hz alpha
            beta = 25 * np.sin(2 * np.pi * 20 * t + i * np.pi/3)   # 20 Hz beta  
            theta = 30 * np.sin(2 * np.pi * 6 * t + i * np.pi/6)   # 6 Hz theta
            noise = 10 * np.random.randn(num_samples)               # Background noise

            # Add occasional artifacts
            if np.random.random() < 0.05:  # 5% chance of artifact
                artifact_start = np.random.randint(0, max(1, num_samples-50))
                artifact = 200 * np.exp(-np.arange(50)/10)
                if artifact_start + 50 < num_samples:
                    noise[artifact_start:artifact_start+50] += artifact

            data[:, i] = alpha + beta + theta + noise

        return data

    def _process_raw_data(self, raw_data):
        """Process raw data from BITalino

        Args:
            raw_data: Raw data array from device

        Returns:
            numpy.ndarray: Processed data [samples x channels]
        """
        if raw_data is None or len(raw_data) == 0:
            return np.array([])

        # BITalino raw data format: [SeqN, D0, D1, D2, D3, A0, A1, A2, A3, A4, A5]
        # Extract only the analog channels we're using
        num_samples = raw_data.shape[0]
        num_channels = len(self.channels)

        processed_data = np.zeros((num_samples, num_channels))

        for i, channel in enumerate(self.channels):
            if channel < 6:  # Analog channels A0-A5
                analog_col = 5 + channel  # Analog data starts at column 5
                if analog_col < raw_data.shape[1]:
                    # Convert to microvolts (approximate calibration)
                    processed_data[:, i] = (raw_data[:, analog_col] / 1024.0) * 3300 - 1650

        return processed_data

    def get_device_info(self):
        """Get device information"""
        if not self.connected:
            return None

        if self.simulation_mode:
            return {
                'version': 'Simulation Mode v1.0',
                'sampling_rate': self.sampling_rate,
                'channels': self.channels,
                'connected': True
            }

        try:
            version = self.device.version()
            return {
                'version': version,
                'sampling_rate': self.sampling_rate, 
                'channels': self.channels,
                'connected': True
            }
        except:
            return None

# Test the interface if run directly
if __name__ == "__main__":
    interface = BITalinoInterface()
    
    print("🔗 BITalino Interface Test")
    print("=" * 50)
    
    if interface.simulation_mode:
        print("⚠️  Running in SIMULATION mode")
        print("   To connect to real device:")
        print("   1. Make sure BITalino library is installed")
        print("   2. Power on your BITalino device")
        print("   3. Use correct device address:")
        print("      - macOS: /dev/tty.BITalino-XX-XX-DevB")
        print("      - MAC address: XX:XX:XX:XX:XX:XX")
        
        # Still test simulation for development
        if interface.connect("SIMULATION", 1000):
            print("\n✅ Simulation test successful")
            interface.set_led(True)
            time.sleep(0.5)
            interface.set_led(False)
            interface.disconnect()
    else:
        print("🚀 BITalino library is loaded - ready for real device!")
        print("   To test with your device, run:")
        print("   python -c \"")
        print("   from bitalino_interface import BITalinoInterface")
        print("   interface = BITalinoInterface()")
        print("   interface.connect('/dev/tty.BITalino-XX-XX-DevB', 1000)")
        print("   \"")
        print("\n   Replace XX-XX with your device's ID")
