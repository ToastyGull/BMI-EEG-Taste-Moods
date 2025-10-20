import os
import pandas as pd
from Data_sci_prep_and_explore.Printwhatle import print_whale1 as Whale ## just for checking where the script breaks

def save():
    data.to_csv (f'/Users/gulliverwright/Desktop/{output_name}.csv', index=False)
    print(f"Data saved to {output_name}.csv")

# from Data_sci_prep_and_explore.Printwhatle.print_whale import whale
####################################################################################################
###### WHAT DO ############################
####################################################################################################
#√# Reads through complied csv file                                        
#√# check column names match expected
#√# exclude columns
#√# remove white space
#√#   from column names
#√#   from entries
#√# round float entries to 2 dec pl
#√# ensure REQ1, REQ2, REQ3, REQ4, REQ5, REQ6 entries fit the expected entries 
#√#   Rows that don't fit the expected entries are shown in terminal to be 
#√#   Corrected manually
#√# converts REQ1, REQ2, REQ3, REQ4, REQ5, REQ6 entries into numerical values?


################## INPUTS #####################################################
#/////////////////////////////////////////////////////////////////////////////#
# Load the labeled data
data = pd.read_csv('/Users/gulliverwright/Desktop/LABELLED_CLEAN_Justin6.0.csv.csv')

output_name = 'LABELLED_CLEAN_Justin6.1.csv'

# print (whale)

# Expected column names
expected_columns = [
    'Cycle start time', 'Cycle end time', 'Cycle timezone', 
    'ave resting (prev month ) - current resting', 'ave resting (prev Day ) - current resting',
    'Resting heart rate (bpm)', 'Heart rate variability (ms)', 
    'HRV - HRV Previous (ave Prev month)', 'HRV - HRV Previous (ave Prev day)',
    'Blood oxygen %', 'Energy burned (cal)', 'Max HR (bpm)', 'Respiratory rate (rpm)',
    'Asleep duration (min)', 'Sleep duration (2 days before)', 'Sleep duration (7 day ave)',
    'AGE', 'WEIGHT', 'HEIGHT', 'SEX', 'MODALITY', 'SESSION_LENGTH',
    'REQ1', 'REQ2', 'REQ3', 'REQ4', 'REQ5', 'REQ6'
]

# Columns to exclude
exclude_columns = [
    'Cycle start time', 'Cycle end time', 'Cycle timezone', 'Energy burned (cal)', 'WEIGHT', 'HEIGHT', 'MODALITY', 'SESSION_LENGTH'
]

# Define allowable predictions under REQ1, REQ2, REQ3, REQ4, REQ5, REQ6
allowable_predictions = ["Cold", "Compression", "Exercise", "Hot", "Infrared", "Meditation", "Nutrition", "Oxygen", "Sensory", "Sleep", "Stress"]

Reccomendation_encode = {
    '1': 'Cold',
    '2': 'Hot',
    '3': 'Infrared',
    '4': 'Oxygen',
    '5': 'Compression',
    '6': 'Meditation',
    '7': 'Sensory',
    '8': 'Sleep',
    '9': 'Nutrition',
    '10': 'Stress',
    '11': 'Exercise'
}
#/////////////////////////////////////////////////////////////////////////////#
################################################################################


#/////////CODE BELOW THIS LINE/////////////////////////////////////////////#


# ################## Check column names #####################################################
# print("Current column names:")
# for col in data.columns:
#     print(col)
current_columns = list(data.columns)

if list(data.columns) == expected_columns:
    print("Column names match the expected list.")
    # Print the renamed columns to verify
    # print(data.columns)
else:
    print("Column names do not match the expected list.")
    # print("\nCurrent columns:", list(data.columns))
    # print("\nExpected columns:", expected_columns)
    #################Rename columns#####################################################
    # Create mapping dictionary
    rename_dict = dict(zip(current_columns, expected_columns))
    # Print current and target names for verification
    for current, target in rename_dict.items():
        print(f"{current} -> {target}")
    
    # Ask user for confirmation before applying changes
    confirmation = input("\nDo you want to apply the column name changes? (yes/no): ").strip().lower()
    if confirmation not in ['yes', 'y']:
        print("Column name changes not applied.")
    
    else:
        data = data.rename(columns=rename_dict)
        print("\nColumns renamed to match the expected list.")
        # print("Updated columns:", list(data.columns))
        # Save renamed data
        save() 
#     ################################################################################
# ###########################################################################################################


# ################## Strip whitespace from column names #####################################################
confirmation = input("\nDo you want to strip whitespace from column names? (yes/no): ").strip().lower()
if confirmation not in ['yes', 'y']:
    print("Whitespace reamains")
else:
    data.columns = data.columns.str.strip()
    print("Whitespace stripped from column names.")
    save()
###########################################################################################################

# ################## Exclude Columns ###########################################################
print("\nDo you want to exclude columns? (yes/no):")
for col in exclude_columns:
    print(col)
confirmation = input("\n(yes/no): ").strip().lower()    
if confirmation not in ['yes', 'y']:
    print("Columns reamains")
else:
    data = data.drop(columns=exclude_columns)
    print("\nExcluded.")
    save()
###########################################################################################################

################## Strip whitespace from column entries #####################################################
confirmation = input("\nDo you want to strip whitespace from all entries? (yes/no):").strip().lower()

if confirmation not in ['yes', 'y']:
    print("Whitespace reamains")
