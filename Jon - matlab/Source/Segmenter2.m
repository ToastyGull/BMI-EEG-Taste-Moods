function split_files_into_chunks()
    % SPLIT_FILES_INTO_CHUNKS - Split .txt files into 2000-row chunks
    % This function processes all .txt files in a directory and splits them
    % into smaller files of 2000 rows each, with overflow rows included in
    % the last file.

    % === USER CONFIGURATION ===
    % Set the input directory containing your .txt files
    input_dir = 'C:\Users\gullw\Documents\MATLAB\BMI-EEG-Taste-Moods\Jon - matlab\Source\ExportedCSVs_Brainwave_Types';

    % Set the output directory where split files will be saved
    output_dir = 'C:\Users\gullw\Desktop\New folder';

    % Set the chunk size (number of rows per file)
    chunk_size = 2000;
    % ===========================

    % Validate input directory
    if ~exist(input_dir, 'dir')
        error('Input directory does not exist: %s', input_dir);
    end

    % Create output directory if it doesn't exist
    if ~exist(output_dir, 'dir')
        mkdir(output_dir);
        fprintf('Created output directory: %s\n', output_dir);
    end

    % Get list of all .txt files in the input directory
    txt_files = dir(fullfile(input_dir, '*.txt'));

    if isempty(txt_files)
        warning('No .txt files found in directory: %s', input_dir);
        return;
    end

    fprintf('Found %d .txt files to process\n', length(txt_files));

    % Process each .txt file
    total_chunks_created = 0;

    for i = 1:length(txt_files)
        filename = txt_files(i).name;
        filepath = fullfile(input_dir, filename);

        fprintf('Processing file %d/%d: %s\n', i, length(txt_files), filename);

        try
            % Read the file - detect delimiter automatically
            opts = detectImportOptions(filepath);
            data = readtable(filepath, opts);

            fprintf('  - File has %d rows and %d columns\n', height(data), width(data));

            % Calculate number of complete chunks and remainder
            num_rows = height(data);
            num_complete_chunks = floor(num_rows / chunk_size);
            remainder_rows = mod(num_rows, chunk_size);

            % Determine total number of output files
            if remainder_rows > 0
                total_files = num_complete_chunks + 1;
            else
                total_files = num_complete_chunks;
            end

            fprintf('  - Will create %d chunk files\n', total_files);

            % Extract base filename (without extension)
            [~, base_name, ~] = fileparts(filename);

            % Create chunks
            for chunk_idx = 1:total_files
                % Calculate row indices for this chunk
                start_row = (chunk_idx - 1) * chunk_size + 1;

                if chunk_idx == total_files && remainder_rows > 0
                    % Last chunk includes all remaining rows
                    end_row = num_rows;
                else
                    % Regular chunk
                    end_row = min(chunk_idx * chunk_size, num_rows);
                end

                % Extract chunk data
                chunk_data = data(start_row:end_row, :);

                % Generate output filename
                output_filename = sprintf('%s_chunk_%03d.txt', base_name, chunk_idx);
                output_filepath = fullfile(output_dir, output_filename);

                % Write chunk to file
                writetable(chunk_data, output_filepath, 'Delimiter', ',');

                fprintf('    Created: %s (%d rows)\n', output_filename, height(chunk_data));
                total_chunks_created = total_chunks_created + 1;
            end

        catch ME
            fprintf('  ERROR processing %s: %s\n', filename, ME.message);
            continue;
        end

        fprintf('  Completed processing %s\n\n', filename);
    end

    fprintf('=== PROCESSING COMPLETE ===\n');
    fprintf('Total files processed: %d\n', length(txt_files));
    fprintf('Total chunks created: %d\n', total_chunks_created);
    fprintf('Output directory: %s\n', output_dir);
end

% Additional utility function to verify the splitting worked correctly
function verify_splits(input_dir, output_dir)
    % VERIFY_SPLITS - Verify that the splitting process was successful
    % This function checks that the total number of rows in all chunks
    % matches the original files

    fprintf('\n=== VERIFICATION ===\n');

    % Get original files
    original_files = dir(fullfile(input_dir, '*.txt'));

    for i = 1:length(original_files)
        filename = original_files(i).name;
        [~, base_name, ~] = fileparts(filename);

        % Read original file to get row count
        original_path = fullfile(input_dir, filename);
        original_data = readtable(original_path);
        original_rows = height(original_data);

        % Find all chunk files for this original file
        chunk_pattern = sprintf('%s_chunk_*.txt', base_name);
        chunk_files = dir(fullfile(output_dir, chunk_pattern));

        % Count total rows in chunks
        total_chunk_rows = 0;
        for j = 1:length(chunk_files)
            chunk_path = fullfile(output_dir, chunk_files(j).name);
            chunk_data = readtable(chunk_path);
            total_chunk_rows = total_chunk_rows + height(chunk_data);
        end

        % Verify
        if original_rows == total_chunk_rows
            fprintf('✓ %s: %d rows → %d chunks (%d total rows) - MATCH\n', ...
                filename, original_rows, length(chunk_files), total_chunk_rows);
        else
            fprintf('✗ %s: %d rows → %d chunks (%d total rows) - MISMATCH\n', ...
                filename, original_rows, length(chunk_files), total_chunk_rows);
        end
    end
end

% Example usage (uncomment to run):
% split_files_into_chunks();
% verify_splits('C:\path\to\input', 'C:\path\to\output');