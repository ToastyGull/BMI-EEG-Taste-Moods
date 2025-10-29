%% --- EEG All Bands Statistics Generator (No filters, safe) ---

clear; clc;

%% --- SETTINGS ---
dataDir = '/Users/jacknilsen/MATLABRepo/Jon - matlab/Source/ExportedCSVs_Brainwave_Types';
outputDir = '/Users/jacknilsen/MATLABRepo/feature/New';
outputFile = fullfile(outputDir, 'EEG_All_Bands_Statistics.csv');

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

disp('Files to be processed:');
disp(tds.Files);

%% --- PREALLOCATE RESULTS ---
bands = {'clippedSignal', 'delta', 'theta', 'alpha', 'beta', 'gamma'};
stats = {'Mean', 'StdDev', 'Variance', 'Median'};

varNames = {'Filename'};
for b = 1:numel(bands)
    for s = 1:numel(stats)
        varNames{end+1} = [stats{s} '_' bands{b}];
    end
end

CalculatedValues = cell(numFiles, 1 + numel(bands)*numel(stats));

%% --- PROCESS FILES ---
for fileIndex = 1:numFiles
    eegData = read(tds);
    
    % Extract filename
    [~, name, ext] = fileparts(tds.Files{fileIndex});
    CalculatedValues{fileIndex, 1} = [name, ext];
    
    colIdx = 2; % start after filename
    
    % Loop through each band
    for b = 1:numel(bands)
        if b > width(eegData)
            warning('File %s has fewer columns than expected.', tds.Files{fileIndex});
            values = nan(1, numel(stats));
        else
            columnData = eegData{:, b};
            
            % Convert non-numeric to numeric
            if iscell(columnData)
                columnData = str2double(columnData);
            elseif isstring(columnData)
                columnData = str2double(cellstr(columnData));
            end
            
            % Remove NaNs and non-finite
            columnData = columnData(~isnan(columnData) & isfinite(columnData));
            
            if isempty(columnData)
                values = nan(1, numel(stats));
            else
                values = [mean(columnData), std(columnData), var(columnData), median(columnData)];
            end
        end
        
        % Store stats
        CalculatedValues(fileIndex, colIdx:(colIdx+numel(stats)-1)) = num2cell(values);
        colIdx = colIdx + numel(stats);
    end
end

%% --- CONVERT TO TABLE AND SAVE ---
resultsTable = cell2table(CalculatedValues, 'VariableNames', varNames);

if ~exist(outputDir, 'dir')
    mkdir(outputDir);
end

writetable(resultsTable, outputFile);
fprintf('✅ Results saved to %s\n', outputFile);
disp(resultsTable);
