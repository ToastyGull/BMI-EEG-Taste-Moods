import pandas as pd

###This shit dont work oops

def split_csv(file_path):
    # Read the CSV file
    df = pd.read_csv(file_path)
    
    # Get the total number of rows
    total_rows = len(df)
    
    # Calculate the number of files needed
    num_files = (total_rows // 5) + (1 if total_rows % 5 != 0 else 0)
    
    # Loop through and create each file
    for i in range(num_files):
        start_row = i * 5
        end_row = start_row + 5
        chunk_df = df.iloc[start_row:end_row]
        chunk_df.to_csv(f'health_training_data_female_45_{i+1}.csv', index=False)
        
# Example usage
split_csv('/Users/gulliverwright/Desktop/test/combined_csv_file.csv') #include file path