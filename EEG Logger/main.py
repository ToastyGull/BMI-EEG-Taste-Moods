#!/usr/bin/env python3
"""
BITalino EEG Recording Application
Main GUI Application for EEG data acquisition and management
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import queue
import webbrowser
import os
import json

from unified_bitalino_interface import UnifiedBITalinoInterface
from data_manager import DataManager
from web_server import WebServer

class EEGRecorderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BITalino EEG Recorder - Professional Edition")
        self.root.geometry("1200x800")

        # Initialize components
        self.bitalino = UnifiedBITalinoInterface()
        self.data_manager = DataManager()
        self.web_server = WebServer()

        # Recording state
        self.recording = False
        self.recording_thread = None
        self.data_queue = queue.Queue(maxsize=100)  # Limit queue size to prevent memory issues
        self.recording_data = []
        self.session_notes = ""
        
        # Profile management
        self.profiles_file = os.path.expanduser("~/Documents/EEG_Recordings/device_profiles.json")
        self.load_profiles()

        # Setup GUI
        self.setup_gui()

        # Connect web server to BITalino interface
        self.web_server.bitalino_interface = self.bitalino

        # Don't auto-start web server - let user control it

    def setup_gui(self):
        # Create main notebook for tabs
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Connection Tab
        self.setup_connection_tab(notebook)

        # Recording Tab
        self.setup_recording_tab(notebook)

        # Data Management Tab
        self.setup_data_tab(notebook)

        # Web Interface Tab
        self.setup_web_tab(notebook)

    def setup_connection_tab(self, notebook):
        conn_frame = ttk.Frame(notebook)
        notebook.add(conn_frame, text="Connection")

        # Connection settings
        ttk.Label(conn_frame, text="BITalino Connection Settings", font=("Arial", 16, "bold")).pack(pady=10)

        # MAC Address / Serial Port
        conn_settings = ttk.LabelFrame(conn_frame, text="Device Connection", padding=20)
        conn_settings.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(conn_settings, text="MAC Address:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.mac_entry = ttk.Entry(conn_settings, width=30)
        self.mac_entry.insert(0, "XX:XX:XX:XX:XX:XX")
        self.mac_entry.grid(row=0, column=1, padx=5)

        ttk.Label(conn_settings, text="Serial Port (macOS):").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.serial_entry = ttk.Entry(conn_settings, width=30)
        self.serial_entry.insert(0, "/dev/tty.BITalino-XX-XX-DevB")
        self.serial_entry.grid(row=1, column=1, padx=5)

        # Sampling rate
        ttk.Label(conn_settings, text="Sampling Rate (Hz):").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.sampling_rate = ttk.Combobox(conn_settings, values=[10, 100, 1000], state="readonly")
        self.sampling_rate.set(1000)
        self.sampling_rate.grid(row=2, column=1, padx=5, sticky=tk.W)

        # Profile management
        profile_frame = ttk.LabelFrame(conn_frame, text="Device Profiles", padding=20)
        profile_frame.pack(fill=tk.X, padx=20, pady=10)

        ttk.Label(profile_frame, text="Saved Profiles:").grid(row=0, column=0, sticky=tk.W)
        self.profile_combo = ttk.Combobox(profile_frame, values=list(self.profiles.keys()) if hasattr(self, 'profiles') else [], state="readonly")
        self.profile_combo.grid(row=0, column=1, padx=5, sticky=tk.W)
        self.profile_combo.bind('<<ComboboxSelected>>', self.load_selected_profile)

        profile_buttons = ttk.Frame(profile_frame)
        profile_buttons.grid(row=0, column=2, padx=10)

        ttk.Button(profile_buttons, text="Load", command=self.load_selected_profile).pack(side=tk.LEFT, padx=2)
        ttk.Button(profile_buttons, text="Save", command=self.save_current_profile).pack(side=tk.LEFT, padx=2)
        ttk.Button(profile_buttons, text="Delete", command=self.delete_selected_profile).pack(side=tk.LEFT, padx=2)

        # Profile name for saving
        ttk.Label(profile_frame, text="Profile Name:").grid(row=1, column=0, sticky=tk.W)
        self.profile_name = tk.StringVar()
        ttk.Entry(profile_frame, textvariable=self.profile_name, width=20).grid(row=1, column=1, padx=5, sticky=tk.W)

        # Connection buttons
        button_frame = ttk.Frame(conn_settings)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)

        self.connect_btn = ttk.Button(button_frame, text="Connect", command=self.connect_device)
        self.connect_btn.pack(side=tk.LEFT, padx=5)

        self.disconnect_btn = ttk.Button(button_frame, text="Disconnect", command=self.disconnect_device, state=tk.DISABLED)
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)

        # Status
        self.status_label = ttk.Label(conn_frame, text="Status: Disconnected", font=("Arial", 12))
        self.status_label.pack(pady=5)
        
        # Connection mode status
        self.mode_label = ttk.Label(conn_frame, text="", font=("Arial", 10), foreground="blue")
        self.mode_label.pack(pady=5)

    def setup_recording_tab(self, notebook):
        rec_frame = ttk.Frame(notebook)
        notebook.add(rec_frame, text="Recording")

        # Recording controls
        controls_frame = ttk.LabelFrame(rec_frame, text="Recording Controls", padding=20)
        controls_frame.pack(fill=tk.X, padx=20, pady=10)

        # Duration settings
        ttk.Label(controls_frame, text="Recording Duration (seconds):").grid(row=0, column=0, sticky=tk.W)
        self.duration_var = tk.IntVar(value=60)
        duration_spin = ttk.Spinbox(controls_frame, from_=5, to=3600, textvariable=self.duration_var, width=10)
        duration_spin.grid(row=0, column=1, padx=10, sticky=tk.W)

        # Channel selection
        ttk.Label(controls_frame, text="EEG Channels:").grid(row=1, column=0, sticky=tk.W)
        self.channels_var = tk.StringVar(value="0,1")
        channels_entry = ttk.Entry(controls_frame, textvariable=self.channels_var, width=15)
        channels_entry.grid(row=1, column=1, padx=10, sticky=tk.W)
        ttk.Label(controls_frame, text="(comma-separated, e.g., 0,1,2)").grid(row=1, column=2, sticky=tk.W)

        # Recording buttons
        rec_buttons = ttk.Frame(controls_frame)
        rec_buttons.grid(row=2, column=0, columnspan=3, pady=20)

        self.start_btn = ttk.Button(rec_buttons, text="Start Recording", command=self.start_recording, state=tk.DISABLED)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = ttk.Button(rec_buttons, text="Stop Recording", command=self.stop_recording, state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        # Progress and timer
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(controls_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)

        self.timer_label = ttk.Label(controls_frame, text="00:00 / 00:00", font=("Arial", 14))
        self.timer_label.grid(row=4, column=0, columnspan=3)

        # Notes section
        notes_frame = ttk.LabelFrame(rec_frame, text="Session Notes", padding=20)
        notes_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.notes_text = tk.Text(notes_frame, height=8, wrap=tk.WORD)
        notes_scroll = ttk.Scrollbar(notes_frame, orient=tk.VERTICAL, command=self.notes_text.yview)
        self.notes_text.configure(yscrollcommand=notes_scroll.set)

        self.notes_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        notes_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Real-time visualization
        viz_frame = ttk.LabelFrame(rec_frame, text="Real-time EEG Signal", padding=10)
        viz_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.setup_visualization(viz_frame)

    def setup_data_tab(self, notebook):
        data_frame = ttk.Frame(notebook)
        notebook.add(data_frame, text="Data Management")

        # Export settings
        export_frame = ttk.LabelFrame(data_frame, text="Export Settings", padding=20)
        export_frame.pack(fill=tk.X, padx=20, pady=10)

        # Session name
        ttk.Label(export_frame, text="Session Name:").grid(row=0, column=0, sticky=tk.W)
        self.session_name = tk.StringVar(value="EEG_Recording")
        session_entry = ttk.Entry(export_frame, textvariable=self.session_name, width=30)
        session_entry.grid(row=0, column=1, padx=10, sticky=tk.W)
        ttk.Label(export_frame, text="(custom name for this recording)").grid(row=0, column=2, sticky=tk.W)

        ttk.Label(export_frame, text="Export Format:").grid(row=1, column=0, sticky=tk.W)
        self.export_format = ttk.Combobox(export_frame, values=["CSV", "HDF5 (.h5)", "EDF", "All Formats"], state="readonly")
        self.export_format.set("All Formats")
        self.export_format.grid(row=1, column=1, padx=10, sticky=tk.W)

        ttk.Label(export_frame, text="Export Directory:").grid(row=2, column=0, sticky=tk.W)
        self.export_dir = tk.StringVar(value=os.path.expanduser("~/Documents/EEG_Recordings"))
        dir_entry = ttk.Entry(export_frame, textvariable=self.export_dir, width=40)
        dir_entry.grid(row=2, column=1, padx=10, sticky=tk.W)

        browse_btn = ttk.Button(export_frame, text="Browse", command=self.browse_directory)
        browse_btn.grid(row=2, column=2, padx=5)

        # Export button
        export_btn = ttk.Button(export_frame, text="Export Last Recording", command=self.export_data, state=tk.DISABLED)
        export_btn.grid(row=3, column=0, columnspan=3, pady=20)
        self.export_btn = export_btn

    def setup_web_tab(self, notebook):
        web_frame = ttk.Frame(notebook)
        notebook.add(web_frame, text="Web Interface")

        ttk.Label(web_frame, text="Local Web Interface Control", font=("Arial", 16, "bold")).pack(pady=20)

        # Web server controls
        controls_frame = ttk.LabelFrame(web_frame, text="Web Server Controls", padding=20)
        controls_frame.pack(fill=tk.X, padx=20, pady=10)

        # Status
        self.web_status_label = ttk.Label(controls_frame, text="Status: Stopped", font=("Arial", 12))
        self.web_status_label.pack(pady=10)

        # Control buttons
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(pady=10)

        self.start_web_btn = ttk.Button(button_frame, text="Start Web Server", command=self.start_web_server)
        self.start_web_btn.pack(side=tk.LEFT, padx=5)

        self.stop_web_btn = ttk.Button(button_frame, text="Stop Web Server", command=self.stop_web_server, state=tk.DISABLED)
        self.stop_web_btn.pack(side=tk.LEFT, padx=5)

        self.open_web_btn = ttk.Button(button_frame, text="Open in Browser", command=self.open_web_interface, state=tk.DISABLED)
        self.open_web_btn.pack(side=tk.LEFT, padx=5)

        # Info
        info_frame = ttk.LabelFrame(web_frame, text="Information", padding=20)
        info_frame.pack(fill=tk.X, padx=20, pady=10)

        info_text = """Web Server Features:
