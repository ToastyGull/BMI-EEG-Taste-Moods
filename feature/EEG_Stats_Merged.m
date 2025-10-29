%% --- EEG All Bands Statistics Generator (Merged & Corrected) ---
% This script combines functionality from FeaturesStatsStandard.m and 
% FeaturesStatsExtended.m, removing band power calculations as requested.
% 
% Calculates: Mean, StdDev, Variance, Median for each EEG band
% Outputs: Single CSV file with all statistics

clear; clc;

%% --- SETTINGS ---

dataDir = 'C:\Users\gullw\Documents\MATLAB\Jon - matlab\Source\ExportedCSVs_Brainwave_Types';

outputDir = 'C:\Users\gullw\Documents\MATLAB\feature\by reccording';

outputFile = fullfile(outputDir, 'EEG_All_Bands_Statistics.csv');

bands = {'clippedSignal', 'delta', 'theta', 'alpha', 'beta', 'gamma'};

stats = {'Mean', 'StdDev', 'Variance', 'Median'};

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

% Build variable names: Filename + (Mean, StdDev, Variance, Median) for each band
varNames = {'Filename'};

for b = 1:numel(bands)
    for s = 1:numel(stats)
        varNames{end+1} = [stats{s} '_' bands{b}];
    end
end

numCols = 1 + numel(bands) * numel(stats);
CalculatedValues = cell(numFiles, numCols);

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
    
    colIdx = 2; % Start after filename
    
    % Loop through each band
    for b = 1:numel(bands)
        bandName = bands{b};
        
        % Find column by name (case-insensitive)
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        
        if isempty(colID)
            warning('File %s: Column "%s" not found. Using NaN.', name, bandName);
            values = nan(1, numel(stats));
        else
            % Extract column data
            columnData = eegData{:, colID};
            
            % Convert non-numeric to numeric if needed
            if iscell(columnData)
                columnData = str2double(columnData);
            elseif isstring(columnData)
                columnData = str2double(cellstr(columnData));
            end
            
            % Remove NaNs and non-finite values
            columnData = columnData(~isnan(columnData) & isfinite(columnData));
            
            if isempty(columnData)
                values = nan(1, numel(stats));
            else
                % Calculate statistics: Mean, StdDev, Variance, Median
                values = [mean(columnData), std(columnData), var(columnData), median(columnData)];
            end
        end
        
        % Store statistics
        CalculatedValues(fileIndex, colIdx:(colIdx+numel(stats)-1)) = num2cell(values);
        colIdx = colIdx + numel(stats);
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
fprintf('✓ Output columns: %d (Filename + %d statistics × %d bands)\n', ...
    numCols, numel(stats), numel(bands));

%% --- DISPLAY RESULTS ---

disp(' ');
disp('=== RESULTS TABLE (First 5 rows) ===');
if height(resultsTable) > 5
    disp(resultsTable(1:5, :));
else
    disp(resultsTable);
end