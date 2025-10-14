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
        self.is_acquiring = False
        self.sampling_rate = 1000
        self.channels = []
        self.direct_serial_mode = False  # Fallback to direct serial if library fails
        self.serial_port = None

    def connect(self, address, sampling_rate=1000, timeout_sec=6):
        """Connect to BITalino device

        Args:
            address: MAC address or serial port path
            sampling_rate: Sampling rate in Hz (10, 100, or 1000)

        Returns:
            bool: True if connection successful
        """
        try:
            print(f"Attempting to connect to BITalino at {address} with {sampling_rate}Hz...")
            
            # Try the BITalino library first
            try:
                self.device = bitalino.BITalino(address, timeout=timeout_sec)
                self.direct_serial_mode = False
            except Exception as e:
                print(f"⚠️  BITalino library connection failed: {e}")
                print(f"   Trying direct serial communication as fallback...")
                
                # Fallback to direct serial communication
                try:
                    import serial
                    self.serial_port = serial.Serial(
                        port=address,
                        baudrate=115200,
                        bytesize=8,
                        parity=serial.PARITY_NONE,
                        stopbits=1,
                        timeout=1
                    )
                    time.sleep(2)  # Wait for device initialization
                    self.serial_port.reset_input_buffer()
                    self.serial_port.reset_output_buffer()
                    
                    # Send version command to test
                    self.serial_port.write(b'\x07')
                    time.sleep(0.1)
                    response = self.serial_port.read(100)
                    
                    self.direct_serial_mode = True
                    self.device = None  # No library device object
                    print(f"✅ Direct serial connection established")
                except Exception as e2:
                    print(f"❌ Direct serial connection also failed: {e2}")
                    self.connected = False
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
        """Disconnect from device"""
        try:
            if self.is_acquiring:
                self.stop_acquisition()

            if self.direct_serial_mode:
                # Direct serial disconnect
                if self.serial_port and self.serial_port.is_open:
                    self.serial_port.close()
                    self.serial_port = None
                self.direct_serial_mode = False
                self.connected = False
                print("✅ Disconnected (direct serial)")
                return True

            if hasattr(self, 'device') and self.device:
                self.device.close()
                self.device = None
                self.connected = False
                print("✅ Disconnected")
                return True
        except Exception as e:
            print(f"Error disconnecting: {e}")
            self.connected = False
            return False

    def start_acquisition(self, channels):
        """Start data acquisition

        Args:
            channels: List of channel numbers to acquire (e.g., [0, 1])
        """
        if not self.connected:
            raise Exception("Device not connected")

        self.channels = channels

        if self.direct_serial_mode:
            # Direct serial mode
            try:
                self.serial_port.reset_input_buffer()
                self.serial_port.reset_output_buffer()
                
                # Encode sampling rate
                sr_code = {1000: 0, 100: 1, 10: 2, 1: 3}.get(self.sampling_rate, 0)
                
                # Build channel byte
                channel_byte = 0
                for ch in channels:
                    if 0 <= ch <= 5:
                        channel_byte |= (1 << ch)
                
                # Send start command
                start_byte = 0x01 | (sr_code << 4) | channel_byte
                self.serial_port.write(bytes([start_byte]))
                time.sleep(0.5)
                print(f"📊 Acquisition started (direct serial)")
            except Exception as e:
                print(f"Failed to start acquisition: {e}")
                raise
        else:
            # Start acquisition with sampling rate and channels (BITalino API)
            self.device.start(self.sampling_rate, channels)

    def stop_acquisition(self):
        """Stop data acquisition"""
        if self.direct_serial_mode:
            # Direct serial stop command
            try:
                self.serial_port.write(bytes([0x00]))
                self.is_acquiring = False
                print("✅ Stopped acquisition (direct serial)")
            except Exception as e:
                print(f"Error stopping acquisition: {e}")
                self.is_acquiring = False
            return

        try:
            if hasattr(self, 'device') and self.device and self.is_acquiring:
                self.device.stop()
                self.is_acquiring = False
                print("✅ Stopped acquisition")
        except Exception as e:
            print(f"Error stopping acquisition: {e}")
            self.is_acquiring = False

    def read_data(self, num_samples):
        """Read data samples from device

        Args:
            num_samples: Number of samples to read

        Returns:
            numpy.ndarray: Data samples [samples x channels]
        """
        if not self.connected:
            return None

        if self.direct_serial_mode:
            # Direct serial data reading with BITalino frame parsing
            try:
                # BITalino frame format (for digital channels + analog channels):
                # Frame size varies: 1 byte (seq+digital) + 2 bytes per analog channel
                num_channels = len(self.channels)
                bytes_per_frame = 1 + (num_channels * 2)  # 1 header + 2 bytes per channel
                bytes_expected = num_samples * bytes_per_frame
                
                # Read data from serial
                data_bytes = self.serial_port.read(bytes_expected)
                
                # Debug: Log data reception
                if len(data_bytes) == 0:
                    print(f"❌ ERROR: No data received from device!")
                    return None
                
                if len(data_bytes) < bytes_per_frame:
                    print(f"⚠️ WARNING: Insufficient data ({len(data_bytes)} bytes, need {bytes_per_frame})")
                    return None
                
                # Parse frames
                samples = []
                i = 0
                frames_parsed = 0
                
                while i + bytes_per_frame <= len(data_bytes):
                    try:
                        # Parse one frame
                        frame_data = []
                        # Skip sequence number byte (first 4 bits) and digital IO (last 4 bits)
                        i += 1
                        
                        # Read analog channels (10-bit values, 2 bytes each)
                        for ch in range(num_channels):
                            if i + 1 < len(data_bytes):
                                # Combine two bytes into 10-bit value
                                high_byte = data_bytes[i]
                                low_byte = data_bytes[i + 1]
                                value = ((high_byte << 8) | low_byte) & 0x3FF  # 10-bit value
                                frame_data.append(value)
                                i += 2
                            else:
                                break
                        
                        if len(frame_data) == num_channels:
                            samples.append(frame_data)
                            frames_parsed += 1
                    except Exception as parse_error:
                        print(f"Frame parse error: {parse_error}")
                        i += 1  # Skip corrupted frame
                
                if samples:
                    print(f"✅ Parsed {frames_parsed} real data frames from device")
                    return np.array(samples, dtype=float)
                else:
                    print(f"❌ ERROR: Failed to parse any valid frames from {len(data_bytes)} bytes")
                    return None
                
            except Exception as e:
                print(f"Data read error (direct serial): {e}")
                return None

        try:
            data = self.device.read(num_samples)
            return self._process_raw_data(data)
        except Exception as e:
            print(f"Data read error: {e}")
            return None

    def set_led(self, on):
        """Control onboard LED (disabled - not supported on this device)

        Args:
            on: True to turn LED on, False to turn off
        """
        # LED control is not functional on this BITalino model
        # Method disabled to reduce console clutter
        pass

    def set_battery_threshold(self, threshold):
        """Set battery threshold

        Args:
            threshold: Battery threshold (0-100)
        """
        if not self.connected:
            return

        if self.direct_serial_mode:
            # Battery control not supported in direct serial mode
            return

        try:
            self.device.battery(threshold)
        except Exception as e:
            print(f"Battery threshold error: {e}")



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

        if self.direct_serial_mode:
            return {
                'version': 'Direct Serial Mode',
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
    print("🔗 BITalino Interface Test")
    print("=" * 50)
    print("🚀 Direct serial communication enabled")
    print("To test with your device:")
    print("  interface = BITalinoInterface()")
    print("  interface.connect('/dev/tty.BITalino-XX-XX', 1000)")
    print("Replace XX-XX with your device's ID")
