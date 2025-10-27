classdef Segmenter
    %SEGMENTER collection of functions involve
    methods(Static)
        function segmentedArray = segmentRow(inputSignal, size)
            nSegFull=floor(length(inputSignal)/size);
            segmentedArray=reshape(inputSignal(1:nSegFull*size),size,[])';

        end


        function segmentedArray = arraySegmenter(array,size,metaTable)
            %%input whole array segment it, add metadata  as we go
            %half written

            for i=1:size(array, 1)
                temp=Segmenter.segmentRow(array(i))
                segmentedArray=cat(1,segmentedArray,temp)
            end

        end
    end
end

