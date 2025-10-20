import pandas as pd
import Printwhatle

CSVAdress1 = '/Users/gulliverwright/Desktop/JUSTIN_MATRIX.csv' #add file adress

CSVAdress2 = '/Users/gulliverwright/Desktop/michael_3MATRIX.csv'#add file adress

DifferenceAdress = '/Users/gulliverwright/Desktop/difference_matrix.csv' #add file adress


Printwhatle ### just to clearly seperate the outputs from different runs
# Read the first CSV file
df1 = pd.read_csv(CSVAdress1) 
print(df1.shape)

# Read the second CSV file
df2 = pd.read_csv(CSVAdress2) 
print(df2.shape)

# Get the common column headings
common_columns = df1.columns.intersection(df2.columns)

# Calculate the difference between the two tables for the common columns
diff = df1[common_columns] - df2[common_columns]

# Print the resulting difference
print(diff.shape)
print(diff)
# Export the final result to a CSV file
diff.to_csv(DifferenceAdress, index=False)