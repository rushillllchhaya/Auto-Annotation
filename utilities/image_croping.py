import os
import cv2
import numpy as np
from glob import glob

# ================================
# CONFIG
# ============================
"/media/wi/ssd_hub/Avinash_work/original"
image_dir = "/media/wi/ssd_hub/Avinash_work/original"
label_dir = "/media/wi/ssd_hub/Avinash_work/labels"
output_dir = "/media/wi/ssd_hub/aiyshwarya_work/synthetic_waste_image_data_generation/data/cropped_objects_1"

os.makedirs(output_dir, exist_ok=True)

# Class names
class_names = {
    0: "Blue_HD",
    1: "Red_HD",
    2: "White_HD",
    3: "Color_HD",
    4: "Unknown",
    5: "Film",
    6: "Oil_Pouch",
    7: "Milk_Packaging",
    8: "HMLD",
    9: "Clear_PP",
    10: "White_PP",
    11: "Black_PP",
    12: "Color_PP",
    13: "Red_PP",
    14: "HIPS",
    15: "MLP",
    16: "Newspaper",
    17: "Cardboard",
    18: "Paper",
    19: "Greyboard",
    20: "Aluminium_Cans",
    21: "Aluminium_Foil",
    22: "Steel",
    23: "PET",
    24: "Glass_PP"
}

# Create class folders
for cid, cname in class_names.items():
    os.makedirs(os.path.join(output_dir, cname), exist_ok=True)

# ================================
# PROCESS
# ================================
image_paths = glob(os.path.join(image_dir, "*.*"))

for img_path in image_paths:
    img_name = os.path.basename(img_path)
    name_no_ext = os.path.splitext(img_name)[0]
    label_path = os.path.join(label_dir, name_no_ext + ".txt")

    if not os.path.exists(label_path):
        continue

    image = cv2.imread(img_path)
    if image is None:
        continue

    h, w = image.shape[:2]

    with open(label_path, "r") as f:
        lines = f.readlines()

    obj_count = 0

    for line in lines:
        parts = line.strip().split()
        if len(parts) < 7:
            continue

        class_id = int(parts[0])
        coords = list(map(float, parts[1:]))

        # Convert normalized coords to pixel coords
        polygon = []
        for i in range(0, len(coords), 2):
            x = int(coords[i] * w)
            y = int(coords[i + 1] * h)
            polygon.append([x, y])

        polygon = np.array(polygon, dtype=np.int32)

        # Create mask
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillPoly(mask, [polygon], 255)

        # Extract object
        masked = cv2.bitwise_and(image, image, mask=mask)

        # Bounding box from polygon
        x, y, bw, bh = cv2.boundingRect(polygon)
        crop = masked[y:y+bh, x:x+bw]

        if crop.size == 0:
            continue

        # Save crop
        class_name = class_names.get(class_id, "Unknown")
        save_dir = os.path.join(output_dir, class_name)

        save_name = f"{name_no_ext}_{obj_count}.png"
        save_path = os.path.join(save_dir, save_name)

        cv2.imwrite(save_path, crop)
        obj_count += 1

    print(f"Processed: {img_name} → {obj_count} objects")

print("\nDone. Cropped objects saved to:", output_dir)




# import os
# import cv2
# import numpy as np

# # ================================
# # CONFIG
# # ================================
# source_dir = "/media/wi/ssd_hub/Avinash_work/original"
# output_dir = "/media/wi/ssd_hub/Avinash_work/cropped_objects"

# os.makedirs(output_dir, exist_ok=True)

# # Class names
# class_names = {
#     0: "Blue_HD",
#     1: "Red_HD",
#     2: "White_HD",
#     3: "Color_HD",
#     4: "Unknown",
#     5: "Film",
#     6: "Oil_Pouch",
#     7: "Milk_Packaging",
#     8: "HMLD",
#     9: "Clear_PP",
#     10: "White_PP",
#     11: "Black_PP",
#     12: "Color_PP",
#     13: "Red_PP",
#     14: "HIPS",
#     15: "MLP",
#     16: "Newspaper",
#     17: "Cardboard",
#     18: "Paper",
#     19: "Greyboard",
#     20: "Aluminium_Cans",
#     21: "Aluminium_Foil",
#     22: "Steel",
#     23: "PET",
#     24: "Glass_PP"
# }

# # Create class folders
# for cid, cname in class_names.items():
#     os.makedirs(os.path.join(output_dir, cname), exist_ok=True)

# # Supported image extensions
# valid_ext = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")

# # ================================
# # PROCESS
# # ================================
# files = os.listdir(source_dir)

# image_files = [f for f in files if f.lower().endswith(valid_ext)]

# for img_name in image_files:
#     img_path = os.path.join(source_dir, img_name)
#     name_no_ext = os.path.splitext(img_name)[0]
#     label_path = os.path.join(source_dir, name_no_ext + ".txt")

#     if not os.path.exists(label_path):
#         continue

#     image = cv2.imread(img_path)
#     if image is None:
#         continue

#     h, w = image.shape[:2]

#     with open(label_path, "r") as f:
#         lines = f.readlines()

#     obj_count = 0

#     for line in lines:
#         parts = line.strip().split()
#         if len(parts) < 7:
#             continue

#         class_id = int(parts[0])
#         coords = list(map(float, parts[1:]))

#         # Convert normalized coords to pixel coords
#         polygon = []
#         for i in range(0, len(coords), 2):
#             x = int(coords[i] * w)
#             y = int(coords[i + 1] * h)
#             polygon.append([x, y])

#         polygon = np.array(polygon, dtype=np.int32)

#         # Create mask
#         mask = np.zeros((h, w), dtype=np.uint8)
#         cv2.fillPoly(mask, [polygon], 255)

#         # Extract object
#         masked = cv2.bitwise_and(image, image, mask=mask)

#         # Bounding box
#         x, y, bw, bh = cv2.boundingRect(polygon)
#         crop = masked[y:y+bh, x:x+bw]

#         if crop.size == 0:
#             continue

#         # Save crop
#         class_name = class_names.get(class_id, "Unknown")
#         save_dir = os.path.join(output_dir, class_name)

#         save_name = f"{name_no_ext}_{obj_count}.png"
#         save_path = os.path.join(save_dir, save_name)

#         cv2.imwrite(save_path, crop)
#         obj_count += 1

#     print(f"Processed: {img_name} → {obj_count} objects")

# print("\nDone. Cropped objects saved to:", output_dir)