• Access EEG recorder from any device on your network
• Start/stop recording remotely
• Control BITalino LED
• Same functionality as desktop app
• Runs on http://localhost:5000"""

        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack(pady=10)

        # Update status periodically
        self.update_web_status()

    def setup_visualization(self, parent):
        self.fig, self.ax = plt.subplots(figsize=(10, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, parent)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Initialize empty plot
        self.line, = self.ax.plot([], [], 'b-')
        self.ax.set_title('Real-time EEG Signal')
        self.ax.set_xlabel('Time (s)')
        self.ax.set_ylabel('Amplitude (μV)')
        self.ax.grid(True)
        
        # Initialize visualization buffer
        self.viz_buffer = []
        self.viz_buffer_size = 1000  # Show last 1000 samples
        
        # Start visualization update loop
        self.start_visualization_updates()

    def connect_device(self):
        try:
            mac_addr = self.mac_entry.get()
            serial_port = self.serial_entry.get()
            sampling_rate = int(self.sampling_rate.get())

            # Try serial port first (macOS), then MAC address
            if self.bitalino.connect(serial_port if serial_port.startswith('/dev/') else mac_addr, sampling_rate):
                self.status_label.config(text="Status: Connected", foreground="green")
                
                # Show connection mode
                if hasattr(self.bitalino, 'mode') and self.bitalino.mode:
                    if self.bitalino.mode == "direct_serial":
                        self.mode_label.config(text="Mode: Direct Serial Communication", foreground="green")
                    elif self.bitalino.mode == "opensignals":
                        self.mode_label.config(text="Mode: OpenSignals Integration", foreground="blue")
                        messagebox.showinfo("OpenSignals Required", 
                                          "Connected via OpenSignals!\n\n"
                                          "Please:\n"
                                          "1. Open OpenSignals app\n"
                                          "2. Connect to your BITalino\n"
                                          "3. Set sampling rate to " + str(sampling_rate) + " Hz\n"
                                          "4. Start recording in OpenSignals\n"
                                          "5. Then start recording here")
                else:
                    self.mode_label.config(text="")
                
                self.connect_btn.config(state=tk.DISABLED)
                self.disconnect_btn.config(state=tk.NORMAL)
                self.start_btn.config(state=tk.NORMAL)
                
                if not hasattr(self.bitalino, 'mode') or self.bitalino.mode != "opensignals":
                    messagebox.showinfo("Success", "Connected to BITalino device!")
            else:
                raise Exception("Connection failed")

        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed to connect: {str(e)}")

    def disconnect_device(self):
        self.bitalino.disconnect()
        self.status_label.config(text="Status: Disconnected", foreground="red")
        self.mode_label.config(text="")
        self.connect_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.DISABLED)

    def start_recording(self):
        try:
            channels = [int(x.strip()) for x in self.channels_var.get().split(',')]
            duration = self.duration_var.get()

            # Clear previous data
            self.recording_data = []
            self.session_notes = self.notes_text.get(1.0, tk.END)

            # Start recording
            self.recording = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)

            # Start recording thread
            self.recording_thread = threading.Thread(
                target=self.recording_worker, 
                args=(channels, duration),
                daemon=True
            )
            self.recording_thread.start()

            # Start timer update
            self.start_time = time.time()
            self.update_timer()

        except Exception as e:
            messagebox.showerror("Recording Error", f"Failed to start recording: {str(e)}")

    def recording_worker(self, channels, duration):
        """Background thread for data acquisition"""
        try:
            # Start acquisition
            self.bitalino.start_acquisition(channels)
            print("Started data acquisition")

            samples_per_second = int(self.sampling_rate.get())
            total_samples = duration * samples_per_second
            samples_collected = 0
            
            # Use smaller chunks for more responsive updates
            chunk_size = max(10, samples_per_second // 20)  # 20 updates per second

            while self.recording and samples_collected < total_samples:
                chunk_start = time.time()
                
                # Read data from device in smaller chunks
                data = self.bitalino.read_data(chunk_size)
                if data is not None and len(data) > 0:
                    self.recording_data.extend(data)
                    samples_collected += len(data)

                    # Update progress (use thread-safe method)
                    progress = (samples_collected / total_samples) * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))

                    # Add to visualization queue (non-blocking)
                    try:
                        self.data_queue.put(data, block=False)
                    except queue.Full:
                        # If queue is full, skip this update to prevent blocking
                        pass

                # Adaptive sleep to maintain consistent timing
                chunk_time = time.time() - chunk_start
                target_time = chunk_size / samples_per_second
                sleep_time = max(0.01, target_time - chunk_time)  # Minimum 10ms sleep
                time.sleep(sleep_time)

        except Exception as e:
            print(f"Recording error: {e}")
        finally:
            # Clean up
            try:
                self.bitalino.stop_acquisition()
                print("Recording stopped")
            except Exception as e:
                print(f"Cleanup error: {e}")
            
            self.recording = False

            # Re-enable buttons (thread-safe)
            self.root.after(0, self.recording_finished)

    def recording_finished(self):
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.export_btn.config(state=tk.NORMAL)
        messagebox.showinfo("Recording Complete", f"Recording finished! Collected {len(self.recording_data)} samples.")

    def stop_recording(self):
        self.recording = False

    def update_timer(self):
        if self.recording and self.start_time:
            elapsed = time.time() - self.start_time
            duration = self.duration_var.get()

            elapsed_str = f"{int(elapsed//60):02d}:{int(elapsed%60):02d}"
            duration_str = f"{int(duration//60):02d}:{int(duration%60):02d}"

            self.timer_label.config(text=f"{elapsed_str} / {duration_str}")

            # Schedule next update if still recording
            if self.recording:
                self.root.after(100, self.update_timer)  # Update every 100ms for smoother display

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.export_dir.set(directory)

    def export_data(self):
        if not self.recording_data:
            messagebox.showwarning("No Data", "No recording data to export!")
            return

        try:
            export_format = self.export_format.get()
            export_dir = self.export_dir.get()

            # Create directory if it doesn't exist
            os.makedirs(export_dir, exist_ok=True)

            # Export data
            files_created = self.data_manager.export_data(
                data=self.recording_data,
                notes=self.session_notes,
                export_dir=export_dir,
                export_format=export_format,
                sampling_rate=int(self.sampling_rate.get()),
                channels=self.channels_var.get(),
                session_name=self.session_name.get()
            )

            messagebox.showinfo("Export Complete", f"Data exported successfully!\nFiles created: {', '.join(files_created)}")

        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export data: {str(e)}")

    def start_web_server(self):
        """Start the web server"""
        try:
            if self.web_server.start():
                self.start_web_btn.config(state=tk.DISABLED)
                self.stop_web_btn.config(state=tk.NORMAL)
                self.open_web_btn.config(state=tk.NORMAL)
                messagebox.showinfo("Web Server", "Web server started successfully!\nAccess at: http://localhost:5000")
            else:
                messagebox.showerror("Web Server", "Failed to start web server. Port may be in use.")
        except Exception as e:
            messagebox.showerror("Web Server Error", f"Failed to start web server: {str(e)}")

    def stop_web_server(self):
        """Stop the web server"""
        try:
            self.web_server.stop()
            self.start_web_btn.config(state=tk.NORMAL)
            self.stop_web_btn.config(state=tk.DISABLED)
            self.open_web_btn.config(state=tk.DISABLED)
            messagebox.showinfo("Web Server", "Web server stopped.")
        except Exception as e:
            messagebox.showerror("Web Server Error", f"Failed to stop web server: {str(e)}")

    def update_web_status(self):
        """Update web server status display"""
        if self.web_server.is_running():
            self.web_status_label.config(text="Status: Running on http://localhost:5000", foreground="green")
        else:
            self.web_status_label.config(text="Status: Stopped", foreground="red")
        
        # Schedule next update
        self.root.after(2000, self.update_web_status)

    def open_web_interface(self):
        webbrowser.open('http://localhost:5000')

    def load_profiles(self):
        """Load device profiles from file"""
        self.profiles = {}
        try:
            if os.path.exists(self.profiles_file):
                with open(self.profiles_file, 'r') as f:
                    self.profiles = json.load(f)
        except Exception as e:
            print(f"Error loading profiles: {e}")
            self.profiles = {}

    def save_profiles(self):
        """Save device profiles to file"""
        try:
            os.makedirs(os.path.dirname(self.profiles_file), exist_ok=True)
            with open(self.profiles_file, 'w') as f:
                json.dump(self.profiles, f, indent=2)
        except Exception as e:
            print(f"Error saving profiles: {e}")

    def save_current_profile(self):
        """Save current device settings as a profile"""
        profile_name = self.profile_name.get().strip()
        if not profile_name:
            messagebox.showwarning("Profile Name", "Please enter a profile name.")
            return

        # Collect current settings
        profile_data = {
            'mac_address': self.mac_entry.get(),
            'serial_port': self.serial_entry.get(),
            'sampling_rate': self.sampling_rate.get(),
            'channels': self.channels_var.get(),
            'export_format': self.export_format.get(),
            'export_dir': self.export_dir.get()
        }

        self.profiles[profile_name] = profile_data
        self.save_profiles()
        
        # Update combo box
        self.profile_combo['values'] = list(self.profiles.keys())
        self.profile_combo.set(profile_name)
        
        messagebox.showinfo("Profile Saved", f"Profile '{profile_name}' saved successfully!")

    def load_selected_profile(self, event=None):
        """Load the selected profile"""
        profile_name = self.profile_combo.get()
        if profile_name and profile_name in self.profiles:
            profile_data = self.profiles[profile_name]
            
            # Load settings
            self.mac_entry.delete(0, tk.END)
            self.mac_entry.insert(0, profile_data.get('mac_address', ''))
            
            self.serial_entry.delete(0, tk.END)
            self.serial_entry.insert(0, profile_data.get('serial_port', ''))
            
            self.sampling_rate.set(profile_data.get('sampling_rate', 1000))
            self.channels_var.set(profile_data.get('channels', '0,1'))
            self.export_format.set(profile_data.get('export_format', 'All Formats'))
            self.export_dir.set(profile_data.get('export_dir', os.path.expanduser("~/Documents/EEG_Recordings")))
            
            self.profile_name.set(profile_name)
            messagebox.showinfo("Profile Loaded", f"Profile '{profile_name}' loaded successfully!")

    def delete_selected_profile(self):
        """Delete the selected profile"""
        profile_name = self.profile_combo.get()
        if not profile_name:
            messagebox.showwarning("No Profile", "Please select a profile to delete.")
            return

        if profile_name in self.profiles:
            if messagebox.askyesno("Delete Profile", f"Are you sure you want to delete profile '{profile_name}'?"):
                del self.profiles[profile_name]
                self.save_profiles()
                
                # Update combo box
                self.profile_combo['values'] = list(self.profiles.keys())
                self.profile_combo.set('')
                self.profile_name.set('')
                
                messagebox.showinfo("Profile Deleted", f"Profile '{profile_name}' deleted successfully!")

    def start_visualization_updates(self):
        """Start the real-time visualization update loop"""
        self.update_visualization()

    def update_visualization(self):
        """Update the real-time EEG visualization"""
        try:
            # Only update visualization if we're recording or have new data
            has_new_data = False
            
            # Process all data in queue
            while not self.data_queue.empty():
                try:
                    data = self.data_queue.get_nowait()
                    if data is not None and len(data) > 0:
                        has_new_data = True
                        # Add to visualization buffer (only first channel for simplicity)
                        if data.shape[1] > 0:
                            self.viz_buffer.extend(data[:, 0])
                        
                        # Keep buffer size manageable
                        if len(self.viz_buffer) > self.viz_buffer_size:
                            self.viz_buffer = self.viz_buffer[-self.viz_buffer_size:]
                except queue.Empty:
                    break

            # Only update plot if we have new data and are recording
            if has_new_data and self.recording and len(self.viz_buffer) > 1:
                # Create time axis
                sampling_rate = int(self.sampling_rate.get())
                time_axis = np.arange(len(self.viz_buffer)) / sampling_rate
                
                # Update plot data
                self.line.set_data(time_axis, self.viz_buffer)
                
                # Auto-scale axes
                self.ax.set_xlim(0, len(self.viz_buffer) / sampling_rate)
                if len(self.viz_buffer) > 0:
                    y_min, y_max = min(self.viz_buffer), max(self.viz_buffer)
                    margin = (y_max - y_min) * 0.1 if y_max > y_min else 10
                    self.ax.set_ylim(y_min - margin, y_max + margin)
                
                # Redraw canvas only when needed
                self.canvas.draw_idle()
        
        except Exception as e:
            print(f"Visualization update error: {e}")
        
        # Use slower update when not recording to reduce GUI interference
        update_interval = 100 if self.recording else 500  # 100ms while recording, 500ms when idle
        self.root.after(update_interval, self.update_visualization)

if __name__ == "__main__":
    root = tk.Tk()
    app = EEGRecorderApp(root)
    root.mainloop()
