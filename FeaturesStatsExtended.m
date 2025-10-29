%% --- EEG Band Power & Pwelch Stats (Robust) ---
clear; clc;

%% --- SETTINGS ---
dataDir = '/Users/jacknilsen/MATLABRepo/Jon - matlab/Source/ExportedCSVs_Brainwave_Types';
outputDir = '/Users/jacknilsen/MATLABRepo/feature/New';
outputFile = fullfile(outputDir, 'EEG_BandPower_Pwelch_Statistics.csv');

bands = {'clippedSignal', 'delta', 'theta', 'alpha', 'beta', 'gamma'};
fs = 1000; % Sampling frequency (Hz) - adjust if needed

%% --- CREATE DATASTORE ---
tds = tabularTextDatastore(dataDir, ...
    'IncludeSubfolders', true, ...
    'FileExtensions', '.csv', ...
    'ReadVariableNames', true);

% Skip previously saved summary CSVs
tds.Files = tds.Files(~contains(tds.Files, 'EEG_'));

numFiles = numel(tds.Files);
if numFiles == 0
    error('No CSV files found to process!');
end
disp('Files to process:');
disp(tds.Files);

tds.ReadSize = 'file';

%% --- PREALLOCATE RESULTS ---
numBands = numel(bands);
numCols = 1 + 2*numBands; % Filename + (BandPower + PwelchTotal) for each band
CalculatedValues = cell(numFiles, numCols);

varNames = {'Filename'};
for i = 1:numBands
    varNames{end+1} = ['BandPower_' bands{i}];
    varNames{end+1} = ['Pwelch_TotalPower_' bands{i}];
end

%% --- PROCESS FILES ---
fprintf('\nProcessing files...\n');

for fileIndex = 1:numFiles
    try
        eegData = read(tds);
    catch
        warning('Skipping file %s: could not read.', tds.Files{fileIndex});
        continue;
    end
    
    % Extract filename
    [~, name, ext] = fileparts(tds.Files{fileIndex});
    CalculatedValues{fileIndex, 1} = [name, ext];
    
    colIdx = 2;
    
    for b = 1:numBands
        bandName = bands{b};
        
        % Try to find column by name
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        if isempty(colID)
            warning('File %s: Column "%s" not found. Using NaN.', name, bandName);
            CalculatedValues{fileIndex, colIdx} = NaN;
            CalculatedValues{fileIndex, colIdx+1} = NaN;
            colIdx = colIdx + 2;
            continue;
        end
        
        signal = eegData{:, colID};
        
        % Convert to numeric if needed
        if iscell(signal)
            signal = str2double(signal);
        elseif isstring(signal)
            signal = str2double(cellstr(signal));
        end
        signal = signal(~isnan(signal) & isfinite(signal));
        
        if isempty(signal)
            CalculatedValues{fileIndex, colIdx} = NaN;
            CalculatedValues{fileIndex, colIdx+1} = NaN;
        else
            % Band power
            try
                CalculatedValues{fileIndex, colIdx} = bandpower(signal, fs);
            catch
                CalculatedValues{fileIndex, colIdx} = NaN;
            end
            
            % Total power using pwelch
            try
                [pxx,f] = pwelch(signal,[],[],[],fs);
                df = f(2)-f(1);
                CalculatedValues{fileIndex, colIdx+1} = sum(pxx)*df;
            catch
                CalculatedValues{fileIndex, colIdx+1} = NaN;
            end
        end
        
        colIdx = colIdx + 2;
    end
end

%% --- SAVE RESULTS ---
resultsTable = cell2table(CalculatedValues, 'VariableNames', varNames);

if ~exist(outputDir, 'dir')
    mkdir(outputDir);
end

writetable(resultsTable, outputFile);
fprintf('\n✓ Results saved to %s\n', outputFile);
fprintf('Processed %d files.\n', numFiles);
