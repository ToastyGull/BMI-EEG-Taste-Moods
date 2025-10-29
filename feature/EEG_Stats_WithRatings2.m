%% --- EEG All Bands Statistics Generator with Integrated Ratings ---
% Combines FeaturesStatsStandard.m, FeaturesStatsExtended.m, and AddRatings2Table.m
% 
% This unified script:
% 1. Reads Excel file for ratings (handles both numeric and C-file entries)
% 2. Processes all EEG data CSV files and calculates statistics
% 3. Automatically appends ratings to the corresponding rows
% 4. Maintains data integrity - all original data remains pure
%
% Calculates: Mean, StdDev, Variance, Median, Pwelch Total Power, 
%             Relative Power, and Rating for each EEG band
%
% Output: Single CSV file with all statistics including ratings

clear; clc;

%% --- SETTINGS ---

dataDir = 'C:\Users\gullw\Documents\MATLAB\Jon - matlab\Source\segmented files';
outputDir = 'C:\Users\gullw\Documents\MATLAB\feature\by segment';
outputFile = fullfile(outputDir, 'EEG_All_Bands_Statistics_Segmented_WithRatings.csv');

% Excel file for ratings
excelFile = 'C:\Users\gullw\Documents\MATLAB\Jon - matlab\Source\taste rating record2.xlsx';
sheetName = '6 Round Set - 2';

bands = {'clippedSignal', 'delta', 'theta', 'alpha', 'beta', 'gamma'};
stats = {'Mean', 'StdDev', 'Variance', 'Median'};

fs = 1000; % Sampling frequency (Hz) - adjust if needed

%% ========== STEP 1: LOAD AND MAP RATINGS FROM EXCEL ==========

fprintf('=== STEP 1: LOADING RATINGS FROM EXCEL ===\n');
fprintf('Reading: %s\n', excelFile);
fprintf('Sheet: %s\n', sheetName);

% Read Excel file
opts = detectImportOptions(excelFile, 'Sheet', sheetName);
opts.DataRange = 'A2';

try
    ratingData = readtable(excelFile, opts);
    fprintf('✓ Excel file loaded successfully\n');
    fprintf('  Dimensions: %d rows × %d columns\n', height(ratingData), width(ratingData));
catch ME
    error('Failed to read Excel file. Error: %s\n', ME.message);
end

% Extract rating and round identifier columns
% Adjust column indices based on your Excel structure
roundCol = ratingData{:, 5};  % Round identifier column
ratingCol = ratingData{:, 2};  % Rating column

% Filter for valid rows (non-NaN values)
validRows = ~isnan(ratingCol) & ~isnan(roundCol);
roundIdentifiers = roundCol(validRows);
ratings = ratingCol(validRows);

% Create rating map from Excel data (numeric IDs and C-files)
ratingMap = containers.Map('KeyType', 'char', 'ValueType', 'double');

% Add numeric ratings from Excel
for i = 1:length(roundIdentifiers)
    if isnumeric(roundIdentifiers(i)) || isstring(roundIdentifiers(i))
        % Convert to string key
        idStr = upper(strtrim(num2str(roundIdentifiers(i))));
        
        % Only add if not already present (first occurrence wins)
        if ~ratingMap.isKey(idStr)
            ratingMap(idStr) = ratings(i);
        end
    end
end

fprintf('\n✓ Loaded %d numeric ratings from Excel\n', ratingMap.Count);

% Manually add C-file ratings (control files)
% Update this list based on your actual C-files in the data
fprintf('\nAdding control file (C-file) ratings...\n');

cFiles = {'1.C1', '1.C2', '2.C1', '2.C2', '3.C1', '3.C2', '3.C3', ...
          '4.C1', '4.C2', '5.C1', '5.C2', '6.C1', '6.C2'};

for i = 1:length(cFiles)
    ratingMap(cFiles{i}) = 1; % All C-files are controls, rated 1
end

fprintf('✓ Added %d control file ratings\n', length(cFiles));
fprintf('\n✓ TOTAL RATINGS AVAILABLE: %d\n', ratingMap.Count);

%% ========== STEP 2: CREATE DATASTORE FOR CSV FILES ==========

