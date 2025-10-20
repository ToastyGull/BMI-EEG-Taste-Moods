# function that takes a csv file and get rid of the first line  and saves it as a new file with same name

import os
import csv
def strip_csv_files(input_dir):
    # Walk through the directory tree
    for root, dirs, files in os.walk(input_dir):
        print(f"Checking directory: {root}")
        for file in files:
            # print(f"Found file: {file}")
            if file.endswith('.csv'):
                file_path = os.path.join(root, file)
                print(f"Processing file: {file_path}")
                try:
                    with open(file_path, 'r') as f:
                        reader = csv.reader(f)
                        next(reader)  # Skip the first row
                        # next(reader)  # Skip the second row
                        # Append rows to the list
                        rows = [row for row in reader]
                    with open(file_path, 'w', newline='') as file:
                        writer = csv.writer(file)
                        writer.writerows(rows)
                except Exception as e:
                    print(f"Error processing file {file_path}: {e}")

# Example usage
input_directory = 'Paragon4/models/Labeled/RECOVER_DATASETS/LABELLED/male 2/20'
strip_csv_files(input_directory)