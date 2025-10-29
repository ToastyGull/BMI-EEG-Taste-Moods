%% --- Combined EEG Statistics & Bandpower Summary ---
% Processes all CSVs in a folder, computes statistical and spectral features
% Author: Jack Nilsen

clear; clc;

%% --- SETTINGS ---
dataDir = '/Users/jacknilsen/MATLABRepo/Jon - matlab/Source/ExportedCSVs_Brainwave_Types';
outputFile = fullfile(dataDir, 'EEG_Statistical_Summary.csv');
fs = 256; % Hz, adjust to your EEG data

%% --- FIND ALL CSV FILES (exclude previous summary) ---
files = dir(fullfile(dataDir, '**', '*.csv')); % recursive search
files = files(~contains({files.name}, 'EEG_Statistical_Summary')); % exclude output file
numFiles = numel(files);

if numFiles == 0
    error('No CSV files found in the specified directory.');
end

disp('Files detected:');
disp({files.name}');

%% --- DEFINE FREQUENCY BANDS ---
delta_band = [0.5 4];
theta_band = [4 8];
alpha_band = [8 12];
beta_band  = [12 30];

%% --- PREALLOCATE RESULTS ---
Results = cell(numFiles, 10);

%% --- PROCESS EACH FILE ---
for i = 1:numFiles
    filename = fullfile(files(i).folder, files(i).name);
    data = readtable(filename);

    % --- Identify EEG column ---
    varNames = data.Properties.VariableNames;
    colIdx = find(contains(lower(varNames), 'clipped'), 1);
    if isempty(colIdx)
        colIdx = find(contains(lower(varNames), 'signal'), 1);
    end
    if isempty(colIdx)
        colIdx = min(2, width(data)); 
    end

    % --- Extract and clean EEG signal ---
    eeg_signal = data{:, colIdx};

    % Convert to numeric if needed
    if iscell(eeg_signal)
        eeg_signal = str2double(eeg_signal);
    elseif isstring(eeg_signal)
        eeg_signal = str2double(cellstr(eeg_signal));
    end

    % Remove NaNs and non-finite values
    eeg_signal = eeg_signal(~isnan(eeg_signal) & isfinite(eeg_signal));

    if isempty(eeg_signal)
        warning('File %s skipped: no numeric data.', filename);
        continue;
    end

    % --- Compute Statistics ---
    meanEEG   = mean(eeg_signal);
    stdEEG    = std(eeg_signal);
    varEEG    = var(eeg_signal);
    medianEEG = median(eeg_signal);

    % --- Compute Band Powers ---
    delta_power = bandpower(eeg_signal, fs, delta_band);
    theta_power = bandpower(eeg_signal, fs, theta_band);
    alpha_power = bandpower(eeg_signal, fs, alpha_band);
    beta_power  = bandpower(eeg_signal, fs, beta_band);
    total_power = bandpower(eeg_signal, fs, [0.5 50]);
    relative_alpha = (alpha_power / total_power) * 100;

    % --- Store Results ---
    [~, name, ext] = fileparts(filename);
    Results{i,1}  = [name, ext];
    Results{i,2}  = meanEEG;
    Results{i,3}  = stdEEG;
    Results{i,4}  = varEEG;
    Results{i,5}  = medianEEG;
    Results{i,6}  = delta_power;
    Results{i,7}  = theta_power;
    Results{i,8}  = alpha_power;
    Results{i,9}  = beta_power;
    Results{i,10} = relative_alpha;

    fprintf('Processed file %d/%d: %s\n', i, numFiles, files(i).name);
end

%% --- CONVERT TO TABLE AND SAVE ---
ResultsTable = cell2table(Results, 'VariableNames', { ...
    'Filename','Mean','StdDev','Variance','Median',...
    'DeltaPower','ThetaPower','AlphaPower','BetaPower','RelativeAlphaPercent'});

writetable(ResultsTable, outputFile);
disp(' ');
disp(ResultsTable);
fprintf('✅ Combined results saved to: %s\n', outputFile);
