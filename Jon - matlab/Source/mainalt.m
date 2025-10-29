data = readmatrix('C:\Users\jpl_r\Documents\Matlap\Jon - matlab\Source\1.1 opensignals_0C43142478E7_2025-10-16_12-32-13.txt');
eeg_signal = data(:, 6);  % Extract column 6
fs = 1000; 

%eeg_filtered = bandpass(eeg_signal, [1 40], fs);
eeg_filtered = bandstop(eeg_filtered, [49 51], fs);

%dc offsett
eeg_filtered = eeg_filtered - mean(eeg_filtered);

threshold = 3 * std(eeg_filtered);
artifact_idx = abs(eeg_filtered) > threshold;

eeg_filtered(artifact_idx) = NaN;
eeg_filtered = fillmissing(eeg_filtered, 'linear');

eeg_normalized = (eeg_filtered - mean(eeg_filtered)) / std(eeg_filtered);




%% 

t = (0:length(eeg_normalized)-1) / fs;  % Time vector in seconds


% Assuming eeg_signal is raw EEG data and eeg_normalized is preprocessed
t = (0:length(eeg_signal)-1) / fs;  % Time vector in seconds

figure;

% Plot raw signal
subplot(2,1,1);
plot(t, eeg_signal, 'b');
title('Raw EEG Signal');
xlabel('Time (seconds)');
ylabel('Amplitude');
xlim([0 max(t)]);
grid on;

% Plot preprocessed signal (filtered + normalized)
subplot(2,1,2);
plot(t, eeg_normalized, 'r');
title('Preprocessed EEG Signal (Filtered & Normalized)');
xlabel('Time (seconds)');
ylabel('Amplitude (normalized)');
xlim([0 max(t)]);
grid on;
