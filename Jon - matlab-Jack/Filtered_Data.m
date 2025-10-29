%Filtered Data into Frequency bands

%Bands:
% Alpha, Beta, Gamma, Delta, Theta

%Filtered Data into Frequency bands
%Bands: Alpha, Beta, Gamma, Delta, Theta

%Filtered Data into Frequency bands
%Bands: Alpha, Beta, Gamma, Delta, Theta

addpath('/Users/jacknilsen/MATLABRepo/Jon - matlab-Jack/Source');

data = readmatrix('/Users/jacknilsen/Desktop/MATLAB TESTING/test day 2.0 test1/1/1.1_Recording_trimmed.txt');
EEGSignalTrimmed = data(:, 2); %x,y, x=rows,y=columns

% Filter for a specific brainwave band
gamma_signal = EEGFilter.gammaFilter(EEGSignalTrimmed);
beta_signal = EEGFilter.betaFilter(EEGSignalTrimmed);
alpha_signal = EEGFilter.alphaFilter(EEGSignalTrimmed);
theta_signal = EEGFilter.thetaFilter(EEGSignalTrimmed);
delta_signal = EEGFilter.deltaFilter(EEGSignalTrimmed);

% Returns all bands at once
all_bands = EEGFilter.eegSignals(EEGSignalTrimmed);

% Extract individual bands from the result
delta = all_bands(1, :);
theta = all_bands(2, :);
alpha = all_bands(3, :);
beta = all_bands(4, :);
gamma = all_bands(5, :);

% Check amplitude ranges
fprintf('Original signal range: [%.4f, %.4f]\n', min(EEGSignalTrimmed), max(EEGSignalTrimmed));
fprintf('Delta range: [%.4f, %.4f]\n', min(delta_signal), max(delta_signal));
fprintf('Theta range: [%.4f, %.4f]\n', min(theta_signal), max(theta_signal));
fprintf('Alpha range: [%.4f, %.4f]\n', min(alpha_signal), max(alpha_signal));
fprintf('Beta range: [%.4f, %.4f]\n', min(beta_signal), max(beta_signal));
fprintf('Gamma range: [%.4f, %.4f]\n', min(gamma_signal), max(gamma_signal));


%PLOTS:

% Plot with automatic y-axis scaling for each subplot

%Unfiltered Graph
figure;
subplot(6,1,1); 
plot(EEGSignalTrimmed); 
title('Original Signal');
grid on;

%Gamma Graph
subplot(6,1,2); 
plot(gamma_signal); 
title('Gamma (30-100 Hz)');
axis tight;
grid on;
xlabel('Sample Number');

%Beta Graph
subplot(6,1,3); 
plot(beta_signal); 
title('Beta (12-30 Hz)');
axis tight;
grid on;

%Alpha Graph
subplot(6,1,4); 
plot(alpha_signal); 
title('Alpha (8-12 Hz)');
axis tight;
grid on;

%Theta
subplot(6,1,5); 
plot(theta_signal); 
title('Theta (4-8 Hz)');
axis tight;
grid on;

%Delta
subplot(6,1,6); 
plot(delta_signal); 
title('Delta (0.5-4 Hz)');
axis tight;  % Automatically scale to fit data
grid on;




% Create a table with all filtered & unfiltered data
outputTable = table(data(:,1), EEGSignalTrimmed, delta_signal, theta_signal, alpha_signal, beta_signal, gamma_signal, ...
    'VariableNames', {'Time', 'Original_Signal', 'Delta_0.5-4Hz', 'Theta_4-8Hz', ...
                      'Alpha_8-12Hz', 'Beta_12-30Hz', 'Gamma_30-100Hz'});

% Excel File Output Name
filename = '1.1 EEG_Filtered_Data.xlsx';


% Save Location
outputFolderPath = '/Users/jacknilsen/Desktop/EEG Test Files/1.1 Test Columns';

outputPath = fullfile(outputFolderPath, filename);

writetable(outputTable, outputPath);


fprintf('Data exported to %s\n', filename);