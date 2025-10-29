opts = detectImportOptions('taste rating record.xlsx', 'Sheet', 'Test Set');
% Optional: adjust DataRange if necessary, or remove for full sheet import
% opts.DataRange = 'A2:Z100';
metaTestTable = readtable('taste rating record.xlsx', opts);

files = dir(fullfile('TestSet', '**', '*.txt'));
fs = 1000;

fileName = files.name;
filePath = files.folder;
fullFilePath = fullfile(filePath, fileName);

dataset = importdata(fullFilePath);
testset = dataset.data(:, 6);

numSegments = height(metaTestTable);
segments = cell(numSegments, 1);

for i = 1:numSegments
    startTime = metaTestTable.Start_s_(i);
    stopTime = metaTestTable.End_s_(i);
    
    startSample = floor(startTime * fs) + 1;  
    stopSample = floor(stopTime * fs);
    
    if startSample < 1 || stopSample > length(testset)
        warning('Segment %d out of signal bounds. Skipped.', i);
        segments{i} = [];
    else
        segments{i} = testset(startSample:stopSample);
        sampleLength = stopTime - startTime;
        disp(['Trimmed from ' num2str(startTime) ' to ' num2str(stopTime) ...
            ': New Length= ' num2str(sampleLength) 's']);
    end
end

metaTestTable.SignalSegment = segments;
disp(['First segment length: ' num2str(length(segments{1})) ' samples']);

% Define bandpass filters
deltaRange = [1 4];
thetaRange = [4 8];
alphaRange = [8 13];
betaRange = [13 30];
gammaRange = [30 45];

if ~exist('ExportedTestSetBrainwaves', 'dir')
    mkdir('ExportedTestSetBrainwaves');
end

for i = 1:height(metaTestTable)
    segment = segments{i};
    if isempty(segment)
        continue;  % Skip empty segments
    end
    
    rating = metaTestTable.Rating(i);
    type = metaTestTable.LiquidName{i};
    
    % Optionally sanitize type string for file name here
    
    % Filter bands
    deltaSig = bandpass(segment, deltaRange, fs);
    thetaSig = bandpass(segment, thetaRange, fs);
    alphaSig = bandpass(segment, alphaRange, fs);
    betaSig = bandpass(segment, betaRange, fs);
    gammaSig = bandpass(segment, gammaRange, fs);
    
    N = length(segment);
    t_ms = (0:N-1)' / fs * 1000;
    
    T = table(t_ms, ...
        repmat({char(type)}, N, 1), ...
        segment(:), ...
        deltaSig(:), thetaSig(:), alphaSig(:), betaSig(:), gammaSig(:), ...
        repmat(rating, N, 1), ...
        'VariableNames', {'time_ms', 'type', 'unfiltered', 'delta', 'theta', 'alpha', 'beta', 'gamma', 'rating'});
    
    csvFileName = fullfile('ExportedTestSetBrainwaves', [char(type) '_segment_' num2str(i) '.csv']);
    writetable(T, csvFileName);
    
    fprintf('Saved segment %d to %s\n', i, csvFileName);
end


folderName = 'ExportedTestSetBrainwaves';

% List all CSV files in the folder
csvFiles = dir(fullfile(folderName, '*.csv'));

combinedTable = table();

for k = 1:length(csvFiles)
    % Full path for each CSV file
    filePath = fullfile(folderName, csvFiles(k).name);
    
    % Read the CSV as a table
    currentTable = readtable(filePath);
    
    % Vertically concatenate the current table
    combinedTable = [combinedTable; currentTable];
end

% Save the combined table to a new CSV file
outputFile = fullfile(pwd, 'combined_testset_brainwaves.csv');
writetable(combinedTable, outputFile);

fprintf('Concatenated %d files into %s\n', length(csvFiles), outputFile);
