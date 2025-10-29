%% Diagnostic Script - Examine RecordingID Format

% Load combined table
if ~exist('combinedTable', 'var')
    load('EEG_Combined_64Classes.mat', 'combinedTable', 'fileNames');
end

fprintf('=== DIAGNOSTIC REPORT ===\n\n');
fprintf('Combined table: %d rows × %d columns\n\n', ...
    height(combinedTable), width(combinedTable));

% 1. Show unique RecordingIDs
uniqueRecordings = categories(combinedTable.RecordingID);
fprintf('1. UNIQUE RECORDING IDs (%d total):\n', length(uniqueRecordings));
fprintf('   First 20:\n');
for i = 1:min(20, length(uniqueRecordings))
    fprintf('   %2d. %s\n', i, uniqueRecordings{i});
end

% 2. Show the fileNames array
fprintf('\n2. ORIGINAL FILENAMES from fileNames array:\n');
fprintf('   First 20:\n');
for i = 1:min(20, length(fileNames))
    fprintf('   %2d. %s\n', i, fileNames{i});
end

% 3. Test different extraction methods
fprintf('\n3. TESTING EXTRACTION METHODS:\n\n');

% Method A: Extract before first dash
fprintf('   Method A: Extract before first dash\n');
for i = 1:min(5, length(uniqueRecordings))
    recordingID = char(uniqueRecordings{i});
    dashPos = strfind(recordingID, '-');
    if ~isempty(dashPos)
        extracted = recordingID(1:dashPos(1)-1);
    else
        extracted = recordingID;
    end
    fprintf('   %s → ''%s''\n', recordingID, extracted);
end

% Method B: Extract before first underscore
fprintf('\n   Method B: Extract before first underscore\n');
for i = 1:min(5, length(uniqueRecordings))
    recordingID = char(uniqueRecordings{i});
    underscorePos = strfind(recordingID, '_');
    if ~isempty(underscorePos)
        extracted = recordingID(1:underscorePos(1)-1);
    else
        extracted = recordingID;
    end
    fprintf('   %s → ''%s''\n', recordingID, extracted);
end

% Method C: Extract using regex pattern (X.X or X.CX)
fprintf('\n   Method C: Extract using regex pattern\n');
for i = 1:min(5, length(uniqueRecordings))
    recordingID = char(uniqueRecordings{i});
    pattern = '^(\d+\.\d+|\d+\.C\d+)';
    tokens = regexp(recordingID, pattern, 'match');
    if ~isempty(tokens)
        extracted = tokens{1};
    else
        extracted = 'NO MATCH';
    end
    fprintf('   %s → ''%s''\n', recordingID, extracted);
end

% 4. What identifiers do we expect?
fprintf('\n4. EXPECTED IDENTIFIERS (from Excel file):\n');
fprintf('   Should be: 1.1, 1.2, 1.3, ..., 6.9, 1.C1, 1.C2, etc.\n');
fprintf('   Total expected: 64 unique identifiers\n');

fprintf('\n=== END DIAGNOSTIC ===\n\n');

fprintf('Please share this output so we can see the exact format!\n');
