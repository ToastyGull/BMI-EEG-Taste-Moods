folderPath = 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\test day';
files = dir(fullfile(folderPath, '**/*.txt'));

metaDataFileName='taste rating record.xlsx'; 
sheet='6 Round Set - 2';
metaTable=readtable(metaDataFileName,'Sheet',sheet);


for i=1:length(files)
%set file names and path
fileName=files(i).name;
filePath=files(i).folder;
fullFilePath = fullfile(filePath, fileName);
dataset=importdata(fullFilePath);
rowMetaTable=metaTable(i,:);
signal= BrainWave(fileName,dataset.data(:,6),metaTable(i,:));

brainWaveList{i}=signal;
end
brainWaveList{1}.clippedSignal;

%%
%test array