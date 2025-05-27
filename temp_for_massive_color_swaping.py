from utils import analyze_image_colors, swap_color
import os
from PIL import Image
import glob


def swap_and_save_image(input_path, output_dir, target_color, replacement_color):
    img = Image.open(input_path).convert("RGBA")
    pixels = img.load()
    
    width, height = img.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if (r, g, b) == target_color:
                pixels[x, y] = (*replacement_color, a)
    
    # Create output filename
    base_name = os.path.basename(input_path)
    name, ext = os.path.splitext(base_name)
    output_name = f"{name}_swapped{ext}"
    output_path = os.path.join(output_dir, output_name)

    img.save(output_path)
    print(f"✅ Saved swapped image to: {output_path}")
    
def batch_swap_images(input_folder, output_folder, target_color, replacement_color):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".png"):
            input_path = os.path.join(input_folder, filename)
            swap_and_save_image(input_path, output_folder, target_color, replacement_color)
            
            ############ massive color swapping help #####
            ###### make sure to augment before use #######
'''
def main():
    input_folder = r"C:\Users\dream\OneDrive\Desktop\1000 Down\Skill_Tree_Node_Images"
    output_folder = os.path.join(input_folder, "Swapped")
    os.makedirs(output_folder, exist_ok=True)

    target_color = (220, 22, 255)  # the hot neon pink
    new_color = (153, 102, 51)     # deep yellowish brown

    pattern = os.path.join(input_folder, "subpath*.png")
    matched_files = glob.glob(pattern)
    print(f"🔍 Found {len(matched_files)} matching images.")

    for image_path in matched_files:
        try:
            swapped_path = swap_color(image_path, target_color, new_color)

            # ✅ Reopen the swapped file as an Image object
            img = Image.open(swapped_path).convert("RGBA")

            # Save it into the new folder with the same base name
            base_name = os.path.basename(swapped_path)
            output_path = os.path.join(output_folder, base_name)
            img.save(output_path)
            print(f"✅ Saved: {output_path}")

        except Exception as e:
            print(f"❌ Failed on {os.path.basename(image_path)}: {e}")

'''