fprintf('\n=== STEP 2: SETTING UP DATA PROCESSING ===\n');
fprintf('Data directory: %s\n', dataDir);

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

fprintf('Files to be processed: %d\n\n', numFiles);

%% ========== STEP 3: PREALLOCATE RESULTS ARRAY ==========

fprintf('=== STEP 3: INITIALIZING RESULTS ARRAY ===\n');

numBands = numel(bands);
numStats = numel(stats);

% Column structure: Filename + (Mean + StdDev + Variance + Median + Pwelch + RelativePower) × bands + Rating
numCols = 1 + numBands * (numStats + 2) + 1; % +1 for Rating column at the end

CalculatedValues = cell(numFiles, numCols);

% Create variable names for output
varNames = {'Filename'};

for b = 1:numBands
    for s = 1:numStats
        varNames{end+1} = [stats{s} '_' bands{b}];
    end
    varNames{end+1} = ['Pwelch_TotalPower_' bands{b}];
    varNames{end+1} = ['RelativePower_' bands{b}];
end

varNames{end+1} = 'Rating'; % Add Rating as final column

fprintf('Output structure:\n');
fprintf('  Columns: %d\n', numCols);
fprintf('  Per band: 4 statistics + Pwelch power + Relative power\n');
fprintf('  Final column: Rating\n\n');

%% ========== STEP 4: EXTRACT FILE IDENTIFIERS FOR RATING MATCHING ==========

fprintf('=== STEP 4: EXTRACTING FILE IDENTIFIERS ===\n');

fileIdentifiers = cell(numFiles, 1);
fileList = tds.Files;

for i = 1:numFiles
    [~, name, ext] = fileparts(fileList{i});
    
    % Extract identifier from filename
    % Pattern: Extract portion before first space or underscore
    % Examples: "1.2-opensignals...", "1.1-opensignals..."
    % Should extract: "1.2" or "1.1"
    
    recordingID = [name, ext];
    
    % Try multiple extraction methods
    % Method 1: Extract numbers and dots before any space
    spacePos = strfind(recordingID, ' ');
    if ~isempty(spacePos)
        recordingID = recordingID(1:spacePos(1)-1);
    end
    
    % Method 2: Use regex to extract pattern like "1.2" or "1.1"
    pattern = '^(\d+\.\d+)'; % Matches "1.2", "1.1", etc.
    tokens = regexp(recordingID, pattern, 'match');
    
    if ~isempty(tokens)
        identifier = tokens{1};
    else
        % Fallback: use the filename as-is
        identifier = recordingID;
    end
    
    % Normalize: uppercase and trim whitespace
    fileIdentifiers{i} = upper(strtrim(identifier));
end

uniqueIds = unique(fileIdentifiers);
fprintf('Extracted %d unique identifiers from %d files\n', length(uniqueIds), numFiles);
fprintf('\nUnique identifiers found:\n');
for i = 1:min(20, length(uniqueIds)) % Show first 20
    fprintf('  %s\n', uniqueIds{i});
end
if length(uniqueIds) > 20
    fprintf('  ... and %d more\n', length(uniqueIds) - 20);
end

%% ========== STEP 5: PROCESS CSV FILES AND CALCULATE STATISTICS ==========

fprintf('\n=== STEP 5: PROCESSING FILES ===\n');

matchedRatings = 0; % Track successful rating matches
unmatchedIds = {};

