% folderPath = 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\test day'
% files= dir(fullfile(folderPath,'**/*.txt'));
% recordings = cell(length(files), 1);
% 
% for i = 1:length(files)
%     % Get full path of the file
%     fullFilePath = fullfile(files(i).folder, files(i).name);
%     % Import data
%     fileData = importdata(fullFilePath);
%     fileSignal=fileData.data(:,6);
%     % Make data into a single row vector and transpose
%     recordings{i} = fileSignal(:)';
% end
% 
% %%
% 
% % for i until length of recodings
% %        dataset(i,:) = recordings{i}(1,:)
% for j=1:length(recordings)
%     dataset(j,:) = recordings{j}(1,:);
% end

% % folderPath = 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\test day'; % added ending quote
% % excelPath= 'C:\Users\jpl_r\OneDrive - UTS\Documents\MATLAB\EEG Taste Assignment\Source';
% % files= dir(fullfile(folderPath,'**/*.txt'));
% % 
% % recordings = cell(length(files), 1);
% % fs=1000;
% % for i = 1:length(files)
% %     % Get full path of the file
% %     fullFilePath = fullfile(files(i).folder, files(i).name);
% %     % Import data; assume importdata returns numeric array
% %     fileData = importdata(fullFilePath);
% % 
% %     % If fileData is a struct (with 'data' field), use fileData.data(:,6)
% %     % If fileData is numeric directly, use fileData(:,6)
% %     if isstruct(fileData)
% %         fileSignal = fileData.data(:,6);
% %     else
% %         fileSignal = fileData(:,6);
% %     end
% % 
% %     % Store as row vector
% %     recordings{i} = fileSignal(:)';
% % end
% % 
% % % Preallocate dataset with NaNs or zeros (optional but recommended)
% % maxLen = max(cellfun(@length, recordings));
% % dataset = NaN(length(recordings), maxLen);
% % 
% % for i = 1:length(recordings)
% %     len = length(recordings{i});
% %     dataset(i,1:len) = recordings{i};
% % end