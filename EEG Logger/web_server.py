#!/usr/bin/env python3
"""
Web Server Module for BITalino EEG Recorder
"""

from flask import Flask, render_template_string, request, jsonify
import threading
import time
import json
import os
import numpy as np

class WebServer:
    def __init__(self, host='localhost', port=5000):
        self.app = Flask(__name__)
        self.host = host
        self.port = port
        self.bitalino_interface = None  # Will be set by main app
        self.server_thread = None
        self.running = False
        self.setup_routes()

    def setup_routes(self):
        @self.app.route('/')
        def index():
            return render_template_string(self.get_html_template())

        @self.app.route('/api/status')
        def status():
            return jsonify({
                'status': 'Web server running', 
                'timestamp': time.time(),
                'connected': self.bitalino_interface.connected if self.bitalino_interface else False
            })

        @self.app.route('/api/connect', methods=['POST'])
        def connect():
            if not self.bitalino_interface:
                return jsonify({'success': False, 'error': 'BITalino interface not available'})
            
            data = request.get_json()
            address = data.get('address', '')
            sampling_rate = data.get('sampling_rate', 1000)
            
            try:
                success = self.bitalino_interface.connect(address, sampling_rate)
                return jsonify({'success': success})
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)})

        @self.app.route('/api/disconnect', methods=['POST'])
        def disconnect():
            if not self.bitalino_interface:
                return jsonify({'success': False, 'error': 'BITalino interface not available'})
            
            try:
                self.bitalino_interface.disconnect()
                return jsonify({'success': True})
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)})

        @self.app.route('/api/led', methods=['POST'])
        def control_led():
            if not self.bitalino_interface:
                return jsonify({'success': False, 'error': 'BITalino interface not available'})
            
            data = request.get_json()
            led_on = data.get('on', False)
            
            try:
                self.bitalino_interface.set_led(led_on)
                return jsonify({'success': True, 'led_on': led_on})
            except Exception as e:
                return jsonify({'success': False, 'error': str(e)})

    def get_html_template(self):
        return """
<!DOCTYPE html>
<html>
<head>
    <title>BITalino EEG Recorder - Web Interface</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f0f0f0; }
        .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 5px 15px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #333; margin-bottom: 30px; }
        .status { padding: 10px; margin: 10px 0; border-radius: 5px; font-weight: bold; }
        .connected { background: #d4edda; color: #155724; }
        .disconnected { background: #f8d7da; color: #721c24; }
        .btn { padding: 10px 20px; margin: 5px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
        .btn-primary { background: #007bff; color: white; }
        .btn-success { background: #28a745; color: white; }
        .btn-danger { background: #dc3545; color: white; }
        .form-group { margin: 20px 0; }
        .form-group label { display: block; margin-bottom: 5px; font-weight: bold; }
        .form-control { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>BITalino EEG Recorder</h1>
            <p>Professional Web-Based EEG Data Acquisition System</p>
        </div>

        <div class="section">
            <h2>Device Connection</h2>
            <div class="form-group">
                <label>Device Address:</label>
                <input type="text" class="form-control" placeholder="XX:XX:XX:XX:XX:XX or /dev/tty.BITalino-XX-XX-DevB">
            </div>
            <button class="btn btn-primary">Connect</button>
            <button class="btn btn-danger">Disconnect</button>
            <div class="status disconnected">Status: Disconnected</div>
        </div>

        <div class="section">
            <h2>Recording Controls</h2>
            <div class="form-group">
                <label>Duration (seconds):</label>
                <input type="number" class="form-control" value="60" min="5" max="3600">
            </div>
            <button class="btn btn-success">Start Recording</button>
            <button class="btn btn-danger">Stop Recording</button>
        </div>

        <div class="section">
            <h2>Export Data</h2>
            <div class="form-group">
                <label>Format:</label>
                <select class="form-control">
                    <option>CSV</option>
                    <option>HDF5 (.h5)</option>
                    <option>EDF</option>
                    <option selected>All Formats</option>
                </select>
            </div>
            <button class="btn btn-primary">Export Data</button>
        </div>
    </div>
</body>
</html>
        """

    def start(self):
        """Start web server in background thread"""
        if self.running:
            return False
        
        try:
            self.running = True
            self.server_thread = threading.Thread(target=self._run_server, daemon=True)
            self.server_thread.start()
            return True
        except Exception as e:
            print(f"Web server start error: {e}")
            self.running = False
            return False

    def stop(self):
        """Stop web server"""
        self.running = False
        # Note: Flask development server doesn't have a clean shutdown method
        # In production, you'd use a proper WSGI server like Gunicorn

    def is_running(self):
        """Check if web server is running"""
        return self.running and self.server_thread and self.server_thread.is_alive()

    def _run_server(self):
        """Internal method to run the Flask server"""
        try:
            self.app.run(host=self.host, port=self.port, debug=False, use_reloader=False)
        except Exception as e:
            print(f"Web server error: {e}")
        finally:
            self.running = False

if __name__ == "__main__":
    server = WebServer()
    server.start()
