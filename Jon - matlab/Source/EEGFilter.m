classdef EEGFilter
    %EEGFilter contains functions to handle all brainwave filtering

    properties(Constant)
        fs=1000 %Sampling Rate
    end

    methods(Static)
        %Delta signal 0.5-4Hz
        function filteredSignal= deltaFilter(signal)
            filteredSignal = bandpass(signal, [0.5 4],EEGFilter.fs);
        end

        %Theta signal 4-8Hz
        function filteredSignal= thetaFilter(signal)
            filteredSignal = bandpass(signal, [4 8],EEGFilter.fs);
        end

        %Alpha signal 8-12Hz
        function filteredSignal= alphaFilter(signal)
            filteredSignal = bandpass(signal, [8 12],EEGFilter.fs);
        end
        %Beta signal 12-30Hz
        function filteredSignal= betaFilter(signal)
            filteredSignal = bandpass(signal, [12 30],EEGFilter.fs);
        end
        %Gamma signal 30-100Hz
        function filteredSignal= gammaFilter(signal)
            filteredSignal = bandpass(signal, [30 100],EEGFilter.fs);
        end

        % Array of all
        function filteredSignals = eegSignals(signal)

            delta=EEGFilter.deltaFilter(signal);
            theta=EEGFilter.thetaFilter(signal);
            alpha=EEGFilter.alphaFilter(signal);
            beta=EEGFilter.betaFilter(signal);
            gamma=EEGFilter.gammaFilter(signal);

            filteredSignals =[delta;theta;alpha;beta;gamma];

        end

    end
end

