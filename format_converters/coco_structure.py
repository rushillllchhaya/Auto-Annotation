import json
import os

# === CONFIG ===
# Path to your COCO JSON file
COCO_FILE_PATH = "/media/wi/ssd_hub/Ishika_works/color_dataset/coco_added_cats.json"

def extract_coco_categories(json_path):
    if not os.path.exists(json_path):
        print(f"❌ Error: File not found at {json_path}")
        return

    print(f"📂 Loading COCO file from: {json_path}")
    with open(json_path, 'r') as f:
        coco_data = json.load(f)

    # 1. Print high-level COCO structure (keys)
    print("\n--- COCO JSON Root Keys ---")
    print(list(coco_data.keys()))

    # 2. Extract and print Categories
    if 'categories' not in coco_data:
        print("\n❌ Error: No 'categories' key found in the COCO JSON.")
        return

    categories = coco_data['categories']
    print(f"\n--- Extracted Categories (Total: {len(categories)}) ---")
    print(f"{'ID':<5} | {'Name':<25} | {'Supercategory':<20}")
    print("-" * 60)

    for cat in categories:
        cat_id = cat.get("id", "N/A")
        cat_name = cat.get("name", "N/A")
        supercategory = cat.get("supercategory", "None")
        
        print(f"{cat_id:<5} | {cat_name:<25} | {supercategory:<20}")

if __name__ == "__main__":
    extract_coco_categories(COCO_FILE_PATH)