% Create a datastore for EEG data
dataDir = '/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/eeg_recordings/Trimmed test day 2.0/';
tds = tabularTextDatastore(dataDir, 'IncludeSubfolders', true, 'FileExtensions', '.txt');

% Filter files to include only those containing "_trimmed" in their name
allFiles = tds.Files;
filteredFiles = allFiles(contains(allFiles, '_trimmed'));

% Further filter to include only files from subdirectories 1, 2, 3, 4, 5, 6
validDirs = {[filesep '1' filesep], [filesep '2' filesep], [filesep '3' filesep], [filesep '4' filesep], ...
             [filesep '5' filesep], [filesep '6' filesep]};
dirFilter = cellfun(@(f) any(contains(f, validDirs)), filteredFiles);
filteredFiles = filteredFiles(dirFilter);

% Update the datastore to use only filtered files
tds.Files = filteredFiles;

% Set ReadSize to read one complete file at a time
tds.ReadSize = 'file';

% Preallocate cell array based on number of files
numFiles = numel(tds.Files);
% 1 filename + 6 bands × 4 stats = 25 columns total
CalculatedValues = cell(numFiles, 25);

% Define the bands to analyze
bands = {'clippedSignal', 'theta', 'delta', 'alpha', 'beta', 'gamma'};

% Read and process the data
fileIndex = 1;
while hasdata(tds)
    eegData = read(tds);
    
    % Extract filename without path
    [~, name, ext] = fileparts(tds.Files{fileIndex});
    filenameOnly = [name, ext];
    
    % Store filename
    CalculatedValues{fileIndex, 1} = filenameOnly;
    
    % Calculate statistics for each band
    colIndex = 2;
    for b = 1:length(bands)
        bandName = bands{b};
        
        % Check if column exists in the data
        if ismember(bandName, eegData.Properties.VariableNames)
            bandData = eegData.(bandName);
            
            % Calculate statistics
            CalculatedValues{fileIndex, colIndex} = mean(bandData);
            CalculatedValues{fileIndex, colIndex + 1} = std(bandData);
            CalculatedValues{fileIndex, colIndex + 2} = var(bandData);
            CalculatedValues{fileIndex, colIndex + 3} = median(bandData);
        else
            % If column doesn't exist, fill with NaN
            CalculatedValues{fileIndex, colIndex} = NaN;
            CalculatedValues{fileIndex, colIndex + 1} = NaN;
            CalculatedValues{fileIndex, colIndex + 2} = NaN;
            CalculatedValues{fileIndex, colIndex + 3} = NaN;
        end
        
        colIndex = colIndex + 4;
    end
    
    fileIndex = fileIndex + 1;
end

% Create variable names for the table
varNames = {'Filename'};
for b = 1:length(bands)
    bandName = bands{b};
    varNames = [varNames, ...
                {['Mean_' bandName], ['StdDev_' bandName], ...
                 ['Variance_' bandName], ['Median_' bandName]}];
end

% Convert to table
resultsTable = cell2table(CalculatedValues, 'VariableNames', varNames);

% Display results
disp(resultsTable);
disp("done");

% Save to CSV
outputFile = 'EEG_All_Bands_Statistics.csv';
writetable(resultsTable, outputFile);
fprintf('Results saved to %s\n', outputFile);

% Display filtered files for verification
disp('Files to be processed:');
disp(tds.Files);