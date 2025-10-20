import os
import csv

def merge_csv_files(input_dir, output_file):
    # Predefined headers based on the provided template
    predefined_headers = [
        "Cycle start time", "Cycle end time", "Cycle timezone", "ave resting (prev month ) - current resting",
        "ave resting (prev Day ) - current resting", "Resting heart rate (bpm)", "Heart rate variability (ms)",
        "HRV - HRV Previous (ave Prev month)", "HRV - HRV Previous (ave Prev day)", "Blood oxygen %",
        "Energy burned (cal)", "Max HR (bpm)", "Respiratory rate (rpm)", "Asleep duration (min)",
        "Sleep duration (2 days before)", "Sleep duration (7 day ave)", "AGE", "WEIGHT", "HEIGHT", "SEX",
        "MODALITY", "SESSION_LENGTH", "REQ1", "REQ2", "REQ3", "REQ4", "REQ5", "REQ6"
    ]

    # Initialize a list to hold all rows from all CSV files
    all_rows = []

    # Walk through the directory tree
    for root, dirs, files in os.walk(input_dir):
        print(f"Checking directory: {root}")
        for file in files:
            # print(f"Found file: {file}")
            if file.endswith('.csv') and any(keyword in file.lower() for keyword in ['labelled', 'labeled']):
                file_path = os.path.join(root, file)
                print(f"Processing file: {file_path}")
                try:
                    with open(file_path, 'r') as f:
                        reader = csv.reader(f)
                        next(reader)  # Skip the first row
                        
                        # Append rows to the list
                        for row in reader:
                            all_rows.append(row)
                except Exception as e:
                    print(f"Error processing file {file_path}: {e}")

    # Check if any rows were collected
    if not all_rows:
        print("No CSV files found in the input directory.")
        return
    
    # Remove empty rows
    all_rows = [row for row in all_rows if any(row)]
    
    # Remove rows starting with "Cycle start time"
    all_rows = [row for row in all_rows if not row[0].startswith("Cycle start time")]

    # Create the output file and write the predefined headers and rows
    try:
        with open(output_file, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(predefined_headers)
            writer.writerows(all_rows)
        print("CSV files merged successfully.")
    except Exception as e:
        print(f"Error writing to output file {output_file}: {e}")
        


# Example usage
input_directory = '/Users/gulliverwright/Desktop/RECOVER_DATASETS'
output_name = 'LABELLED4.2'
output_file = f'/Users/gulliverwright/Desktop/{output_name}.csv'
merge_csv_files(input_directory, output_file)