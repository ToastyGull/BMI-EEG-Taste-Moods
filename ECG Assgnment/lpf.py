import numpy as np
import matplotlib.pyplot as plt
from scipy import signal

# Parameters
f = 300  # Hz
n = 2  # Filter order

# Convert to angular frequencies in rad/s for analog design
w = [2 * np.pi * f]

# Design analog low-pass Butterworth filter
z, p, k = signal.butter(n, w, btype='lowpass', analog=True, output='zpk')

# Convert to transfer function form
num, den = signal.zpk2tf(z, p, k)

# Frequency range for plotting (in Hz)
# frequencies = np.logspace(0, 4, 10000)  # 1 Hz to 10000 Hz
frequencies = np.linspace(1, 10000, 10000)  # Linear: 1 Hz to 10,000 Hz
w_plot = 2 * np.pi * frequencies       # Convert to rad/s

# Compute Bode magnitude and phase
w_out, mag, phase = signal.bode((num, den), w_plot)

# Plot Bode magnitude
plt.figure()
# plt.semilogx(w_out / (2 * np.pi), mag)  # Convert rad/s back to Hz
plt.plot(w_out / (2 * np.pi), mag)  # Linear plot
plt.grid(True, which='both', linestyle='--', alpha=0.7)
plt.xlabel('Frequency (Hz)')
plt.ylabel('Magnitude (dB)')
plt.title('Bode magnitude plot (Low-pass filter)')

# Plot Bode phase
plt.figure()
# plt.semilogx(w_out / (2 * np.pi), phase)
plt.plot(w_out / (2 * np.pi), phase)  # Linear plot
plt.grid(True, which='both', linestyle='--', alpha=0.7)
plt.xlabel('Frequency (Hz)')
plt.ylabel('Phase (degrees)')
plt.title('Bode phase plot (Low-pass filter)')

plt.show()
