import pandas as pd
import xml.etree.ElementTree as ET

# Load the XML data
tree = ET.parse('export (10).xml')
root = tree.getroot()

# Extract data into a list of dictionaries
data = []
for record in root.findall('Record'):
    record_data = {}
    for attr in record.attrib:
        record_data[attr] = record.get(attr)
    data.append(record_data)

# Convert the list of dictionaries into a DataFrame
df = pd.DataFrame(data)

# Write the DataFrame to a CSV file
df.to_csv('apple_health_data.csv', index=False)

print("The XML data has been converted to 'apple_health_data.csv'.")

# Load the CSV file
file_path = 'apple_health_data.csv'
df = pd.read_csv(file_path)

# Remove all occurrences of +1100
df.replace(r'\+1100', '', regex=True, inplace=True)

# Drop column 'device'
if 'device' in df.columns:
    df.drop(columns=['device'], inplace=True)



print("All occurrences of +1100 have been removed and column 'device' has been deleted. The modified data has been saved to 'modified_data.csv'.")


# Convert the creationDate column to datetime type with dayfirst=True
df['creationDate'] = pd.to_datetime(df['creationDate'], dayfirst=True)

# Sort the dataframe by the creationDate column
df_sorted = df.sort_values(by='creationDate')

# Group the data by each day (24-hour period)
grouped = df_sorted.groupby(df_sorted['creationDate'].dt.floor('d'))

# Save each group to a separate CSV file
for date, group in grouped:
    output_file = f'data_{date.strftime("%Y-%m-%d")}.csv'
    group.to_csv(output_file, index=False)

print("Data has been sorted, grouped by each day (24-hour period), and saved to separate CSV files.")