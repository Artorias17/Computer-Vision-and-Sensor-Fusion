import os
import argparse

def rename_files_with_folder_prefix(path: str):
    """
    Renames all files in the given directory by prefixing them with the directory name and an index.

    Parameters:
    path (str): The path to the directory containing the files to be renamed.
    """
    for count, entry in enumerate(os.scandir(path), start=1):
        if entry.is_file():
            filename = entry.name
        name, ext = os.path.splitext(filename)
        dst = os.path.join(path, os.path.basename(path) + f"_{count}" + ext)
        src = os.path.join(path, filename)
        os.rename(src, dst)
        print(f"Renamed {filename} to {dst}")
        

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rename files in a directory with a folder prefix.")
    parser.add_argument("path", type=str, help="The path to the directory containing the files to be renamed.")
    args = parser.parse_args()

    rename_files_with_folder_prefix(args.path)
    
# Run the script with the following command:
# python file_rename.py images\train