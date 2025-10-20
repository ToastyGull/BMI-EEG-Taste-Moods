#!/usr/bin/env python3
"""
Data Manager Module
Handles export and management of EEG recording data in multiple formats
"""

import os
import csv
import json
import numpy as np
from datetime import datetime
import warnings

# Handle optional dependencies
try:
    import h5py
    HDF5_AVAILABLE = True
except ImportError:
    HDF5_AVAILABLE = False
    print("Warning: h5py not available. HDF5 export will be disabled.")

try:
    import pyedflib
    EDF_AVAILABLE = True
except ImportError:
    EDF_AVAILABLE = False
    print("Warning: pyedflib not available. EDF export will be disabled.")

class DataManager:
    """Manages EEG data export and file operations"""

    def __init__(self):
        self.session_counter = 0

    def export_data(self, data, notes, export_dir, export_format, sampling_rate, channels, session_name=None):
        """Export EEG data in specified format(s)

        Args:
            data: EEG data array [samples x channels]
            notes: Session notes text
            export_dir: Directory to save files
            export_format: Format to export ("CSV", "HDF5 (.h5)", "EDF", "All Formats")
            sampling_rate: Sampling rate in Hz
            channels: Channel configuration string
            session_name: Custom name for the recording session (optional)

        Returns:
            list: List of created file paths
        """
        if data is None or len(data) == 0:
            raise ValueError("No data to export")

        # Convert data to numpy array if needed
        if isinstance(data, list):
            data = np.array(data)

        # Generate base filename with timestamp and custom name
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if session_name and session_name.strip():
            # Clean session name (remove invalid file characters)
            clean_name = "".join(c for c in session_name.strip() if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_')
            base_filename = f"{clean_name}_{timestamp}"
        else:
            base_filename = f"EEG_Recording_{timestamp}"

        # Create metadata
        metadata = {
            'timestamp': timestamp,
            'sampling_rate': sampling_rate,
            'channels': channels,
            'duration_seconds': len(data) / sampling_rate,
            'num_samples': len(data),
            'notes': notes,
            'export_format': export_format
        }

        created_files = []

        # Export based on selected format
        if export_format == "All Formats":
            # Export in all available formats
            created_files.extend(self._export_csv(data, metadata, export_dir, base_filename))

            if HDF5_AVAILABLE:
                created_files.extend(self._export_hdf5(data, metadata, export_dir, base_filename))
            else:
                print("Skipping HDF5 export - h5py not available")

            if EDF_AVAILABLE:
                created_files.extend(self._export_edf(data, metadata, export_dir, base_filename))
            else:
                print("Skipping EDF export - pyedflib not available")

        elif export_format == "CSV":
            created_files.extend(self._export_csv(data, metadata, export_dir, base_filename))

        elif export_format == "HDF5 (.h5)":
            if HDF5_AVAILABLE:
                created_files.extend(self._export_hdf5(data, metadata, export_dir, base_filename))
            else:
                raise ImportError("h5py is required for HDF5 export. Install with: pip install h5py")

        elif export_format == "EDF":
            if EDF_AVAILABLE:
                created_files.extend(self._export_edf(data, metadata, export_dir, base_filename))
            else:
                raise ImportError("pyedflib is required for EDF export. Install with: pip install pyedflib")

        return created_files

    def _export_csv(self, data, metadata, export_dir, base_filename):
        """Export data to CSV format"""
        csv_file = os.path.join(export_dir, f"{base_filename}.csv")
        metadata_file = os.path.join(export_dir, f"{base_filename}_metadata.json")

        # Write data CSV
        with open(csv_file, 'w', newline='') as f:
            writer = csv.writer(f)

            # Write header
            channels = metadata['channels'].split(',')
            header = ['Sample'] + [f'Channel_{ch.strip()}' for ch in channels]
            writer.writerow(header)

            # Write data
            for i, row in enumerate(data):
                csv_row = [i] + list(row)
                writer.writerow(csv_row)

        # Write metadata JSON
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)

        return [csv_file, metadata_file]

    def _export_hdf5(self, data, metadata, export_dir, base_filename):
        """Export data to HDF5 format"""
        h5_file = os.path.join(export_dir, f"{base_filename}.h5")

        with h5py.File(h5_file, 'w') as f:
            # Create main data group
            eeg_group = f.create_group('EEG_Data')

            # Store signal data
            eeg_group.create_dataset('signals', data=data, compression='gzip')

            # Store metadata as attributes
            for key, value in metadata.items():
                if isinstance(value, str):
                    eeg_group.attrs[key] = value
                else:
                    eeg_group.attrs[key] = value

            # Create time axis
            time_axis = np.arange(len(data)) / metadata['sampling_rate']
            eeg_group.create_dataset('time', data=time_axis)

            # Store channel information
            channels = metadata['channels'].split(',')
            channel_names = [f'Channel_{ch.strip()}' for ch in channels]
            eeg_group.create_dataset('channel_names', 
                                   data=[name.encode('utf-8') for name in channel_names])

        return [h5_file]

    def _export_edf(self, data, metadata, export_dir, base_filename):
        """Export data to EDF format"""
        edf_file = os.path.join(export_dir, f"{base_filename}.edf")

        # Prepare channel information
        channels = metadata['channels'].split(',')
        n_channels = len(channels)

        # Create signal headers for each channel
        signal_headers = []
        for i, ch in enumerate(channels):
            signal_header = {
                'label': f'EEG_Ch{ch.strip()}',
                'dimension': 'uV',
                'sample_frequency': metadata['sampling_rate'],
                'physical_max': 1000.0,
                'physical_min': -1000.0,
                'digital_max': 32767,
                'digital_min': -32768,
                'prefilter': 'None',
                'transducer': 'BITalino EEG'
            }
            signal_headers.append(signal_header)

        # Create main header
        header = {
            'technician': 'BITalino',
            'recording_additional': 'EEG Recording',
            'patientname': 'Anonymous',
            'patient_additional': 'EEG Recording Session',
            'patientcode': f'Session_{metadata["timestamp"]}',
            'equipment': 'BITalino',
            'admincode': 'EEG001',
            'sex': 1,  # Changed from 'gender' to 'sex' and use integer (1=male, 0=female, -1=unknown)
            'startdate': datetime.now(),
            'birthdate': datetime(1900, 1, 1)  # Default birthdate
        }

        # Write EDF file
        try:
            with pyedflib.EdfWriter(edf_file, n_channels, file_type=pyedflib.FILETYPE_EDFPLUS) as writer:
                # Set headers
                writer.setHeader(header)
                writer.setSignalHeaders(signal_headers)

                # Write data (transpose to get channels as rows)
                data_transposed = data.T
                for i in range(n_channels):
                    writer.writePhysicalSamples(data_transposed[i])

        except Exception as e:
            # Fallback: create a simple EDF-compatible file
            print(f"EDF export error: {e}. Creating simplified EDF file.")
            self._create_simple_edf(data, metadata, edf_file)

        return [edf_file]

    def _create_simple_edf(self, data, metadata, edf_file):
        """Create a simplified EDF file when full export fails"""
        channels = metadata['channels'].split(',')
        n_channels = len(channels)

        # Use minimal EDF writer settings
        signal_headers = []
        for i, ch in enumerate(channels):
            signal_header = {
                'label': f'EEG{ch.strip()}',
                'dimension': 'uV',
                'sample_frequency': metadata['sampling_rate'],
                'physical_max': 1000,
                'physical_min': -1000,
                'digital_max': 32767,
                'digital_min': -32768,
                'prefilter': 'None',
                'transducer': 'BITalino EEG'
            }
            signal_headers.append(signal_header)

        with pyedflib.EdfWriter(edf_file, n_channels) as writer:
            writer.setSignalHeaders(signal_headers)

            # Write data
            for i in range(n_channels):
                if i < data.shape[1]:
                    writer.writePhysicalSamples(data[:, i])
                else:
                    # Pad with zeros if not enough channels
                    writer.writePhysicalSamples(np.zeros(len(data)))

    def load_csv_data(self, csv_file):
        """Load data from CSV file

        Args:
            csv_file: Path to CSV file

        Returns:
            tuple: (data, metadata)
        """
        data = []
        metadata = None

        # Load metadata if available
        metadata_file = csv_file.replace('.csv', '_metadata.json')
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)

        # Load data
        with open(csv_file, 'r') as f:
            reader = csv.reader(f)
            header = next(reader)  # Skip header

            for row in reader:
                # Skip sample number, take only channel data
                data_row = [float(x) for x in row[1:]]
                data.append(data_row)

        return np.array(data), metadata

    def load_hdf5_data(self, h5_file):
        """Load data from HDF5 file

        Args:
            h5_file: Path to HDF5 file

        Returns:
            tuple: (data, metadata)
        """
        if not HDF5_AVAILABLE:
            raise ImportError("h5py is required to load HDF5 files")

        with h5py.File(h5_file, 'r') as f:
            eeg_group = f['EEG_Data']
            data = eeg_group['signals'][:]

            # Extract metadata from attributes
            metadata = {}
            for key in eeg_group.attrs.keys():
                metadata[key] = eeg_group.attrs[key]

        return data, metadata

    def get_file_info(self, file_path):
        """Get information about a data file

        Args:
            file_path: Path to the file

        Returns:
            dict: File information
        """
        if not os.path.exists(file_path):
            return None

        file_ext = os.path.splitext(file_path)[1].lower()
        file_size = os.path.getsize(file_path)
        file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))

        info = {
            'path': file_path,
            'size_bytes': file_size,
            'size_mb': file_size / (1024 * 1024),
            'modified': file_mtime,
            'format': file_ext
        }

        # Try to get specific format info
        try:
            if file_ext == '.csv':
                data, metadata = self.load_csv_data(file_path)
                info.update({
                    'num_samples': len(data),
                    'num_channels': data.shape[1] if data.size > 0 else 0,
                    'metadata': metadata
                })
            elif file_ext == '.h5' and HDF5_AVAILABLE:
                data, metadata = self.load_hdf5_data(file_path)
                info.update({
                    'num_samples': len(data),
                    'num_channels': data.shape[1],
                    'metadata': metadata
                })
        except Exception as e:
            info['error'] = str(e)

        return info

# Test the data manager if run directly
if __name__ == "__main__":
    # Create test data
    test_data = np.random.randn(1000, 2) * 100  # 1000 samples, 2 channels
    test_metadata = {
        'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
        'sampling_rate': 1000,
        'channels': '0,1',
        'notes': 'Test recording session'
    }

    # Test export
    dm = DataManager()
    export_dir = "test_exports"
    os.makedirs(export_dir, exist_ok=True)

    try:
        files = dm.export_data(
            data=test_data,
            notes="Test session",
            export_dir=export_dir,
            export_format="All Formats",
            sampling_rate=1000,
            channels="0,1"
        )
        print(f"Test export successful. Created files: {files}")

        # Test file info
        for file_path in files:
            if file_path.endswith('.csv'):
                info = dm.get_file_info(file_path)
                print(f"File info: {info}")

    except Exception as e:
        print(f"Test failed: {e}")
