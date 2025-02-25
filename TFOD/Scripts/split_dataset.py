import os
import argparse
import shutil
import random

def move_image_and_xml(source_dir: str, dest_dir: str, num_files_to_move: int):
    """
    Moves image and XML files with the same base name from a source directory to a destination directory.

    Args:
        source_dir (str): The path to the source directory containing the files.
        dest_dir (str): The path to the destination directory where the files will be moved.
        num_files_to_move (int): The number of files to move from the source directory to the destination directory.
    """
    if not os.path.exists(dest_dir):
        os.makedirs(dest_dir) 

    image_ext = ['.jpg', '.jpeg', '.png']
    image_files = [entry.name for entry in os.scandir(source_dir)
             if entry.is_file() and os.path.splitext(entry.name)[1].lower() in image_ext]
       
    if num_files_to_move > len(image_files):
        raise ValueError("num_files_to_move exceeds the number of available files.")
    
    image_files_to_move = random.sample(image_files, num_files_to_move)

    for image_filename in image_files_to_move:
        name, ext = os.path.splitext(image_filename)
        if ext.lower() in image_ext:
            xml_filename = name + '.xml'
            if os.path.exists(os.path.join(source_dir, xml_filename)):
                # Move image file
                src_image = os.path.join(source_dir, image_filename)
                dst_image = os.path.join(dest_dir, image_filename)
                shutil.move(src_image, dst_image)
                print(f"Moved {image_filename} to {dest_dir}")

                # Move XML file
                src_xml = os.path.join(source_dir, xml_filename)
                dst_xml = os.path.join(dest_dir, xml_filename)
                shutil.move(src_xml, dst_xml)
                print(f"Moved {xml_filename} to {dest_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Move image and XML files to a destination folder.")
    parser.add_argument("--source_dir", type=str, required=True, help="The path to the source directory containing the files.")
    parser.add_argument("--dest_dir", type=str, required=True, help="The path to the destination directory where the files will be moved.")
    parser.add_argument("--num_files_to_move", type=int, required=True, help="The number of randomly selected files that will be moved.")
    args = parser.parse_args()
    move_image_and_xml(args.source_dir, args.dest_dir, int(args.num_files_to_move))

# Run the script with the following command:
# python split_dataset.py --source_dir images\train --dest_dir images\val --num_files_to_move 10