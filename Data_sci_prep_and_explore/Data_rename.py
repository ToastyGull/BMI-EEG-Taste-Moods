import os

def rename_csv_files(directory):
    renamed_count = 0
    folders = set()
    
    for root, _, files in os.walk(directory):
        for filename in files:
            if filename.endswith(".csv") and not filename.startswith(f'{Prefix}_'):
                new_name = f'{Prefix}_' + filename
                os.rename(os.path.join(root, filename), os.path.join(root, new_name))
                # print(f'Renamed: {filename} to {new_name}')
                renamed_count += 1
                folders.add(root)
    
    print('Folders containing renamed files:')
    print(f'Total files renamed: {renamed_count}')
    for folder in folders:
        print(folder)

if __name__ == "__main__":
    directory = '/Users/gulliverwright/Desktop/male 2 gull /Male_20 HEALTH DATA copy'  # Replace with your directory path
    Prefix = "G"  # Prefix to add to the file names
    rename_csv_files(directory)