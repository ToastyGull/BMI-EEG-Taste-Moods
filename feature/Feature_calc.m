% Create a datastore for EEG data
dataDir = '/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/eeg_recordings/Trimmed test day 2.0/';
tds = tabularTextDatastore(dataDir, 'IncludeSubfolders', true, 'FileExtensions', '.txt');

% Filter files to include only those containing "_trimmed" in their name
allFiles = tds.Files;
filteredFiles = allFiles(contains(allFiles, '_trimmed'));

% Further filter to include only files from subdirectories 1, 2, 3, 4, 5, 6
validDirs = {[filesep '1' filesep], [filesep '2' filesep], [filesep '3' filesep], [filesep '4' filesep], ...
[filesep '5' filesep], [filesep '6' filesep]};dirFilter = cellfun(@(f) any(contains(f, validDirs)), filteredFiles);
filteredFiles = filteredFiles(dirFilter);

% Update the datastore to use only filtered files
tds.Files = filteredFiles;

% Set ReadSize to read one complete file at a time
tds.ReadSize = 'file';

% Preallocate cell array based on number of files
numFiles = numel(tds.Files);
CalculatedValues = cell(numFiles, 2);

% Read and process the data
fileIndex = 1;
while hasdata(tds)
    eegData = read(tds);

    % Extract second column data
    column2Data = eegData{:, 2};
    
    % Calculate the mean of all EEG data
    meanEEG = mean(column2Data);
    stdEEG = std(column2Data);
    varEEG = var(column2Data);
    medianEEG = median(column2Data);

    % % Get the current filename
    % currentFile = tds.Files{fileIndex};
    % % a comment that says somth important!!!!!

    % Extract filename without path
    [~, name, ext] = fileparts(tds.Files{fileIndex});
    filenameOnly = [name, ext];
    
    % Store results
    CalculatedValues{fileIndex, 1} = filenameOnly;
    CalculatedValues{fileIndex, 2} = meanEEG;
    CalculatedValues{fileIndex, 3} = stdEEG;
    CalculatedValues{fileIndex, 4} = varEEG;
    CalculatedValues{fileIndex, 5} = medianEEG;
    

    fileIndex = fileIndex + 1;
end

% Convert to table
resultsTable = cell2table(CalculatedValues, 'VariableNames', {'Filename', 'Mean', 'std', 'var', 'median'});

% Display results
disp(resultsTable);
disp("done");

% Display filtered files for verification
disp('Files to be processed:');
disp(tds.Files);