for fileIndex = 1:numFiles
    
    % Read CSV file
    try
        eegData = read(tds);
    catch ME
        warning('Skipping file %d: could not read. Error: %s', ...
            fileIndex, ME.message);
        continue;
    end
    
    % Extract filename
    [~, name, ext] = fileparts(fileList{fileIndex});
    filename = [name, ext];
    CalculatedValues{fileIndex, 1} = filename;
    
    % Get file identifier for rating lookup
    identifier = fileIdentifiers{fileIndex};
    
    % ===== RATING LOOKUP (BEFORE PWELCH CALCULATIONS) =====
    fileRating = NaN;
    
    if ratingMap.isKey(identifier)
        fileRating = ratingMap(identifier);
        matchedRatings = matchedRatings + 1;
        ratingStatus = sprintf(' [RATING: %.0f]', fileRating);
    else
        ratingStatus = ' [NO RATING FOUND]';
        if ~ismember(identifier, unmatchedIds)
            unmatchedIds{end+1} = identifier;
        end
    end
    
    fprintf('\nFile %d/%d: %s (ID: %s)%s\n', ...
        fileIndex, numFiles, filename, identifier, ratingStatus);
    
    % ===== FIRST PASS: Calculate Pwelch total power for all bands =====
    
    pwelchPowers = zeros(1, numBands);
    totalPowerAllBands = 0;
    
    for b = 1:numBands
        bandName = bands{b};
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        
        if ~isempty(colID)
            signal = eegData{:, colID};
            
            % Ensure signal is a column vector
            if isrow(signal)
                signal = signal';
            end
            
            % Convert to numeric if needed
            if iscell(signal)
                signal = str2double(signal);
            elseif isstring(signal)
                signal = str2double(cellstr(signal));
            end
            
            % Convert to double for pwelch
            signal = double(signal);
            
            % Remove NaNs and non-finite values
            signal = signal(~isnan(signal) & isfinite(signal));
            
            if ~isempty(signal) && length(signal) > 1
                try
                    % Calculate Pwelch PSD estimate with frequency
                    [pxx_freq, f] = pwelch(signal, [], [], [], fs);
                    
                    % Calculate frequency bin width
                    if length(f) > 1
                        df = f(2) - f(1);
                        % Total power is integral of PSD
                        pwelchPowers(b) = sum(pxx_freq) * df;
                    else
                        pwelchPowers(b) = sum(pxx_freq);
                    end
                    
                    % Accumulate total power
                    if isfinite(pwelchPowers(b)) && pwelchPowers(b) > 0
                        totalPowerAllBands = totalPowerAllBands + pwelchPowers(b);
                    end
                    
                catch ME
                    fprintf('    Warning: Pwelch calculation failed for %s band\n', bandName);
                    pwelchPowers(b) = NaN;
                end
            else
                pwelchPowers(b) = NaN;
            end
        else
            pwelchPowers(b) = NaN;
        end
    end
    
    % ===== SECOND PASS: Store statistics and calculate relative power =====
    
    colIdx = 2; % Start after filename
    
    for b = 1:numBands
        bandName = bands{b};
        
        % Find column by name (case-insensitive)
        colID = find(strcmpi(eegData.Properties.VariableNames, bandName), 1);
        
        if isempty(colID)
            warning('File %s: Column "%s" not found. Using NaN.', name, bandName);
            values = nan(1, numStats);
            pwelchPower = NaN;
            relativePower = NaN;
        else
            % Extract column data
            columnData = eegData{:, colID};
            
            % Ensure column vector
            if isrow(columnData)
                columnData = columnData';
            end
            
            % Convert to numeric if needed
            if iscell(columnData)
                columnData = str2double(columnData);
            elseif isstring(columnData)
                columnData = str2double(cellstr(columnData));
            end
            
            % Convert to double
            columnData = double(columnData);
            
            % Remove NaNs and non-finite values
            columnData = columnData(~isnan(columnData) & isfinite(columnData));
            
            if isempty(columnData)
                values = nan(1, numStats);
                pwelchPower = NaN;
                relativePower = NaN;
            else
                % Calculate statistics: Mean, StdDev, Variance, Median
                values = [mean(columnData), std(columnData), var(columnData), median(columnData)];
                
                % Get Pwelch power (already calculated in first pass)
                pwelchPower = pwelchPowers(b);
                
                % Calculate relative power as percentage of total
                if isfinite(totalPowerAllBands) && totalPowerAllBands > 0 && isfinite(pwelchPower)
                    relativePower = (pwelchPower / totalPowerAllBands) * 100;
                else
                    relativePower = NaN;
                end
            end
        end
        
        % Store statistics (Mean, StdDev, Variance, Median)
        CalculatedValues(fileIndex, colIdx:(colIdx+numStats-1)) = num2cell(values);
        colIdx = colIdx + numStats;
        
        % Store Pwelch power
        CalculatedValues{fileIndex, colIdx} = pwelchPower;
        colIdx = colIdx + 1;
        
        % Store Relative Power
        CalculatedValues{fileIndex, colIdx} = relativePower;
        colIdx = colIdx + 1;
    end
    
    % ===== STORE RATING IN FINAL COLUMN =====
    CalculatedValues{fileIndex, end} = fileRating;
    
