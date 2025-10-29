classdef CleanSignal
    %PREPROCESSING Summary of this class goes here
    %   Detailed explanation goes here

    properties

    end

    methods (Static)
        function cleanSignal = Preprocess(signal,fs,process)

            if process==true
                %dc offset
                disp("Preprocessing is ON")
                signal = signal - mean(signal);

                %outliers
                threshold = 3 * std(signal);
                artifact_idx = abs(signal) > threshold;

                signal(artifact_idx) = NaN;
                signal = fillmissing(signal, 'linear');

                %  signal=bandpass(signal,[1 100],fs);
                signal = bandstop(signal, [49 51], fs);


                cleanSignal=signal;

                % eeg_normalized = (signal - mean(signal)) / std(signal);
            else
                disp("Preprocessing is OFF")
                cleanSignal=signal;
            end
        end
    end
end