%Run main.m to get a full import and processing of files. 
% The signals are eventually exported as csvs into /ExportedCSVs_Brainwave_Types
% The csvs are all concatenated into source folder as concatenated_data.csv'

%To generate test data run testSetExtraction.m This will generate the csvs
%into /ExportedTestSetBrainwaves
%concatenated file is in source as combined_testset_brainwaves.csv

%For basic preprocessing change line 16 to preprocess=1; The test set data
%is not set up for this though


files = dir(fullfile('TxtFiles/', '**', '*.txt'));
opts = detectImportOptions('taste rating record.xlsx', 'Sheet', '6 Round Set - 2');
opts.DataRange = '2:100';  % Start reading from row 3 onwards (adjust 100 as needed)
metaTable = readtable('taste rating record.xlsx', opts);
fs=1000;
preprocess=0; %Preprocess or not;
%%

for i=1:length(files)
        tic;  % Start timer
%set file names and path
fileName=files(i).name;
filePath=files(i).folder;
fullFilePath = fullfile(filePath, fileName);

%import data
dataset=importdata(fullFilePath);
rowMetaTable=metaTable(i,:);
rawSignal= dataset.data(:,6);
preproSignal=CleanSignal.Preprocess(rawSignal,fs,preprocess); %should signal be preprocessed?

currentBW=BrainWave(fileName,rawSignal,preproSignal,metaTable(i,:));

brainWaveList{i}=currentBW;
disp(string(i) + "/" + string(length(files)) + " Completed " + brainWaveList{i}.name)

    elapsedTime = toc;  % Stop timer and get elapsed time in seconds
        
    fprintf('Iteration %d completed in %.2f seconds.\n\n', i, elapsedTime);

end


%%
% CODE FOR WRITING Signals to ESV
if preprocess==false
outputDir = 'ExportedCSVs_Brainwave_Types';                % Name of your subfolder
else
    outputDir = 'ExportedCSVs_Preprocessed_Brainwave_Types';
end

if ~exist(outputDir, 'dir')
    mkdir(outputDir);                      % Create folder if it does not exist
end

for idx = 1:length(brainWaveList)
    bw = brainWaveList{idx};               % Access BrainWave object from cell array

    N = length(bw.clippedSignal);
    time_ms = (0:N-1)' / bw.fs * 1000;

    typeArray=repmat(bw.type,N,1);
    ratingArray=repmat(bw.rating,N,1);
    nameArray=repmat(bw.name,N,1);
    signalTable = table( ...
        time_ms, ...
        typeArray,...
        bw.clippedSignal(:), ...
        bw.theta(:), ...
        bw.delta(:), ...
        bw.alpha(:), ...
        bw.beta(:), ...
        bw.gamma(:), ...
        ratingArray,...
        nameArray,...
        'VariableNames', {'time_ms','type','unfiltered','theta','delta','alpha','beta','gamma','rating','name'} ...
    );

    outFileName = strcat(outputDir, '/', char(bw.name), '.csv');   % Include subfolder in filename

    writetable(signalTable, outFileName);



    fprintf('Exported %s\n', outFileName);
end

%%
% Concatinate 
subfolder = 'ExportedCSVs_Brainwave_Types';  
folderPath = fullfile(pwd, subfolder);
csvFiles = dir(fullfile(folderPath, '*.csv'));
allData = [];

for k = 1:length(csvFiles)
    disp("concatenating "+ k+"/"+length(csvFiles));
    filePath = fullfile(folderPath, csvFiles(k).name);
    
    % Try specifying delimiter explicitly
    T = readtable(filePath, 'Delimiter', ','); 
    
    if isempty(allData)
        allData = T;
    else
        allData = [allData; T];
    end
end

writetable(allData, fullfile(pwd, 'concatenated_data.csv'));
fprintf('Concatenated %d files into concatenated_data.csv\n', length(csvFiles));



%% testing code for extracting signals
% delta=brainWaveList{1}.delta;
% theta=brainWaveList{1}.theta;
% alpha=brainWaveList{1}.alpha;
% beta=brainWaveList{1}.beta;
% gamma=brainWaveList{1}.gamma;


%%
%Plot a signal

%plot(t, brainWaveList{1}.clippedRaw, t, brainWaveList{1}.clippedSignal)















%%% OLD CODE
% % % %IMPORT SIGNAL FILES TO CELL ARRAY O
% % % folderPath = 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\test day';
% % % files = dir(fullfile(folderPath, '**/*.txt'));
% % % dataset = cell(length(files), 1);   % Preallocate cell array for variable-length signals
% % % fs = 1000;
% % % 
% % % for i = 1:length(files)
% % %     tic;  % Start timer
% % %     % Get full file path
% % %     fullFilePath = fullfile(files(i).folder, files(i).name);
% % % 
% % %     % Import data
% % %     fileData = importdata(fullFilePath);
% % % 
% % %     % Extract column 6 depending on fileData type
% % %     if isstruct(fileData)
% % %         fileSignal = fileData.data(:,6);
% % %     else
% % %         fileSignal = fileData(:,6);
% % %     end
% % % 
% % %     % Store as row vector in cell array directly
% % %     dataset{i} = fileSignal(:)';
% % % end
% % % 
% % % 
% % % 
% % % %% TRIM SIGNALS TO SIZE
% % % %Import Metadata
% % % metaDataFileName='taste rating record.xlsx'; 
% % % sheet='6 Round Set';
% % % metaTable=readtable(metaDataFileName,'Sheet',sheet);
% % % 
% % % %Create indexes
% % % startIndex=metaTable{:,3};
% % % endIndex=metaTable{:,4};
% % % 
% % % % Convert start and end times from seconds to sample indices
% % % startSamples = round(startIndex * fs);
% % % endSamples = round(endIndex * fs);
% % % 
% % % % Preallocate trimmedEEG cell array
% % % trimmedEEG = cell(size(dataset));
% % % 
% % % % Loop through signals and trim using sample indices
% % % 
% % % numToProcess=length(startSamples);
% % % numinDataset=length(dataset);
% % % 
% % % for i = 1:length(startSamples)
% % %     signal = dataset{i};  % Access ith signal from cell array
% % % 
% % %     % Ensure indices are within signal length bounds
% % %     s = max(1, min(startSamples(i), length(signal)));
% % %     e = max(1, min(endSamples(i), length(signal)));
% % % 
% % %     % Trim and store
% % %     trimmedEEG{i} = signal(s:e);
% % % end