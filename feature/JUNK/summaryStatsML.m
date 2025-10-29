    %Summary Stats to Train ML Models

% Load the data
dataFile = '/Users/jacknilsen/MATLAB EXPORT STUFF/EEG_Combined_64Classes_WithRatings.mat';
load(dataFile, 'combinedTable');

% Get the RecordingID column (column 8)
recordingIDs = combinedTable.RecordingID;

% Convert to cell array if needed (handles string/categorical arrays)
if ~iscell(recordingIDs)
    recordingIDs = cellstr(recordingIDs);
end

% Find where the RecordingID changes (n != n+1)
fprintf('Finding section boundaries...\n');
sectionRanges = [];
startIdx = 1;

for n = 1:(length(recordingIDs)-1)
    % Check if current row != next row
    if ~strcmp(recordingIDs{n}, recordingIDs{n+1})
        % Mark this section
        endIdx = n;
        sectionRanges = [sectionRanges; startIdx, endIdx];
        startIdx = n + 1;
    end
end
% Add the last section
sectionRanges = [sectionRanges; startIdx, length(recordingIDs)];

fprintf('Found %d sections\n\n', size(sectionRanges, 1));

% Display the ranges found
fprintf('Section Ranges:\n');
fprintf('%-10s %-20s %-15s %-15s %-10s\n', 'Section', 'RecordingID', 'Start Row', 'End Row', 'N Samples');
fprintf('%s\n', repmat('-', 1, 75));

for i = 1:size(sectionRanges, 1)
    startRow = sectionRanges(i, 1);
    endRow = sectionRanges(i, 2);
    recordingID = recordingIDs{startRow};
    nSamples = endRow - startRow + 1;
    
    fprintf('%-10d %-20s %-15d %-15d %-10d\n', ...
        i, recordingID, startRow, endRow, nSamples);
end

%% ===== CALCULATE STATISTICS FOR EACH SECTION =====
% Define which columns you want to analyze (adjust these!)
columnsToAnalyze = {'delta', 'theta', 'alpha', ...
                    'beta', 'gamma', 'clippedSignal'};

% Initialize results table
statsTable = table();

fprintf('\n\nCalculating statistics for each section...\n');

% Loop through each section
for i = 1:size(sectionRanges, 1)
    % Get the range for this section
    startRow = sectionRanges(i, 1);
    endRow = sectionRanges(i, 2);
    
    % Extract data for this range
    sectionData = combinedTable(startRow:endRow, :);
    recordingID = recordingIDs{startRow};
    
    % Create a new row for results
    newRow = table();
    newRow.RecordingID = {recordingID};
    newRow.StartRow = startRow;
    newRow.EndRow = endRow;
    newRow.NumSamples = endRow - startRow + 1;
    
    % Calculate statistics for each column
    for col = 1:length(columnsToAnalyze)
        colName = columnsToAnalyze{col};
        
        % Check if column exists
        if ismember(colName, combinedTable.Properties.VariableNames)
            % Extract the column data for this range
            columnData = sectionData.(colName);
            
            % Calculate statistics
            newRow.([colName '_Mean']) = mean(columnData, 'omitnan');
            newRow.([colName '_StdDev']) = std(columnData, 'omitnan');
            newRow.([colName '_Median']) = median(columnData, 'omitnan');
            newRow.([colName '_Min']) = min(columnData);
            newRow.([colName '_Max']) = max(columnData);
            newRow.([colName '_Range']) = range(columnData);
            newRow.([colName '_Variance']) = var(columnData, 'omitnan');
            
            % Optional: Additional statistics
            % newRow.([colName '_Q25']) = quantile(columnData, 0.25);
            % newRow.([colName '_Q75']) = quantile(columnData, 0.75);
            % newRow.([colName '_Skewness']) = skewness(columnData);
            % newRow.([colName '_Kurtosis']) = kurtosis(columnData);
        else
            fprintf('Warning: Column "%s" not found in table\n', colName);
        end
    end
    
    % Append to results table
    statsTable = [statsTable; newRow];
    
    fprintf('  Processed section %d/%d: %s\n', i, size(sectionRanges, 1), recordingID);
end

%% ===== SAVE RESULTS =====
% Save to MAT file
outputMatFile = 'EEG_Statistics_By_Recording.mat';
save(outputMatFile, 'statsTable', 'sectionRanges');

% Save to CSV
outputCsvFile = 'EEG_Statistics_By_Recording.csv';
writetable(statsTable, outputCsvFile);

fprintf('\n✓ COMPLETE\n');
fprintf('  Processed %d sections\n', height(statsTable));
fprintf('  Saved to:\n');
fprintf('    - %s\n', outputMatFile);
fprintf('    - %s\n', outputCsvFile);

%% ===== EXAMPLE: Manual calculation for specific range =====
% You can now manually calculate stats for any section like this:
% 
% % Example: Get statistics for section 1
% section_num = 1;
% startRow = sectionRanges(section_num, 1);
% endRow = sectionRanges(section_num, 2);
% 
% % Extract data for this range
% alpha_data = combinedTable.Alpha_8_12Hz(startRow:endRow);
% 
% % Calculate whatever you want
% my_mean = mean(alpha_data);
% my_std = std(alpha_data);
% my_custom_calc = sum(alpha_data.^2); % Any custom calculation
% 
% fprintf('Section %d Alpha Stats:\n', section_num);
% fprintf('  Mean: %.4f\n', my_mean);
% fprintf('  Std Dev: %.4f\n', my_std);
% fprintf('  Custom: %.4f\n', my_custom_calc);

%% ===== DISPLAY SAMPLE RESULTS =====
fprintf('\n\nSample Results (first 5 sections):\n');
fprintf('%-20s %-10s %-15s %-15s\n', 'RecordingID', 'N Samples', 'Alpha Mean', 'Alpha StdDev');
fprintf('%s\n', repmat('-', 1, 70));

numToDisplay = min(5, height(statsTable));
for i = 1:numToDisplay
    fprintf('%-20s %-10d %-15.4f %-15.4f\n', ...
        statsTable.RecordingID{i}, ...
        statsTable.NumSamples(i), ...
        statsTable.Alpha_8_12Hz_Mean(i), ...
        statsTable.Alpha_8_12Hz_StdDev(i));
end