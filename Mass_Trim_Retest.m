excelFile = '/Users/jacknilsen/Desktop/EEG FILE LIST.xlsx';
opts = detectImportOptions(excelFile);
opts.VariableNamingRule = 'preserve';
excelData = readtable(excelFile, opts);
colNames = excelData.Properties.VariableNames;
liquidNames = excelData.(colNames{1});
startTimes = excelData.(colNames{3});
endTimes = excelData.(colNames{4});
fileNames = excelData.(colNames{6});
fs = 1000;
baseDir = '/Users/jacknilsen/Desktop/EEG Test Files/OG SHIT/1.1_Recording.txt';

for i = 1:length(fileNames)
    if isempty(fileNames{i}) || isnan(startTimes(i)) || isnan(endTimes(i))
        continue;
    end
    liquidName = liquidNames{i};
    fileName = fileNames{i};
    tStart = startTimes(i);
    tEnd = endTimes(i);
    roundNum = regexp(fileName, '^(\d+)\.', 'tokens');
    if isempty(roundNum)
        continue;
    end
    roundFolder = roundNum{1}{1};
    if ~endsWith(fileName, '.txt')
        fileName = [fileName '.txt'];
    end
    fullPath = fullfile(baseDir, roundFolder, fileName);
    fprintf('Processing %s: %s (%.1f-%.1f s)\n', liquidName, fileName, tStart, tEnd);
    if ~exist(fullPath, 'file')
        fprintf('  X File not found\n');
        continue;
    end
    try
        data = readtable(fullPath, 'FileType', 'text', 'Delimiter', '\t', 'CommentStyle', '#', 'ReadVariableNames', false);
        data.Properties.VariableNames = {'nSeq','I1','I2','O1','O2','A4'};
        EEG = data.A4;
        t = (0:length(EEG)-1)/fs;
        idx = (t >= tStart) & (t <= tEnd);
        T = table(t(idx)', EEG(idx), 'VariableNames', {'Time_s', 'EEG_ADC'});
        [filepath, name, ext] = fileparts(fullPath);
        writetable(T, fullfile(filepath, [name '_trimmed' ext]));
        fprintf('  -> Saved\n');
    catch ME
        fprintf('  X Error: %s\n', ME.message);
    end
end
fprintf('\nDone!\n');