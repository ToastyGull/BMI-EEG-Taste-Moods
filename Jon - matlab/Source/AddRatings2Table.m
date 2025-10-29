%% Add Ratings - COMPLETE with Manual C-file Entries

% Load combined table
if ~exist('combinedTable', 'var')
    load('EEG_Combined_64Classes.mat', 'combinedTable', 'fileNames');
end

fprintf('Combined table: %d rows × %d columns\n', ...
    height(combinedTable), width(combinedTable));

% STEP 1: Read Excel for non-C files
excelFile = 'taste rating record.xlsx';
sheetName = '6 Round Set - 2';

fprintf('\nReading Excel file for numeric IDs...\n');
opts = detectImportOptions(excelFile, 'Sheet', sheetName);
opts.DataRange = 'A2';
ratingData = readtable(excelFile, opts);

roundCol = ratingData{:, 5};
ratingCol = ratingData{:, 2};

validRows = ~isnan(ratingCol) & ~isnan(roundCol);
roundIdentifiers = roundCol(validRows);
ratings = ratingCol(validRows);

% STEP 2: Create rating map with numeric IDs
ratingMap = containers.Map();

for i = 1:length(roundIdentifiers)
    if isnumeric(roundIdentifiers(i))
        idStr = upper(strtrim(num2str(roundIdentifiers(i))));
        if ~ratingMap.isKey(idStr)
            ratingMap(idStr) = ratings(i);
        end
    end
end

fprintf('Loaded %d numeric ratings from Excel\n', ratingMap.Count);

% STEP 3: MANUALLY ADD ALL C-FILE RATINGS
% Based on your Excel file data (all C-files are rated 1)
fprintf('\nAdding manual ratings for C-files...\n');

% All C-files (control/water samples) have rating 1
cFiles = {'1.C1', '1.C2', '2.C1', '2.C2', '3.C1', '3.C2', '3.C3', ...
          '4.C1', '4.C2', '5.C1', '5.C2', '6.C1', '6.C2'};

for i = 1:length(cFiles)
    ratingMap(cFiles{i}) = 1;  % All C-files are water controls, rated 1
    fprintf('  Added %s -> Rating 1\n', cFiles{i});
end

fprintf('\nTotal rating map entries: %d\n', ratingMap.Count);

% STEP 4: Extract file identifiers
fprintf('\nExtracting file identifiers...\n');

fileIdentifiers = cell(height(combinedTable), 1);

for i = 1:height(combinedTable)
    recordingID = char(combinedTable.RecordingID(i));
    
    % Extract before first space
    spacePos = strfind(recordingID, ' ');
    
    if ~isempty(spacePos)
        identifier = recordingID(1:spacePos(1)-1);
    else
        % Fallback to regex
        pattern = '^(\d+\.[cC]?\d+)';
        tokens = regexp(recordingID, pattern, 'match');
        if ~isempty(tokens)
            identifier = tokens{1};
        else
            identifier = recordingID;
        end
    end
    
    % Convert to uppercase
    fileIdentifiers{i} = upper(strtrim(identifier));
end

uniqueIds = unique(fileIdentifiers);
fprintf('Extracted %d unique identifiers\n', length(uniqueIds));

% STEP 5: Map ratings
fprintf('\nMapping ratings...\n');

Rating = zeros(height(combinedTable), 1);
matchedCount = 0;
unmatchedIds = {};

for i = 1:height(combinedTable)
    identifier = fileIdentifiers{i};
    
    if ratingMap.isKey(identifier)
        Rating(i) = ratingMap(identifier);
        matchedCount = matchedCount + 1;
    else
        Rating(i) = NaN;
        if ~ismember(identifier, unmatchedIds)
            unmatchedIds{end+1} = identifier;
        end
    end
end

fprintf('\n=== Matching Results ===\n');
fprintf('Matched: %d / %d observations (%.1f%%)\n', ...
    matchedCount, height(combinedTable), ...
    100 * matchedCount / height(combinedTable));

