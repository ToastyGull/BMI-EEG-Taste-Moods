%% --- EEG All Bands Statistics Generator (Merged - Fixed Pwelch with Debug) ---
% Combines FeaturesStatsStandard.m and FeaturesStatsExtended.m
% Follows MATLAB documentation for pwelch function
% 
% Calculates: Mean, StdDev, Variance, Median, Pwelch Total Power, Relative Power
% for each EEG band. Outputs: Single CSV file with all statistics

clear; clc;

%% --- SETTINGS ---

dataDir = 'C:\Users\gullw\Documents\MATLAB\Jon - matlab\Source\ExportedCSVs_Brainwave_Types';

outputDir = 'C:\Users\gullw\Documents\MATLAB\feature\by reccording';

outputFile = fullfile(outputDir, 'EEG_All_Bands_Statistics.csv');

bands = {'clippedSignal', 'delta', 'theta', 'alpha', 'beta', 'gamma'};

stats = {'Mean', 'StdDev', 'Variance', 'Median'};

fs = 1000; % Sampling frequency (Hz) - adjust if needed

%% --- CREATE DATASTORE ---

tds = tabularTextDatastore(dataDir, ...
    'IncludeSubfolders', true, ...
    'FileExtensions', '.csv', ...
    'ReadVariableNames', true);

% Exclude any summary CSV files
tds.Files = tds.Files(~contains(tds.Files, 'EEG_'));

tds.ReadSize = 'file';

numFiles = numel(tds.Files);

if numFiles == 0
    error('No CSV files found in the specified directory.');
end

fprintf('\nFiles to be processed: %d\n', numFiles);
disp(tds.Files);

%% --- PREALLOCATE RESULTS ---

numBands = numel(bands);
numStats = numel(stats);
numCols = 1 + numBands * (numStats + 2); % +2 for Pwelch and Relative Power

CalculatedValues = cell(numFiles, numCols);

varNames = {'Filename'};

for b = 1:numBands
    for s = 1:numStats
        varNames{end+1} = [stats{s} '_' bands{b}];
    end
    varNames{end+1} = ['Pwelch_TotalPower_' bands{b}];
    varNames{end+1} = ['RelativePower_' bands{b}];
end

%% --- PROCESS FILES ---

fprintf('\nProcessing files...\n');