else:
     # Strip whitespace from string entries
    for column in data.columns:
        if data[column].dtype == 'object':  # Only process string/object columns
            data[column] = data[column].astype(str).str.strip()
    print("\nWhitespace removed from string entries.")
    save()
###########################################################################################################
    
#################### round floats to dec pl #####################################################
confirmation = input("\n Do you want to round floats to 2 dec pl? (yes/no):").strip().lower()
    
if confirmation not in ['yes', 'y']:
    print("values remain whole")
else:
    # Round all float columns to 2 decimal places
    numeric_columns = data.select_dtypes(include=['float64', 'float32']).columns
    data[numeric_columns] = data[numeric_columns].round(2)
    
    # Convert "Age" and "Asleep duration (min)" to integers
    if 'Age' in data.columns:
        data['Age'] = data['Age'].astype(int)
    if 'Asleep duration (min)' in data.columns:
        data['Asleep duration (min)'] = data['Asleep duration (min)'].astype(int)
    
    print("\nFloat values rounded to 2 decimal places and specific columns converted to integers.")
    save()
###########################################################################################################

################### Check REQ entries #####################################################
print("\nChecking REQ columns for invalid entries...")

# Get REQ columns
req_columns = [col for col in data.columns if col.startswith('REQ')]
# req_columns = data.iloc[:, -6:].columns # Alternative method

# Check each REQ column
invalid_entries = []
for col in req_columns:
    # Find invalid entries
    mask = ~data[col].isin(allowable_predictions)
    invalid_rows = data[mask]
    
    # Add to list of invalid entries
    for idx, row in invalid_rows.iterrows():
        invalid_entries.append({
            'Row': idx,
            'Column': col,
            'Current Value': row[col]
        })

# Display invalid entries
if invalid_entries:
    total_invalid = len(invalid_entries)
    corrected_count = 0
    deleted_rows = []
    print(f"\nFound {len(invalid_entries)} invalid entries:")
    
    for entry in invalid_entries:
        print(f"\nProgress: {corrected_count}/{total_invalid} entries corrected")
        print(f"\nRow {entry['Row']}, {entry['Column']}")
        print(f"Current value: |{entry['Current Value']}|")  # Added | markers
        # print(f"With visible whitespace: {repr(entry['Current Value'])}")  # Shows whitespace
        print("Allowed values:", ", ".join(allowable_predictions))
        
        # Ask for correction
        new_value = input("Enter correct value ('skip' to leave unchanged, 'delete' to remove row): ").strip()
        try:
            if new_value.lower() == 'delete' or 'd':
                if entry['Row'] in data.index:
                        data.drop(entry['Row'], inplace=True)
                        deleted_rows.append(entry['Row'])
                        corrected_count += 1
                        print(f"Row {entry['Row']} deleted.")
                else:
                    print(f"Row {entry['Row']} already deleted.")
            elif new_value.lower() != 'skip' and new_value in allowable_predictions:
                if entry['Row'] in data.index:
                    data.at[entry['Row'], entry['Column']] = new_value
                    corrected_count += 1
                    print("Value updated.")
                
        except KeyError:
         print(f"Error: Could not process row {entry['Row']}")
        
    # Reset index after all deletions
    data.reset_index(drop=True, inplace=True)
          
    print(f"\nFinal Progress: {corrected_count}/{total_invalid} entries corrected")
    
    # Check again for invalid entries after manual corrections
    invalid_entries = []
    for col in req_columns:
        mask = ~data[col].isin(allowable_predictions)
        invalid_rows = data[mask]
        
        for idx, row in invalid_rows.iterrows():
            invalid_entries.append({
                'Row': idx,
                'Column': col,
                'Current Value': row[col]
            })

    if invalid_entries:
        print(f"\nFound {len(invalid_entries)} invalid entries after manual corrections:")
        for entry in invalid_entries:
            print(f"Row {entry['Row']}, {entry['Column']}, Current value: {entry['Current Value']}")
        print("Please correct these entries manually.")
    else:
        print("All REQ entries are valid after manual corrections.")
    
    save()
else:
    print("All REQ entries are valid.")
###########################################################################################################

################## Convert Sex to Numeric values #####################################################
confirmation = input("\n Do you want to Convert Sex to Numeric values? (yes/no):").strip().lower()
    
if confirmation not in ['yes', 'y']:
    print("values remain whole")
else:
    def encode_sex_column(df):
        if 'SEX' in df.columns:
            df['SEX'] = df['SEX'].apply(lambda x: 1 if x in ['F', 'f'] else (2 if x in ['M', 'm'] else 3))
        return df

    # Apply the encoding function
    data = encode_sex_column(data)
    
    # Verify the changes
    print(data['SEX'].head())

    save()
###########################################################################################################

################## Convert REQs to Numeric values #####################################################
confirmation = input("\nDo you want to convert REQ columns to numerical values? (yes/no): ").strip().lower()
if confirmation not in ['yes', 'y']:
    print("REQs remain as text")
    save()
else:
     # Create reverse mapping dictionary
    reverse_encode = {v: k for k, v in Reccomendation_encode.items()}
    # Get REQ columns
    req_columns = data.iloc[:, -6:].columns
    # Replace text with numbers
    for col in req_columns:
        data[col] = data[col].map(reverse_encode)
    
    print("REQ entries converted to numeric values.")
    save()
###########################################################################################################