if ~isempty(unmatchedIds)
    fprintf('\n⚠ WARNING: Still unmatched (%d):\n', length(unmatchedIds));
    for i = 1:length(unmatchedIds)
        fprintf('  %s\n', unmatchedIds{i});
    end
else
    fprintf('\n✓ ALL FILES MATCHED!\n');
end

% STEP 6: Add Rating column
combinedTable.Rating = Rating;

fprintf('\n✓ Rating column added\n');

% STEP 7: Display distribution
fprintf('\n=== Rating Distribution ===\n');
fprintf('  Rating 0: %d obs (%.1f%%)\n', ...
    sum(Rating == 0), 100*sum(Rating == 0)/height(combinedTable));
fprintf('  Rating 1: %d obs (%.1f%%)\n', ...
    sum(Rating == 1), 100*sum(Rating == 1)/height(combinedTable));
fprintf('  Rating 2: %d obs (%.1f%%)\n', ...
    sum(Rating == 2), 100*sum(Rating == 2)/height(combinedTable));
if sum(isnan(Rating)) > 0
    fprintf('  Missing:  %d obs (%.1f%%)\n', ...
        sum(isnan(Rating)), 100*sum(isnan(Rating))/height(combinedTable));
end

% Display by unique recording
fprintf('\n=== Ratings by Recording Type ===\n');
uniqueRecordings = categories(combinedTable.RecordingID);

% Show all C-files
fprintf('\nControl files (C-files):\n');
for i = 1:length(uniqueRecordings)
    recording = uniqueRecordings{i};
    if contains(upper(recording), 'C1') || contains(upper(recording), 'C2') || contains(upper(recording), 'C3')
        recordingRows = combinedTable.RecordingID == recording;
        rating = unique(combinedTable.Rating(recordingRows));
        fprintf('  %s: Rating %d (%d obs)\n', recording, rating, sum(recordingRows));
    end
end

% Show first 10 regular files
fprintf('\nRegular files (first 10):\n');
count = 0;
for i = 1:length(uniqueRecordings)
    recording = uniqueRecordings{i};
    if ~contains(upper(recording), 'C1') && ~contains(upper(recording), 'C2') && ~contains(upper(recording), 'C3')
        recordingRows = combinedTable.RecordingID == recording;
        rating = unique(combinedTable.Rating(recordingRows));
        fprintf('  %s: Rating %d\n', recording, rating);
        count = count + 1;
        if count >= 10, break; end
    end
end

% STEP 8: Save
outputFile = 'EEG_Combined_64Classes_WithRatings.mat';
save(outputFile, 'combinedTable', 'fileNames');

fprintf('\n✓ COMPLETE - Saved to: %s\n', outputFile);
fprintf('  Final: %d rows × %d columns\n', ...
    height(combinedTable), width(combinedTable));

% Define save directory and filename
saveDirectory = '/Users/jacknilsen/MATLAB EXPORT STUFF';
csvFileName = 'EEG_Combined_64Classes_WithRatings.csv';
matFileName = 'EEG_Combined_64Classes_WithRatings.mat';

% Create full file paths
csvFilePath = fullfile(saveDirectory, csvFileName);
matFilePath = fullfile(saveDirectory, matFileName);

% Save as CSV
writetable(combinedTable, csvFilePath);
fprintf('\n✓ CSV COMPLETE - Saved to: %s\n', csvFilePath);

% Also save as MAT file (for faster loading in MATLAB later)
save(matFilePath, 'combinedTable', 'fileNames');
fprintf('✓ MAT COMPLETE - Saved to: %s\n', matFilePath);

fprintf('  Final: %d rows × %d columns\n', ...
    height(combinedTable), width(combinedTable));


% Final verification
fprintf('\n=== FINAL VERIFICATION ===\n');
if sum(isnan(Rating)) == 0
    fprintf('✓ SUCCESS: All %d files have ratings!\n', length(uniqueRecordings));
else
    fprintf('⚠ %d observations still missing ratings\n', sum(isnan(Rating)));
end