end

%% ========== STEP 6: CONVERT TO TABLE AND SAVE ==========

fprintf('\n=== STEP 6: SAVING RESULTS ===\n');

resultsTable = cell2table(CalculatedValues, 'VariableNames', varNames);

% Create output directory if it doesn't exist
if ~exist(outputDir, 'dir')
    mkdir(outputDir);
end

% Write to CSV
writetable(resultsTable, outputFile);

fprintf('✓ Results saved to: %s\n', outputFile);
fprintf('✓ Output file dimensions: %d rows × %d columns\n', height(resultsTable), width(resultsTable));

%% ========== STEP 7: DISPLAY SUMMARY AND VERIFICATION ==========

fprintf('\n=== STEP 7: PROCESSING SUMMARY ===\n');

fprintf('\n--- Files Processed ---\n');
fprintf('Total files processed: %d\n', numFiles);
fprintf('Output columns: %d\n', numCols);
fprintf('  - 1 Filename column\n');
fprintf('  - %d bands × 6 stats (4 base + Pwelch + Relative Power) = %d columns\n', ...
    numBands, numBands * 6);
fprintf('  - 1 Rating column\n');

fprintf('\n--- Rating Matching Results ---\n');
fprintf('Files with ratings matched: %d / %d (%.1f%%)\n', ...
    matchedRatings, numFiles, 100 * matchedRatings / numFiles);

if ~isempty(unmatchedIds)
    fprintf('\n⚠ WARNING: Files without ratings (%d):\n', length(unmatchedIds));
    for i = 1:min(20, length(unmatchedIds))
        fprintf('  %s\n', unmatchedIds{i});
    end
    if length(unmatchedIds) > 20
        fprintf('  ... and %d more\n', length(unmatchedIds) - 20);
    end
else
    fprintf('\n✓ ALL FILES HAVE RATINGS ASSIGNED\n');
end

% Rating distribution
fprintf('\n--- Rating Distribution ---\n');

ratingCol = resultsTable.Rating;
uniqueRatings = unique(ratingCol(~isnan(ratingCol)));
uniqueRatings = sort(uniqueRatings);

for r = uniqueRatings'
    count = sum(ratingCol == r);
    pct = 100 * count / height(resultsTable);
    fprintf('  Rating %.0f: %d files (%.1f%%)\n', r, count, pct);
end

nanCount = sum(isnan(ratingCol));
if nanCount > 0
    fprintf('  No Rating (NaN): %d files (%.1f%%)\n', nanCount, 100 * nanCount / height(resultsTable));
end

fprintf('\n--- Data Integrity Verification ---\n');

% Check for missing data in statistics columns
statsCheck = resultsTable(:, 2:end-1); % All except Filename and Rating
missingCount = sum(sum(ismissing(statsCheck)));

if missingCount == 0
    fprintf('✓ All statistical data is complete\n');
else
    fprintf('⚠ WARNING: %d missing statistical values detected\n', missingCount);
end

%% ========== STEP 8: DISPLAY SAMPLE RESULTS ==========

fprintf('\n=== STEP 8: SAMPLE RESULTS (First 10 rows) ===\n');

if height(resultsTable) > 10
    displayTable = resultsTable(1:10, [1, 2, 3, 4, 5, end-5:end]);
else
    displayTable = resultsTable(:, [1, 2, 3, 4, 5, end-5:end]);
end

disp(displayTable);

%% ========== STEP 9: FINAL STATUS ==========

fprintf('\n========== ✓ PROCESSING COMPLETE ==========\n');
fprintf('Output file: %s\n', outputFile);
fprintf('Timestamp: %s\n\n', datetime('now', 'Format', 'yyyy-MM-dd HH:mm:ss'));
