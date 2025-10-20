import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt

# Define the column groups
column_groups = [
    ["ave resting (prev month ) - current resting", "ave resting (prev Day ) - current resting", "Resting heart rate (bpm)"],
    ["Heart rate variability (ms)", "HRV - HRV Previous (ave Prev month)", "HRV - HRV Previous (ave Prev day)"],
    ["Blood oxygen %"],
    # ["Energy burned (cal)"],
    ["Max HR (bpm)"],
    ["Respiratory rate (rpm)"],
    ["Asleep duration (min)", "Sleep duration (2 days before)", "Sleep duration (7 day ave)"]
]

# Columns to exclude
exclude_columns = [
    'Cycle start time', 'Cycle end time', 'Cycle timezone', 'AGE', 'WEIGHT', 'HEIGHT', 'SEX', 'MODALITY', 'SESSION_LENGTH', 'REQ1', 'REQ2', 'REQ3', 'REQ4', 'REQ5', 'REQ6'
]

File_name = 'LABELLED_CLEAN_Justin6.1' #name of the file to be augmented
input_file = f'/Users/gulliverwright/Desktop/{File_name}.csv' #path to the file to be augmented

# Check if the file exists
if not os.path.exists(input_file):
    print(f"Error: The file {input_file} does not exist.")
    exit(1)

data = pd.read_csv(input_file)

# Verify the number of rows in the original dataset
print(f"Original dataset has {len(data)} rows.")

# Function to randomly delete values from rows based on column groups
def delete_values_by_groups(df, column_groups, max_deletions):
    new_df = df.copy()
    deletion_counts = {col: 0 for group in column_groups for col in group}
    row_deletion_counts = []
    for index, row in new_df.iterrows():
        groups_to_delete = np.random.choice(len(column_groups), size=np.random.randint(0, max_deletions + 1), replace=False)
        deletions = 0
        for group in groups_to_delete:
            for col in column_groups[group]:
                if col not in exclude_columns:
                    new_df.at[index, col] = np.nan
                    deletion_counts[col] += 1
                    deletions += 1
        row_deletion_counts.append(deletions)
    return new_df, deletion_counts, row_deletion_counts

# Function to randomly delete values from rows based on individual columns
def delete_values_individually(df, max_deletions):
    new_df = df.copy()
    deletion_counts = {col: 0 for col in df.columns if col not in exclude_columns}
    row_deletion_counts = []
    for index, row in new_df.iterrows():
        cols_to_delete = np.random.choice(df.columns, size=np.random.randint(0, max_deletions + 1), replace=False)
        deletions = 0
        for col in cols_to_delete:
            if col not in exclude_columns:
                new_df.at[index, col] = np.nan
                deletion_counts[col] += 1
                deletions += 1
        row_deletion_counts.append(deletions)
    return new_df, deletion_counts, row_deletion_counts

# Function to plot deletion counts
def plot_deletion_counts(deletion_counts, title):
    plt.figure(figsize=(10, 6))
    plt.bar(deletion_counts.keys(), deletion_counts.values())
    plt.xlabel('Columns')
    plt.ylabel('Number of Deletions')
    plt.title(title)
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()

# Function to plot row deletion distribution
def plot_row_deletion_distribution(row_deletion_counts, title):
    plt.figure(figsize=(10, 6))
    plt.hist(row_deletion_counts, bins=range(max(row_deletion_counts) + 2), align='left', rwidth=0.8)
    plt.xlabel('Number of Deletions per Row')
    plt.ylabel('Number of Rows')
    plt.title(title)
    plt.tight_layout()
    plt.show()

# Function to plot non-cumulative row deletion distribution
def plot_non_cumulative_row_deletion_distribution(row_deletion_counts, title):
    unique, counts = np.unique(row_deletion_counts, return_counts=True)
    plt.figure(figsize=(10, 6))
    plt.bar(unique, counts, align='center', width=0.8)
    plt.xlabel('Number of Deletions per Row')
    plt.ylabel('Number of Rows')
    plt.title(title)
    plt.xticks(unique)
    plt.tight_layout()
    plt.show()

# Create copies of the original data
data_copy_1 = data.copy()
data_copy_2 = data.copy()

# Apply random deletions
data_copy_1, deletion_counts_1, row_deletion_counts_1 = delete_values_by_groups(data_copy_1, column_groups, max_deletions=3)
data_copy_2, deletion_counts_2, row_deletion_counts_2 = delete_values_individually(data_copy_2, max_deletions=7)

# Save the new datasets to CSV files
output_dir = '/Users/gulliverwright/Desktop/augmented_data6.1'
os.makedirs(output_dir, exist_ok=True)
data_copy_1.to_csv(os.path.join(output_dir, f'augmented_data_by_groups_{File_name}.csv'), index=False)
data_copy_2.to_csv(os.path.join(output_dir, f'augmented_data_individual_{File_name}.csv'), index=False)

print("Augmented data saved to:", output_dir)

# Plot deletion counts
plot_deletion_counts(deletion_counts_1, 'Deletions by Groups')
plot_deletion_counts(deletion_counts_2, 'Deletions by Individual Columns')

# Plot row deletion distribution
plot_row_deletion_distribution(row_deletion_counts_1, 'Row Deletion Distribution by Groups')
plot_non_cumulative_row_deletion_distribution(row_deletion_counts_2, 'Non-Cumulative Row Deletion Distribution by Individual Columns')