for fileIndex = 1:numFiles
    
    % Read file
    try
        eegData = read(tds);
    catch ME
        warning('Skipping file %s: could not read. Error: %s', ...
            tds.Files{fileIndex}, ME.message);
        continue;
    end
    
    % Extract filename
    [~, name, ext] = fileparts(tds.Files{fileIndex});
    CalculatedValues{fileIndex, 1} = [name, ext];
    
    % First pass: Calculate Pwelch total power for all bands to get total power
    pwelchPowers = zeros(1, numBands);
    totalPowerAllBands = 0;
    
    for b = 1:numBands
        bandName = bands{b};
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        
        if ~isempty(colID)
            signal = eegData{:, colID};
            
            % Ensure signal is a column vector for pwelch
            if isrow(signal)
                signal = signal';
            end
            
            % Convert to numeric if needed
            if iscell(signal)
                signal = str2double(signal);
            elseif isstring(signal)
                signal = str2double(cellstr(signal));
            end
            
            % Convert to double for pwelch
            signal = double(signal);
            
            % Remove NaNs and non-finite values
            signal = signal(~isnan(signal) & isfinite(signal));
            
            if ~isempty(signal) && length(signal) > 1
                try
                    % Calculate Pwelch PSD estimate
                    % Following MATLAB documentation: pxx = pwelch(x)
                    % Uses default: Hamming window, 50% overlap, appropriate FFT length
                    pxx = pwelch(signal);
                    
                    % If we need frequency information for proper integration:
                    % [pxx, f] = pwelch(signal, [], [], [], fs);
                    % But since pxx alone is sufficient for total power estimate:
                    % Total power = mean(pxx) for normalized PSD, or sum for unnormalized
                    
                    % Alternative method (more accurate): use frequency vector
                    [pxx_freq, f] = pwelch(signal, [], [], [], fs);
                    
                    % Calculate frequency bin width
                    if length(f) > 1
                        df = f(2) - f(1);
                        % Total power is integral of PSD
                        pwelchPowers(b) = sum(pxx_freq) * df;
                    else
                        pwelchPowers(b) = sum(pxx_freq);
                    end
                    
                    % Accumulate total power
                    if isfinite(pwelchPowers(b)) && pwelchPowers(b) > 0
                        totalPowerAllBands = totalPowerAllBands + pwelchPowers(b);
                    end
                    
                catch ME
                    fprintf('  Warning: Pwelch calculation failed for %s band in file %s\n', bandName, name);
                    fprintf('    Error: %s\n', ME.message);
                    pwelchPowers(b) = NaN;
                end
            else
                pwelchPowers(b) = NaN;
            end
        else
            pwelchPowers(b) = NaN;
        end
    end
    
    % Second pass: Store statistics and calculate relative power
    colIdx = 2; % Start after filename
    
    for b = 1:numBands
        bandName = bands{b};
        
        % Find column by name (case-insensitive)
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        
        if isempty(colID)
            warning('File %s: Column "%s" not found. Using NaN.', name, bandName);
            values = nan(1, numStats);
            pwelchPower = NaN;
            relativePower = NaN;
        else
            % Extract column data
            columnData = eegData{:, colID};
            
            % Ensure column vector
            if isrow(columnData)
                columnData = columnData';
            end
            
            % Convert to numeric if needed
            if iscell(columnData)
                columnData = str2double(columnData);
            elseif isstring(columnData)
                columnData = str2double(cellstr(columnData));
            end
            
            % Convert to double
            columnData = double(columnData);
            
            % Remove NaNs and non-finite values
            columnData = columnData(~isnan(columnData) & isfinite(columnData));
            
            if isempty(columnData)
                values = nan(1, numStats);
                pwelchPower = NaN;
                relativePower = NaN;
            else
                % Calculate statistics: Mean, StdDev, Variance, Median
                values = [mean(columnData), std(columnData), var(columnData), median(columnData)];
                
                % Get Pwelch power (already calculated in first pass)
                pwelchPower = pwelchPowers(b);
                
                % Calculate relative power as percentage of total
                if isfinite(totalPowerAllBands) && totalPowerAllBands > 0 && isfinite(pwelchPower)
                    relativePower = (pwelchPower / totalPowerAllBands) * 100;
                else
                    relativePower = NaN;
                end
            end
        end
        
        % Store statistics (Mean, StdDev, Variance, Median)
        CalculatedValues(fileIndex, colIdx:(colIdx+numStats-1)) = num2cell(values);
        colIdx = colIdx + numStats;
        
        % Store Pwelch power
        CalculatedValues{fileIndex, colIdx} = pwelchPower;
        colIdx = colIdx + 1;
        
        % Store Relative Power
        CalculatedValues{fileIndex, colIdx} = relativePower;
        colIdx = colIdx + 1;
    end
    
    fprintf('  Processed: %s\n', [name, ext]);
end

%% --- CONVERT TO TABLE AND SAVE ---

resultsTable = cell2table(CalculatedValues, 'VariableNames', varNames);

% Create output directory if it doesn't exist
if ~exist(outputDir, 'dir')
    mkdir(outputDir);
end

% Write to CSV
writetable(resultsTable, outputFile);

fprintf('\n✓ Results saved to: %s\n', outputFile);
fprintf('✓ Processed %d files successfully.\n', numFiles);
fprintf('✓ Output columns: %d (Filename + %d bands × (4 stats + Pwelch + Relative Power))\n', ...
    numCols, numBands);

%% --- DISPLAY RESULTS ---

disp(' ');
disp('=== RESULTS TABLE (First 5 rows) ===');
if height(resultsTable) > 5
    disp(resultsTable(1:5, :));
else
    disp(resultsTable);
end

%% --- DEBUG: Display Pwelch values directly ---
fprintf('\n=== DEBUG: Pwelch Power Values ===\n');
for b = 1:min(3, numBands)
    pwelchColIdx = 2 + numStats + (b-1)*(numStats+2);
    pwelchValues = cell2mat(CalculatedValues(:, pwelchColIdx));
    fprintf('%s: Min=%.4f, Max=%.4f, Mean=%.4f, NaN count=%d\n', ...
        bands{b}, min(pwelchValues(isfinite(pwelchValues))), ...
        max(pwelchValues(isfinite(pwelchValues))), ...
        mean(pwelchValues(isfinite(pwelchValues))), ...
        sum(isnan(pwelchValues)));
end