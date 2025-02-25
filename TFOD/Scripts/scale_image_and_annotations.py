from PIL import Image
import xml.etree.ElementTree as ET
from pathlib import Path
import argparse

def resize_image_and_annotations(image_path: Path, xml_path: Path, target_width: int):
    # Read the image
    try:
        img = Image.open(str(image_path))
    except Exception as e:
        print(f"Could not read image: {image_path}, error: {e}")
        return None
    
    # Calculate new dimensions
    width, height = img.size
    aspect_ratio = height / width
    new_width = target_width
    new_height = int(target_width * aspect_ratio)
    
    # Resize image
    resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Update XML annotations
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # Update image size in XML
    size = root.find('size')
    size.find('width').text = str(new_width)
    size.find('height').text = str(new_height)
    
    # Calculate scaling factors
    width_factor = new_width / width
    height_factor = new_height / height
    
    # Update bounding box coordinates
    for obj in root.findall('object'):
        bbox = obj.find('bndbox')
        
        # Get current coordinates
        xmin = float(bbox.find('xmin').text)
        ymin = float(bbox.find('ymin').text)
        xmax = float(bbox.find('xmax').text)
        ymax = float(bbox.find('ymax').text)
        
        # Scale coordinates
        bbox.find('xmin').text = str(int(xmin * width_factor))
        bbox.find('ymin').text = str(int(ymin * height_factor))
        bbox.find('xmax').text = str(int(xmax * width_factor))
        bbox.find('ymax').text = str(int(ymax * height_factor))
    
    # Create output directories if they don't exist
    output_dir = image_path.parents[1] / "resized" / image_path.parent.name
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save resized image and updated XML
    output_image_path = output_dir / image_path.name
    output_xml_path = output_dir / xml_path.name
    
    # Save with original format and quality
    resized_img.save(str(output_image_path), quality=95, optimize=True)
    tree.write(str(output_xml_path))
    
    return output_image_path, output_xml_path

def process_directory(image_dir: str, target_width: int):
    image_dir = Path(image_dir)
    
    # Get all image files (supporting multiple formats)
    image_extensions = ('.jpg', '.jpeg', '.png')
    image_files = [f for f in image_dir.iterdir() if f.suffix.lower() in image_extensions]
    
    # Process all images with corresponding XML files
    for image_path in image_files:
        xml_path = image_path.with_suffix('.xml')
        
        if xml_path.exists():
            try:
                output_paths = resize_image_and_annotations(image_path, xml_path, target_width)
                if output_paths:
                    print(f"Processed: {image_path.name}")
            except Exception as e:
                print(f"Error processing {image_path.name}: {str(e)}")
        else:
            print(f"No XML file found for: {image_path.name}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Resize images and update annotations.")
    parser.add_argument("--image_dir", type=str, required=True, help="The path to the directory containing the images.")
    parser.add_argument("--target_width", type=int, default=640, help="The target width for the resized images.")
    args = parser.parse_args()
    process_directory(args.image_dir, int(args.target_width))