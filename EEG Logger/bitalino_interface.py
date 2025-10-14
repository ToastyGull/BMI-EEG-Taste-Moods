#!/usr/bin/env python3
"""
BITalino Interface Module
Hardware communication and control for BITalino (r)evolution
"""

import numpy as np
import time
try:
    import bitalino
except ImportError:
    print("Warning: BITalino library not installed. Using simulation mode.")
    bitalino = None

class BITalinoInterface:
    """Interface for BITalino (r)evolution device communication"""

    def __init__(self):
        self.device = None
        self.connected = False
        self.sampling_rate = 1000
        self.channels = []
        self.simulation_mode = bitalino is None

    def connect(self, address, sampling_rate=1000):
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

            self.device = bitalino.BITalino()
            self.device.open(address, sampling_rate)
            self.connected = True
            self.sampling_rate = sampling_rate

            # Test connection by getting version
            version = self.device.version()
            print(f"Connected to BITalino version: {version}")

            return True

        except Exception as e:
            print(f"Connection failed: {e}")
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

        self.device.start(channels)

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
            # For BITalino (r)evolution, use single boolean value or array
            if hasattr(self.device, 'trigger'):
                # Method 1: Try with array format [D0, D1, D2, D3]
                # LED is typically controlled by D3 (fourth digital output)
                trigger_state = [0, 0, 0, 1 if on else 0]
                self.device.trigger(trigger_state)
                print(f"LED {'ON' if on else 'OFF'} - trigger method")
            else:
                # Alternative method if trigger is not available
                print(f"LED control not available on this device")
        except Exception as e:
            print(f"LED control error: {e}")
            # Try alternative LED control method
            try:
                # Some BITalino versions use direct PWM or state commands
                if hasattr(self.device, 'pwm'):
                    self.device.pwm(255 if on else 0)  # Full brightness or off
                    print(f"LED {'ON' if on else 'OFF'} - PWM method")
            except Exception as e2:
                print(f"Alternative LED control also failed: {e2}")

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

    # Test connection
    if interface.connect("SIMULATION", 1000):
        print("Connection test successful")

        # Test LED control
        interface.set_led(True)
        time.sleep(1)
        interface.set_led(False)

        # Test data acquisition
        interface.start_acquisition([0, 1])
        data = interface.read_data(100)
        print(f"Generated data shape: {data.shape}")
        interface.stop_acquisition()

        # Disconnect
        interface.disconnect()
    else:
        print("Connection test failed")
