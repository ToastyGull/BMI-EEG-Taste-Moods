% Create a datastore for EEG data
dataDir = '/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/eeg_recordings/Copy_of_Trimmed test day 2.0/1';
tds = tabularTextDatastore(dataDir, 'IncludeSubfolders', true, 'FileExtensions', '.txt');

% Set ReadSize to read one complete file at a time
tds.ReadSize = 'file';

% Preallocate cell array based on number of files
numFiles = numel(tds.Files);
CalculatedValues = cell(numFiles, 2);

% Read and process the data
fileIndex = 1;
while hasdata(tds)
    eegData = read(tds);
    
    % Calculate the mean of all EEG data
    meanEEG = mean(eegData{:,:}, 'all');
    
    % Get the current filename
    currentFile = tds.Files{fileIndex};
    % a comment that says somth important!!!!!
    
    % Store results
    CalculatedValues{fileIndex, 1} = currentFile;
    CalculatedValues{fileIndex, 2} = meanEEG;
    
    fileIndex = fileIndex + 1;
end

% Convert to table
resultsTable = cell2table(CalculatedValues, 'VariableNames', {'Filename', 'Mean'});

% Display results
disp(resultsTable);
disp("done");
