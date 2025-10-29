%Feature Calc. w/ extended

% Directory with EEG CSV files
dataDir = '/Users/jacknilsen/MATLABRepo/Jon - matlab/Source/ExportedCSVs_Brainwave_Types';
files = dir(fullfile(dataDir, '*.csv'));

% Sampling frequency
fs = 256; % Hz

% Frequency bands
delta_band = [0.5 4];
theta_band = [4 8];
alpha_band = [8 12];
beta_band  = [12 30];

% Preallocate
results = cell(length(files), 6);

for i = 1:length(files)
    filename = fullfile(files(i).folder, files(i).name);
    data = readtable(filename);

    % Use first numeric column as EEG signal
    eeg_signal = table2array(data(:, 1));
    eeg_signal = eeg_signal(~isnan(eeg_signal));

    % Band powers
    delta_power = bandpower(eeg_signal, fs, delta_band);
    theta_power = bandpower(eeg_signal, fs, theta_band);
    alpha_power = bandpower(eeg_signal, fs, alpha_band);
    beta_power  = bandpower(eeg_signal, fs, beta_band);

    % Relative power
    total_power = bandpower(eeg_signal, fs, [0.5 50]);
    relative_alpha = (alpha_power / total_power) * 100;

    % Store results
    results{i,1} = files(i).name;
    results{i,2} = delta_power;
    results{i,3} = theta_power;
    results{i,4} = alpha_power;
    results{i,5} = beta_power;
    results{i,6} = relative_alpha;
end

% Convert to table and save
resultsTable = cell2table(results, 'VariableNames', ...
    {'Filename', 'DeltaPower', 'ThetaPower', 'AlphaPower', 'BetaPower', 'RelativeAlpha%'});

disp(resultsTable);
writetable(resultsTable, 'EEG_Bandpower_Summary.csv');
fprintf('Results saved to EEG_Bandpower_Summary.csv\n');
