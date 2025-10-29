
files = dir(fullfile('TxtFiles/', '**', '*.txt'));
sheet='6 Round Set - 2';
metaTable=readtable('taste rating record.xlsx','Sheet','6 Round Set - 2');
fs=1000;
preprocess=0 %Preprocess or not;



% % files = dir(fullfile(pwd, '**', '*.txt'));
% % metaDataFileName='taste rating record.xlsx'; 
% % sheet='6 Round Set - 2';
% % metaTable=readtable(metaDataFileName,'Sheet',sheet);
% % %%
% % 
% % for i=1:length(files)
% % %set file names and path
% % fileName=files(i).name;
% % filePath=files(i).folder;
% % fullFilePath = fullfile(filePath, fileName);
% % dataset=importdata(fullFilePath);
% % rowMetaTable=metaTable(i,:);
% % signal= BrainWave(fileName,dataset.data(:,6),metaTable(i,:));
% % 
% % brainWaveList{i}=signal;
% % disp(string(i) + "/" + string(length(files)) + " Completed " + brainWaveList{i}.name)
% % 
% % disp(string(i) + "/" + string(length(files)) + " Completed " + brainWaveList{i}.name)
% % 
% %     elapsedTime = toc;  % Stop timer and get elapsed time in seconds
% % 
% %     fprintf('Iteration %d completed in %.2f seconds.\n\n', i, elapsedTime);
% % end
% % brainWaveList{1}.clippedSignal;
% % 
% % % %%
% % % CODE FOR WRITING Signals to ESV
% % % outputDir = 'ExportedCSVs';                % Name of your subfolder
% % % if ~exist(outputDir, 'dir')
% % %     mkdir(outputDir);                      % Create folder if it does not exist
% % % end
% % % 
% % % for idx = 1:length(brainWaveList)
% % %     bw = brainWaveList{idx};               % Access BrainWave object from cell array
% % % 
% % %     N = length(bw.clippedSignal);
% % %     time_ms = (0:N-1)' / bw.fs * 1000;
% % % 
% % %     signalTable = table( ...
% % %         time_ms, ...
% % %         bw.clippedSignal(:), ...
% % %         bw.theta(:), ...
% % %         bw.delta(:), ...
% % %         bw.alpha(:), ...
% % %         bw.beta(:), ...
% % %         bw.gamma(:), ...
% % %         'VariableNames', {'time_ms','clippedSignal','theta','delta','alpha','beta','gamma'} ...
% % %     );
% % % 
% % %     outFileName = strcat(outputDir, '/', char(bw.name), '.csv');   % Include subfolder in filename
% % % 
% % %     writetable(signalTable, outFileName);
% % % 
% % %     fprintf('Exported %s\n', outFileName);
% % % end
% % % 
% % % for idx = 1:length(brainWaveList)
% % %     bw = brainWaveList{idx};
% % % 
% % %     N = length(bw.clippedSignal);                    % Number of time samples
% % %     time_ms = (0:N-1)' / bw.fs * 1000;               % Time in ms as column
% % % 
% % %     signalTable = table( ...
% % %         time_ms, ...
% % %         bw.clippedSignal(:), ...
% % %         bw.theta(:), ...
% % %         bw.delta(:), ...
% % %         bw.alpha(:), ...
% % %         bw.beta(:), ...
% % %         bw.gamma(:), ...
% % %         'VariableNames', {'time_ms','clippedSignal','theta','delta','alpha','beta','gamma'} ...
% % %     );
% % % 
% % %     outFileName = strcat(char(bw.name), '.csv');
% % %     writetable(signalTable, outFileName);
% % %     fprintf('Exported %s\n', outFileName);
% % % end
% % 
