% import data

data = readtable('/Users/gulliverwright/Documents/MATLAB/BMI-EEG-Taste-Moods/eeg_recordings/Trimmed test day 2.0/1/1.1_Recording_trimmed.txt');

signalFeatureExtractor = signalFeatureExtractorApp;
signalFeatureExtractor.Data = data; % Load your data into the app

print("done")