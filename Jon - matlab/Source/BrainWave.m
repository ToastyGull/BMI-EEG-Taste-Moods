classdef BrainWave
    %BRAINWAVE class containing information of a single signal

    properties 
        name
        type
        rating
        rawSignal;
        cleanSignal;
        clippedSignal;
        clippedRaw;
        delta;
        theta;
        alpha;
        beta;
        gamma;
       
        fs=1000
    end

    methods
        function obj = BrainWave(fileName, inputSignal, clean ,metaRow)
            %BRAINWAVE Construct an instance of this class
            %   Detailed explanation goes here
            obj.name=fileName; 
            obj.type=metaRow{1,1};
            obj.rating=metaRow{1,2};
            obj.rawSignal=inputSignal;
            obj.cleanSignal=clean;
            obj.clippedSignal = obj.trimSignal(clean, metaRow{1, 3}, metaRow{1, 4});
            obj.clippedRaw=obj.trimSignal(inputSignal, metaRow{1, 3}, metaRow{1, 4});
         

            obj.delta=EEGFilter.deltaFilter(obj.clippedSignal);
            obj.theta=EEGFilter.thetaFilter(obj.clippedSignal);
            obj.alpha=EEGFilter.alphaFilter(obj.clippedSignal);
            obj.beta=EEGFilter.betaFilter(obj.clippedSignal);
            obj.gamma=EEGFilter.gammaFilter(obj.clippedSignal);
           
        end

        function tSignal = trimSignal( obj, inputSignal,startTime,stopTime)
            %Clip Signal to start and end in s. fs=1000
            
            startSample = floor(startTime * obj.fs) + 1;  % Convert time to sample index
            stopSample = floor(stopTime * obj.fs);
            sampleLength=stopTime-startTime;
            tSignal = inputSignal(startSample:stopSample);
            disp("trimmed from "+ startTime+" to "+stopTime + ": New Length= "+sampleLength+"s")
        end


    end
end

