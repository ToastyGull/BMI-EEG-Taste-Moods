%% Complete Workflow: 64 EEG Files with Variable Lengths

% Parameters
dataDirectory = '/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/Jon - matlab/Source/ExportedCSVs_Brainwave_Types';
fileExtension = '*.csv'; % or '*.csv', '*.txt', etc.

% Get file list
filePattern = fullfile(dataDirectory, fileExtension);
fileList = dir(filePattern);
numFiles = length(fileList);

fprintf('Found %d files in directory\n', numFiles);

% Preallocate storage
allTables = cell(numFiles, 1);
fileNames = cell(numFiles, 1);

% Load data from all files
fprintf('\nLoading data files...\n');
for i = 1:numFiles
    % Full path
    filePath = fullfile(fileList(i).folder, fileList(i).name);
    
    % Load based on file type
    if endsWith(fileList(i).name, '*.mat')
        % For .mat files, load and extract table variable
        loadedData = load(filePath);
        % Assumes the mat file contains a table variable
        % Adjust variable name as needed
        varNames = fieldnames(loadedData);
        allTables{i} = loadedData.(varNames{1});
    elseif endsWith(fileList(i).name, '.csv')
        % For CSV files
        allTables{i} = readtable(filePath);
    else
        error('Unsupported file format');
    end
    
    % Extract filename without extension
    [~, fileNames{i}, ~] = fileparts(fileList(i).name);
    
    % Progress indicator
    if mod(i, 10) == 0
        fprintf('  Loaded %d/%d files\n', i, numFiles);
    end
end

fprintf('All files loaded successfully\n');

% Verify column structure consistency
fprintf('\nVerifying data structure...\n');
referenceVarNames = allTables{1}.Properties.VariableNames;
allConsistent = true;

for i = 2:numFiles
    if ~isequal(allTables{i}.Properties.VariableNames, referenceVarNames)
        fprintf('ERROR: File %s has inconsistent columns\n', fileNames{i});
        allConsistent = false;
    end
end

if ~allConsistent
    error('Tables have inconsistent column structures');
end

fprintf('✓ All tables have 7 consistent columns\n');

% Display table length information
tableLengths = cellfun(@height, allTables);
fprintf('\nTable length statistics:\n');
fprintf('  Min:    %d rows\n', min(tableLengths));
fprintf('  Max:    %d rows\n', max(tableLengths));
fprintf('  Mean:   %.1f rows\n', mean(tableLengths));
fprintf('  Median: %.1f rows\n', median(tableLengths));
fprintf('  Std:    %.1f rows\n', std(tableLengths));

% Combine all tables with filename-based labels
fprintf('\nCombining tables with class labels...\n');
combinedTable = table();

for i = 1:numFiles
    currentTable = allTables{i};
    
    % Add class label column using filename
    numRows = height(currentTable);
    currentTable.RecordingID = repmat(categorical({fileNames{i}}), numRows, 1);
    
    % Vertical concatenation (handles different lengths automatically)
    combinedTable = vertcat(combinedTable, currentTable);
    
    % Progress
    if mod(i, 10) == 0
        fprintf('  Combined %d/%d tables\n', i, numFiles);
    end
end

fprintf('Table combination complete\n');

% Final data summary
fprintf('\n=== Final Dataset Summary ===\n');
fprintf('Total observations: %d\n', height(combinedTable));
fprintf('Total variables: %d (including response)\n', width(combinedTable));
fprintf('Predictor variables: %d\n', width(combinedTable) - 1);
fprintf('Number of classes: %d\n', length(unique(combinedTable.RecordingID)));
fprintf('Response variable name: RecordingID\n');

% Verify no missing data
missingCount = sum(ismissing(combinedTable), 1);
if any(missingCount > 0)
    fprintf('\nWARNING: Missing data detected:\n');
    varNames = combinedTable.Properties.VariableNames;
    for i = 1:length(missingCount)
        if missingCount(i) > 0
            fprintf('  %s: %d missing values\n', varNames{i}, missingCount(i));
        end
    end
else
    fprintf('\n✓ No missing data detected\n');
end

% Define save directory
saveDirectory = '/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/Jon - matlab/Source';
fullFilePath = fullfile(saveDirectory, 'EEG_Combined_64Classes.mat');

% Save combined table 
fprintf('\nSaving combined table...\n');
save(fullFilePath, 'combinedTable', 'fileNames');
fprintf('Data saved to: EEG_Combined_64Classes.mat\n');



% Display sample of combined data
fprintf('\nFirst 5 rows of combined data:\n');
disp(head(combinedTable, 5));

fprintf('\n=== Data preparation complete ===\n');
fprintf('Ready for import into Classification Learner\n');
