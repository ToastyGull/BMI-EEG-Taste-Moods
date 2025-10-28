%IMPORT SIGNAL FILES TO CELL ARRAY
folderPath = 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\test day';
files = dir(fullfile(folderPath, '**/*.txt'));
dataset = cell(length(files), 1);   % Preallocate cell array for variable-length signals

metaDataFileName='taste rating record.xlsx'; 
sheet='6 Round Set';
metaTable=readtable(metaDataFileName,'Sheet',sheet);

fs = 1000;




for i = 1:length(files)
    % Get full file path
    fullFilePath = fullfile(files(i).folder, files(i).name);
    
    % Import data
    fileData = importdata(fullFilePath);
    
    % Extract column 6 depending on fileData type

        fileSignal = fileData.data(:,6);
        currentwave = BrainWave(files(i).name, fileSignal, metaTable(i))
    
    % Store as row vector in cell array directly
    dataset{i} = fileSignal(:)';
end



% %% TRIM SIGNALS TO SIZE
% %Import Metadata
% metaDataFileName='taste rating record.xlsx'; 
% sheet='6 Round Set';
% metaTable=readtable(metaDataFileName,'Sheet',sheet);



%Create indexes
startIndex=metaTable{:,3};
endIndex=metaTable{:,4};

% Convert start and end times from seconds to sample indices
startSamples = round(startIndex * fs);
endSamples = round(endIndex * fs);

% Preallocate trimmedEEG cell array
trimmedEEG = cell(size(dataset));

% Loop through signals and trim using sample indices
for i = 1:length(dataset)
    signal = dataset{i};  % Access ith signal from cell array

    % Ensure indices are within signal length bounds
    s = max(1, min(startSamples(i), length(signal)));
    e = max(1, min(endSamples(i), length(signal)));

    % Trim and store
    trimmedEEG{i} = signal(s:e);
end