# import os
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# LABEL_DIR = "/home/wi/Avinash_Works/waste-masknet/waste/data/yolo_labels_1"
# CLASSES_FILE = "/home/wi/Avinash_Works/waste-masknet/waste/data/yolo_labels_1/classes.txt"


# # =========================================================
# # LOAD CLASSES
# # =========================================================
# with open(CLASSES_FILE, "r") as f:
#     class_names = [line.strip() for line in f if line.strip()]

# num_classes = len(class_names)

# # =========================================================
# # INIT COUNTERS
# # =========================================================
# object_count = defaultdict(int)   # total objects per class
# image_count = defaultdict(int)    # total images per class

# total_images = 0
# total_objects = 0


# # =========================================================
# # PROCESS LABEL FILES
# # =========================================================
# for file in os.listdir(LABEL_DIR):
#     if not file.endswith(".txt"):
#         continue
#     if file == "classes.txt":
#         continue

#     total_images += 1
#     file_path = os.path.join(LABEL_DIR, file)

#     classes_in_image = set()

#     with open(file_path, "r") as f:
#         lines = f.readlines()

#     for line in lines:
#         parts = line.strip().split()
#         if len(parts) < 1:
#             continue

#         class_id = int(parts[0])

#         object_count[class_id] += 1
#         total_objects += 1

#         classes_in_image.add(class_id)

#     # count image presence per class
#     for cid in classes_in_image:
#         image_count[cid] += 1


# # =========================================================
# # PRINT RESULTS
# # =========================================================
# print("\n========== DATASET STATISTICS ==========\n")

# print(f"Total Images  : {total_images}")
# print(f"Total Objects : {total_objects}\n")

# print(f"{'Class':20s} {'Objects':10s} {'Images':10s}")
# print("-" * 45)

# for i, name in enumerate(class_names):
#     obj = object_count[i]
#     img = image_count[i]
#     print(f"{name:20s} {obj:<10d} {img:<10d}")


# # =========================================================
# # SAVE TO FILE
# # =========================================================
# output_path = os.path.join(LABEL_DIR, "class_stats.txt")

# with open(output_path, "w") as f:
#     f.write("Class\tObjects\tImages\n")
#     for i, name in enumerate(class_names):
#         f.write(f"{name}\t{object_count[i]}\t{image_count[i]}\n")

# print(f"\n[INFO] Stats saved to: {output_path}")



# import os
# import shutil
# from tqdm import tqdm

# # =========================================================
# # INPUT FOLDERS
# # =========================================================
# INPUT_DIRS = [
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels1/train",
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels1/val",
#     "/home/wi/Avinash_Works/waste-masknet/waste/data/yolo_labels_1"
# ]

# # =========================================================
# # OUTPUT FOLDER
# # =========================================================
# OUTPUT_DIR = "/media/wi/ssd_hub/Avinash_work/new_labels"
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # =========================================================
# # MERGE PROCESS
# # =========================================================
# total_files = 0

# for input_dir in INPUT_DIRS:
#     if not os.path.exists(input_dir):
#         print(f"⚠️ Skipping missing folder: {input_dir}")
#         continue

#     files = [f for f in os.listdir(input_dir) if f.endswith(".txt")]
#     print(f"\n📂 Processing: {input_dir} ({len(files)} files)")

#     for file_name in tqdm(files):
#         src_path = os.path.join(input_dir, file_name)
#         dst_path = os.path.join(OUTPUT_DIR, file_name)

#         # Handle duplicate names
#         if os.path.exists(dst_path):
#             base, ext = os.path.splitext(file_name)
#             count = 1
#             while True:
#                 new_name = f"{base}_{count}{ext}"
#                 new_dst_path = os.path.join(OUTPUT_DIR, new_name)
#                 if not os.path.exists(new_dst_path):
#                     dst_path = new_dst_path
#                     break
#                 count += 1

#         shutil.copy2(src_path, dst_path)
#         total_files += 1

# print("\n=========================================================")
# print(f"✅ Total files merged: {total_files}")
# print(f"📁 Output folder: {OUTPUT_DIR}")
# print("=========================================================")


# import os
# import shutil

# # Directories
# TRAIN_LABELS = "/media/wi/ssd_hub/Avinash_work/dataset/labels2/train"
# VAL_LABELS   = "/media/wi/ssd_hub/Avinash_work/dataset/labels2/val"
# IMAGES_DIR   = "/home/wi/Avinash_Works/waste-masknet/waste/data/images"
# OUTPUT_DIR   = "/media/wi/ssd_hub/Avinash_work/dataset/new_labels1"

# # Supported image extensions
# IMAGE_EXTS = {".jpeg", ".jpg", ".png"}

# def main():
#     os.makedirs(OUTPUT_DIR, exist_ok=True)

#     # Build a set of image stems for fast lookup
#     # e.g. "IN-SURAT-..._162747_" from "IN-SURAT-..._162747_.jpeg"
#     image_stems = {
#         os.path.splitext(f)[0]
#         for f in os.listdir(IMAGES_DIR)
#         if os.path.splitext(f)[1].lower() in IMAGE_EXTS
#     }

#     copied  = 0
#     skipped = 0

#     label_dirs = {
#         "TRAIN": TRAIN_LABELS,
#         "VAL":   VAL_LABELS,
#     }

#     for split, label_dir in label_dirs.items():
#         print(f"\n--- Processing {split} labels ---")
#         for fname in sorted(os.listdir(label_dir)):
#             if not fname.endswith(".txt"):
#                 continue

#             stem = os.path.splitext(fname)[0]  # filename without .txt

#             if stem in image_stems:
#                 src = os.path.join(label_dir, fname)
#                 dst = os.path.join(OUTPUT_DIR, fname)
#                 shutil.copy2(src, dst)
#                 print(f"[COPIED]  {fname}")
#                 copied += 1
#             else:
#                 print(f"[SKIPPED] {fname}  (no matching image)")
#                 skipped += 1

#     print("\n==============================")
#     print(f" Done!")
#     print(f" Copied : {copied}")
#     print(f" Skipped: {skipped}")
#     print(f" Output : {OUTPUT_DIR}")
#     print("==============================")

# if __name__ == "__main__":
#     main()




# import os
# from pathlib import Path
# from collections import Counter

# # ==========================================================
# # PATHS
# # ==========================================================
# IMAGE_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/train")
# LABEL_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/labels/train")

# # ==========================================================
# # OPTIONAL CLASS MAPS
# # Replace / extend if needed
# # ==========================================================

# CLASSES_29 = {
#     0:"class_0", 1:"class_1", 2:"class_2", 3:"class_3", 4:"class_4",
#     5:"class_5", 6:"class_6", 7:"class_7", 8:"class_8", 9:"class_9",
#     10:"class_10",11:"class_11",12:"class_12",13:"class_13",14:"class_14",
#     15:"class_15",16:"class_16",17:"class_17",18:"class_18",19:"class_19",
#     20:"class_20",21:"class_21",22:"class_22",23:"class_23",24:"class_24",
#     25:"class_25",26:"class_26",27:"class_27",28:"class_28"
# }

# CLASSES_20 = {
#     0:"Blue_HD",
#     1:"Red_HD",
#     2:"White_HD",
#     3:"Green_HD",
#     4:"Black_HD",
#     5:"Color_HD",
#     6:"Clear_pp",
#     7:"White_pp",
#     8:"Black_pp",
#     9:"Red_pp",
#     10:"Green_pp",
#     11:"Blue_pp",
#     12:"Color_pp",
#     13:"Glass_pp",
#     14:"HIPS",
#     15:"Aluminium_Cans",
#     16:"Aluminium_Foil",
#     17:"Steel",
#     18:"PET",
#     19:"Unknown",
# }

# # ==========================================================
# # ANALYZE LABELS
# # ==========================================================
# counter = Counter()
# bad_files = []
# missing_labels = 0

# image_exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# images = [f for f in IMAGE_DIR.iterdir() if f.suffix.lower() in image_exts]

# for img in images:
#     lbl = LABEL_DIR / f"{img.stem}.txt"

#     if not lbl.exists():
#         missing_labels += 1
#         continue

#     try:
#         with open(lbl, "r") as f:
#             lines = f.read().strip().splitlines()

#         for line in lines:
#             parts = line.strip().split()
#             if not parts:
#                 continue

#             cls = int(float(parts[0]))
#             counter[cls] += 1

#     except Exception:
#         bad_files.append(lbl.name)

# # ==========================================================
# # REPORT
# # ==========================================================
# used_classes = sorted(counter.keys())

# print("\n================ DATASET REPORT ================\n")
# print(f"Total images checked      : {len(images)}")
# print(f"Images missing labels     : {missing_labels}")
# print(f"Bad label files           : {len(bad_files)}")
# print(f"Unique class IDs found    : {len(used_classes)}")
# print(f"Class IDs present         : {used_classes}")

# # Guess whether 20-class or 29-class
# max_cls = max(used_classes) if used_classes else -1

# if max_cls <= 19:
#     print("\nLikely using 20-class system\n")
#     class_map = CLASSES_20
# elif max_cls <= 28:
#     print("\nLikely using 29-class system\n")
#     class_map = CLASSES_29
# else:
#     print("\nUnknown class system (IDs exceed 28)\n")
#     class_map = {}

# print("============== CLASS DISTRIBUTION ==============\n")

# for cid in used_classes:
#     name = class_map.get(cid, f"class_{cid}")
#     print(f"{cid:2d}  {name:20s} : {counter[cid]}")

# if bad_files:
#     print("\n============== BAD FILES (first 20) ==============\n")
#     for x in bad_files[:20]:
#         print(x)

# print("\n==================== DONE ====================\n")




# import os
# from pathlib import Path
# from collections import Counter

# # ==========================================================
# # PATHS
# # ==========================================================
# IMAGE_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/train")
# LABEL_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/labels/train")

# # ==========================================================
# # EXACT 29-CLASS MAP
# # ==========================================================
# CLASSES_29 = {
#     0:  "Blue_HD",
#     1:  "Red_HD",
#     2:  "White_HD",
#     3:  "Color_HD",
#     4:  "Unknown",
#     5:  "Film",
#     6:  "Oil_Pouch",
#     7:  "Milk_Packaging",
#     8:  "HMLD",
#     9:  "Clear_PP",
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
#     24: "Glass_PP",
#     25: "Green_HD",
#     26: "Black_HD",
#     27: "Blue_PP",
#     28: "Green_PP",
# }

# # ==========================================================
# # EXACT 20-CLASS MAP
# # ==========================================================
# CLASSES_20 = {
#     0:  "Blue_HD",
#     1:  "Red_HD",
#     2:  "White_HD",
#     3:  "Green_HD",
#     4:  "Black_HD",
#     5:  "Color_HD",
#     6:  "Clear_pp",
#     7:  "White_pp",
#     8:  "Black_pp",
#     9:  "Red_pp",
#     10: "Green_pp",
#     11: "Blue_pp",
#     12: "Color_pp",
#     13: "Glass_pp",
#     14: "HIPS",
#     15: "Aluminium_Cans",
#     16: "Aluminium_Foil",
#     17: "Steel",
#     18: "PET",
#     19: "Unknown",
# }

# # ==========================================================
# # READ LABELS
# # ==========================================================
# counter = Counter()
# bad_files = []

# for lbl in LABEL_DIR.glob("*.txt"):
#     try:
#         with open(lbl, "r") as f:
#             lines = f.read().strip().splitlines()

#         for line in lines:
#             parts = line.strip().split()
#             if not parts:
#                 continue

#             cls_id = int(float(parts[0]))
#             counter[cls_id] += 1

#     except Exception:
#         bad_files.append(lbl.name)

# used_ids = sorted(counter.keys())
# used_set = set(used_ids)

# # ==========================================================
# # EXACT FORMAT CHECK
# # ==========================================================
# set20 = set(CLASSES_20.keys())
# set29 = set(CLASSES_29.keys())

# is_20 = used_set.issubset(set20)
# is_29 = used_set.issubset(set29)

# # ==========================================================
# # REPORT
# # ==========================================================
# print("\n================ DATASET REPORT ================\n")
# print(f"Total label files checked : {len(list(LABEL_DIR.glob('*.txt')))}")
# print(f"Bad label files           : {len(bad_files)}")
# print(f"Unique class IDs found    : {len(used_ids)}")
# print(f"Class IDs present         : {used_ids}")

# if is_20 and not any(i > 19 for i in used_ids):
#     detected = "EXACT 20-CLASS SYSTEM"
#     class_map = CLASSES_20
# elif is_29:
#     detected = "EXACT 29-CLASS SYSTEM"
#     class_map = CLASSES_29
# else:
#     detected = "MIXED / UNKNOWN CUSTOM SYSTEM"
#     class_map = {}

# print(f"\nDetected Format : {detected}\n")

# print("============== CLASS DISTRIBUTION ==============\n")

# for cid in used_ids:
#     name = class_map.get(cid, f"class_{cid}")
#     print(f"{cid:2d}  {name:20s} : {counter[cid]}")

# # Missing classes from detected schema
# if detected == "EXACT 20-CLASS SYSTEM":
#     missing = sorted(set20 - used_set)
# elif detected == "EXACT 29-CLASS SYSTEM":
#     missing = sorted(set29 - used_set)
# else:
#     missing = []

# if missing:
#     print("\n============== UNUSED CLASSES ==============\n")
#     for cid in missing:
#         print(f"{cid:2d}  {class_map[cid]}")

# print("\n==================== DONE ====================\n")



# import shutil
# from pathlib import Path
# from tqdm import tqdm

# # ==========================================================
# # PATHS
# # ==========================================================
# FINAL_LABELS_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/final_merged_labels")

# TRAIN_IMG_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/train")
# VAL_IMG_DIR   = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/val")

# # ==========================================================
# # OUTPUT
# # ==========================================================
# OUT_BASE      = Path("/media/wi/ssd_hub/Avinash_work/dataset/remaining_label_matching")
# OUT_TRAIN     = OUT_BASE / "train"
# OUT_VAL       = OUT_BASE / "val"
# OUT_UNMATCHED = OUT_BASE / "unmatched"

# OUT_TRAIN.mkdir(parents=True, exist_ok=True)
# OUT_VAL.mkdir(parents=True, exist_ok=True)
# OUT_UNMATCHED.mkdir(parents=True, exist_ok=True)

# # ==========================================================
# # IMAGE STEM INDEX
# # ==========================================================
# IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPG", ".JPEG", ".PNG"}

# print("📌 Indexing train images...")
# train_stems = {
#     f.stem for f in TRAIN_IMG_DIR.iterdir()
#     if f.is_file() and f.suffix in IMG_EXTS
# }

# print("📌 Indexing val images...")
# val_stems = {
#     f.stem for f in VAL_IMG_DIR.iterdir()
#     if f.is_file() and f.suffix in IMG_EXTS
# }

# # ==========================================================
# # PROCESS LABELS
# # ==========================================================
# label_files = list(FINAL_LABELS_DIR.glob("*.txt"))

# train_count = 0
# val_count = 0
# unmatched_count = 0
# both_count = 0

# print("📌 Matching labels with image folders...")

# for lbl in tqdm(label_files):
#     stem = lbl.stem

#     in_train = stem in train_stems
#     in_val   = stem in val_stems

#     # If somehow in both, prefer train
#     if in_train and in_val:
#         shutil.copy2(lbl, OUT_TRAIN / lbl.name)
#         both_count += 1
#         train_count += 1

#     elif in_train:
#         shutil.copy2(lbl, OUT_TRAIN / lbl.name)
#         train_count += 1

#     elif in_val:
#         shutil.copy2(lbl, OUT_VAL / lbl.name)
#         val_count += 1

#     else:
#         shutil.copy2(lbl, OUT_UNMATCHED / lbl.name)
#         unmatched_count += 1

# # ==========================================================
# # SUMMARY
# # ==========================================================
# print("\n================ MATCHING COMPLETE ================\n")
# print(f"Total labels checked      : {len(label_files)}")
# print(f"Matched with train images : {train_count}")
# print(f"Matched with val images   : {val_count}")
# print(f"Matched in both folders   : {both_count}")
# print(f"Unmatched labels          : {unmatched_count}")

# print("\nSaved to:")
# print(OUT_BASE)

# print("\n===================================================")



# from pathlib import Path
# from tqdm import tqdm

# # ==========================================================
# # PATHS
# # ==========================================================
# TRAIN_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/train")
# VAL_DIR   = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/val")

# DATA_DIR  = Path("/home/wi/Avinash_Works/waste-masknet/waste/data/images")

# # ==========================================================
# # IMAGE EXTENSIONS
# # ==========================================================
# IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPG", ".JPEG", ".PNG"}

# # ==========================================================
# # INDEX TRAIN / VAL STEMS
# # ==========================================================
# print("📌 Indexing train images...")
# train_stems = {
#     f.stem for f in TRAIN_DIR.iterdir()
#     if f.is_file() and f.suffix in IMG_EXTS
# }

# print("📌 Indexing val images...")
# val_stems = {
#     f.stem for f in VAL_DIR.iterdir()
#     if f.is_file() and f.suffix in IMG_EXTS
# }

# print("📌 Checking data/images matches...")

# # ==========================================================
# # MATCH CHECK
# # ==========================================================
# data_files = [
#     f for f in DATA_DIR.iterdir()
#     if f.is_file() and f.suffix in IMG_EXTS
# ]

# train_match = 0
# val_match = 0
# both_match = 0
# unmatched = 0

# for f in tqdm(data_files):
#     stem = f.stem

#     in_train = stem in train_stems
#     in_val   = stem in val_stems

#     if in_train and in_val:
#         both_match += 1
#     elif in_train:
#         train_match += 1
#     elif in_val:
#         val_match += 1
#     else:
#         unmatched += 1

# # ==========================================================
# # SUMMARY
# # ==========================================================
# print("\n================ MATCH REPORT ================\n")
# print(f"Total data/images checked : {len(data_files)}")
# print(f"Matched in train          : {train_match}")
# print(f"Matched in val            : {val_match}")
# print(f"Matched in both           : {both_match}")
# print(f"Unmatched                 : {unmatched}")

# print("\n==============================================")



# import random
# import shutil
# from pathlib import Path
# from tqdm import tqdm

# # ==========================================================
# # SOURCE PATHS
# # ==========================================================
# EXTRA_IMAGE_DIR = Path("/home/wi/Avinash_Works/waste-masknet/waste/data/images")
# EXTRA_LABEL_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/final_merged_labels")

# # ==========================================================
# # EXISTING DATASET PATHS
# # ==========================================================
# TRAIN_IMG_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/train")
# VAL_IMG_DIR   = Path("/media/wi/ssd_hub/Avinash_work/dataset/images/val")

# TRAIN_LBL_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/updated_labels/train")
# VAL_LBL_DIR   = Path("/media/wi/ssd_hub/Avinash_work/dataset/updated_labels/val")

# # ==========================================================
# # SETTINGS
# # ==========================================================
# SPLIT_RATIO = 0.80
# RANDOM_SEED = 42

# IMG_EXTS = [".jpg", ".jpeg", ".png", ".bmp", ".webp", ".JPG", ".JPEG", ".PNG"]

# # ==========================================================
# # INDEX CURRENT DATASET STEMS
# # ==========================================================
# print("📌 Indexing existing dataset...")

# existing_train = {f.stem for f in TRAIN_IMG_DIR.iterdir() if f.is_file()}
# existing_val   = {f.stem for f in VAL_IMG_DIR.iterdir() if f.is_file()}

# existing_all = existing_train | existing_val

# # ==========================================================
# # INDEX EXTRA LABELS
# # ==========================================================
# label_map = {f.stem: f for f in EXTRA_LABEL_DIR.glob("*.txt")}

# # ==========================================================
# # FIND ONLY NEW MATCHING IMAGE-LABEL PAIRS
# # ==========================================================
# print("📌 Finding unmatched valid image-label pairs...")

# pairs = []

# for img_file in EXTRA_IMAGE_DIR.iterdir():
#     if not img_file.is_file():
#         continue

#     if img_file.suffix not in IMG_EXTS:
#         continue

#     stem = img_file.stem

#     # skip already existing in dataset
#     if stem in existing_all:
#         continue

#     # must have label
#     if stem in label_map:
#         pairs.append((img_file, label_map[stem]))

# print(f"Valid new pairs found : {len(pairs)}")

# # ==========================================================
# # SHUFFLE + SPLIT
# # ==========================================================
# random.seed(RANDOM_SEED)
# random.shuffle(pairs)

# train_count = int(len(pairs) * SPLIT_RATIO)
# train_pairs = pairs[:train_count]
# val_pairs   = pairs[train_count:]

# print(f"Train pairs to add : {len(train_pairs)}")
# print(f"Val pairs to add   : {len(val_pairs)}")

# # ==========================================================
# # COPY TRAIN
# # ==========================================================
# print("📌 Adding pairs to TRAIN...")

# for img_src, lbl_src in tqdm(train_pairs):
#     shutil.copy2(img_src, TRAIN_IMG_DIR / img_src.name)
#     shutil.copy2(lbl_src, TRAIN_LBL_DIR / lbl_src.name)

# # ==========================================================
# # COPY VAL
# # ==========================================================
# print("📌 Adding pairs to VAL...")

# for img_src, lbl_src in tqdm(val_pairs):
#     shutil.copy2(img_src, VAL_IMG_DIR / img_src.name)
#     shutil.copy2(lbl_src, VAL_LBL_DIR / lbl_src.name)

# # ==========================================================
# # FINAL SUMMARY
# # ==========================================================
# print("\n================ MERGE COMPLETE ================\n")
# print(f"Total new pairs added : {len(pairs)}")
# print(f"Added to TRAIN        : {len(train_pairs)}")
# print(f"Added to VAL          : {len(val_pairs)}")

# print(f"\nFinal Train Images ≈ {len(existing_train) + len(train_pairs)}")
# print(f"Final Val Images   ≈ {len(existing_val) + len(val_pairs)}")

# print("\n===============================================")


# from pathlib import Path

# IMG_EXTS={".jpg",".jpeg",".png",".bmp",".webp",".tif",".tiff"}

# for split in ["train","val"]:
#     img_dir=Path(f"/media/wi/ssd_hub/Avinash_work/dataset/images/{split}")
#     lbl_dir=Path(f"/media/wi/ssd_hub/Avinash_work/dataset/updated_labels/{split}")

#     print(f"\n=== {split.upper()} ===")

#     missing=[]

#     for img in img_dir.iterdir():
#         if img.suffix.lower() in IMG_EXTS:
#             lbl=lbl_dir/(img.stem + ".txt")
#             if not lbl.exists():
#                 missing.append(img.name)

#     print("Missing exact label matches:", len(missing))

#     for x in missing[:50]:
#         print(x)



# """
# Convert custom waste annotation JSON files to a single combined COCO format file.

# Usage:
#     python3 testing.py --input_dir /home/wi/Avinash_Works/waste-masknet/waste/data/json_folder_1 --output /media/wi/ssd_hub/Ishika_works/coco_combined.json

#     # Optional: specify image directory to auto-fill image dimensions
#     python3 testing.py --input_dir /path/to/json_folder_1 --output coco_combined.json --image_dir /path/to/images
# """

# import json
# import os
# import glob
# import argparse
# from pathlib import Path
# from datetime import datetime
# from collections import OrderedDict


# # ── helpers ──────────────────────────────────────────────────────────────────

# def get_image_size(image_path):
#     """Return (width, height) for an image file, or (0, 0) if unreadable."""
#     try:
#         from PIL import Image
#         with Image.open(image_path) as img:
#             return img.size  # (width, height)
#     except Exception:
#         return 0, 0


# def polygon_to_bbox(points):
#     """
#     Convert a flat list of polygon coordinates [x1,y1,x2,y2,...] to
#     COCO bounding box [x_min, y_min, width, height].
#     """
#     xs = points[0::2]
#     ys = points[1::2]
#     x_min, x_max = min(xs), max(xs)
#     y_min, y_max = min(ys), max(ys)
#     return [x_min, y_min, x_max - x_min, y_max - y_min]


# def polygon_area(points):
#     """Shoelace formula for polygon area from a flat coordinate list."""
#     xs = points[0::2]
#     ys = points[1::2]
#     n = len(xs)
#     area = 0.0
#     for i in range(n):
#         j = (i + 1) % n
#         area += xs[i] * ys[j]
#         area -= xs[j] * ys[i]
#     return abs(area) / 2.0


# # ── category builder ─────────────────────────────────────────────────────────

# def build_categories(labels):
#     """
#     Build a COCO categories list from the label list found in the JSON.
#     Category IDs start at 1 (COCO convention).
#     Returns:
#         categories  – list of COCO category dicts
#         name_to_id  – dict mapping label name → category_id
#     """
#     categories = []
#     name_to_id = {}
#     for idx, label in enumerate(labels, start=1):
#         name = label["name"]
#         supercategory = label.get("parent", "") or "none"
#         categories.append({
#             "id": idx,
#             "name": name,
#             "supercategory": supercategory,
#         })
#         name_to_id[name] = idx
#     return categories, name_to_id


# # ── main converter ────────────────────────────────────────────────────────────

# def convert(input_dir, output_path, image_dir=None, image_ext=(".jpg", ".jpeg", ".png")):
#     json_files = sorted(glob.glob(os.path.join(input_dir, "*.json")))
#     if not json_files:
#         raise FileNotFoundError(f"No JSON files found in: {input_dir}")

#     print(f"Found {len(json_files)} JSON file(s) in '{input_dir}'")

#     # ── pass 1: collect all label names across every file so the
#     #    category list is complete and consistent ──────────────────
#     all_label_names = []
#     seen_names = set()
#     for jf in json_files:
#         with open(jf) as f:
#             data = json.load(f)
#         labels = (
#             data.get("categories", {})
#                 .get("label", {})
#                 .get("labels", [])
#         )
#         for lbl in labels:
#             name = lbl["name"]
#             if name not in seen_names:
#                 seen_names.add(name)
#                 all_label_names.append(lbl)

#     categories, name_to_id = build_categories(all_label_names)

#     # ── COCO skeleton ─────────────────────────────────────────────
#     coco = {
#         "info": {
#             "description": "Combined COCO dataset converted from custom waste JSON annotations",
#             "version": "1.0",
#             "year": datetime.now().year,
#             "contributor": "",
#             "date_created": datetime.now().strftime("%Y/%m/%d"),
#         },
#         "licenses": [],
#         "categories": categories,
#         "images": [],
#         "annotations": [],
#     }

#     image_id_counter = 1
#     annotation_id_counter = 1

#     # ── pass 2: convert items ─────────────────────────────────────
#     for jf in json_files:
#         with open(jf) as f:
#             data = json.load(f)

#         # rebuild a local label_index → category_id map for this file
#         local_labels = (
#             data.get("categories", {})
#                 .get("label", {})
#                 .get("labels", [])
#         )
#         # label_id in annotations is the 0-based index into this list
#         local_index_to_cat_id = {}
#         for idx, lbl in enumerate(local_labels):
#             local_index_to_cat_id[idx] = name_to_id[lbl["name"]]

#         items = data.get("items", [])
#         print(f"  {os.path.basename(jf)}: {len(items)} item(s)")

#         for item in items:
#             item_id = item.get("id", f"item_{image_id_counter}")

#             # ── image entry ───────────────────────────────────────
#             width, height = 0, 0
#             file_name = f"{item_id}.jpg"   # best-guess filename
#             if image_dir:
#                 for ext in image_ext:
#                     candidate = os.path.join(image_dir, item_id + ext)
#                     if os.path.isfile(candidate):
#                         file_name = item_id + ext
#                         width, height = get_image_size(candidate)
#                         break

#             image_entry = {
#                 "id": image_id_counter,
#                 "file_name": file_name,
#                 "width": width,
#                 "height": height,
#                 "license": 0,
#                 "flickr_url": "",
#                 "coco_url": "",
#                 "date_captured": "",
#             }
#             coco["images"].append(image_entry)

#             # ── annotations ───────────────────────────────────────
#             for ann in item.get("annotations", []):
#                 ann_type = ann.get("type", "")
#                 points = ann.get("points", [])

#                 if ann_type != "polygon" or len(points) < 6:
#                     # skip non-polygon or degenerate shapes
#                     continue

#                 label_idx = ann.get("label_id")
#                 cat_id = local_index_to_cat_id.get(label_idx, 1)

#                 bbox = polygon_to_bbox(points)
#                 area = polygon_area(points)

#                 coco_ann = {
#                     "id": annotation_id_counter,
#                     "image_id": image_id_counter,
#                     "category_id": cat_id,
#                     "segmentation": [points],   # COCO expects [[x,y,x,y,...]]
#                     "area": area,
#                     "bbox": bbox,
#                     "iscrowd": 0,
#                     "attributes": ann.get("attributes", {}),
#                 }
#                 coco["annotations"].append(coco_ann)
#                 annotation_id_counter += 1

#             image_id_counter += 1

#     # ── write output ──────────────────────────────────────────────
#     with open(output_path, "w") as f:
#         json.dump(coco, f, indent=2)

#     print(f"\n✅ Done!")
#     print(f"   Images      : {len(coco['images'])}")
#     print(f"   Annotations : {len(coco['annotations'])}")
#     print(f"   Categories  : {len(coco['categories'])}")
#     print(f"   Output      : {output_path}")


# # ── CLI ───────────────────────────────────────────────────────────────────────

# if __name__ == "__main__":
#     parser = argparse.ArgumentParser(
#         description="Convert custom waste JSON annotations to a single COCO JSON file."
#     )
#     parser.add_argument(
#         "--input_dir", required=True,
#         help="Directory containing the input JSON annotation files."
#     )
#     parser.add_argument(
#         "--output", required=True,
#         help="Path for the output combined COCO JSON file."
#     )
#     parser.add_argument(
#         "--image_dir", default=None,
#         help="(Optional) Directory of images to auto-fill width/height. "
#              "Requires Pillow: pip install Pillow"
#     )
#     args = parser.parse_args()

#     convert(
#         input_dir=args.input_dir,
#         output_path=args.output,
#         image_dir=args.image_dir,
#     )


#!/usr/bin/env python3
"""
Stage 3 — Memory-Efficient Attribute Update
============================================
Run this AFTER inference is already done (Stage 1a + 1b completed).
Skips re-running models. Directly uses the two prediction files.

Root cause of OOM: caching 1920x1200 masks for 500+ images at once.
Fix:
  • bbox overlap as fast pre-filter  (no mask allocation needed)
  • mask IoU computed only for bbox-passing candidates  (typically 1-5 per ann)
  • annotations streamed image-by-image, never full list in RAM
  • output written in streaming JSONL-style then assembled at the end
  • no deepcopy of full base COCO

Usage:
------
  python3 testing.py \\
      --base_coco  /media/wi/ssd_hub/Ishika_works/coco_combined.json \\
      --mat_pred   /media/wi/ssd_hub/Ishika_works/pipeline_outputs/output/_predictions_material.json \\
      --col_pred   /media/wi/ssd_hub/Ishika_works/pipeline_outputs/output/_predictions_color.json \\
      --output_dir /media/wi/ssd_hub/Ishika_works/pipeline_outputs/output \\
      --iou_thresh 0.1
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import cv2
import numpy as np

try:
    from tqdm import tqdm
except ImportError:
    class tqdm:
        def __init__(self, iterable=None, **kw):
            self._it = iterable
            if kw.get("desc"): print(kw["desc"], "...")
        def __iter__(self): return iter(self._it)
        def __enter__(self): return self
        def __exit__(self, *_): pass
        def update(self, n=1): pass
        def set_postfix(self, **_): pass
        def write(self, s): print(s)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("stage3")

DEFAULT_MATERIAL = "PP"
DEFAULT_COLOUR   = "Unknown"
IOU_WEIGHT       = 0.7
CONF_WEIGHT      = 0.3

# ── geometry ──────────────────────────────────────────────────────────────────

def bbox_iou(a: List[float], b: List[float]) -> float:
    """Fast bbox IoU. Both in [x, y, w, h] format."""
    ax1, ay1 = a[0], a[1]
    ax2, ay2 = a[0] + a[2], a[1] + a[3]
    bx1, by1 = b[0], b[1]
    bx2, by2 = b[0] + b[2], b[1] + b[3]
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
    union = (ax2-ax1)*(ay2-ay1) + (bx2-bx1)*(by2-by1) - inter
    return inter / union if union > 0 else 0.0


def seg_to_mask(segmentation: List, h: int, w: int) -> np.ndarray:
    mask = np.zeros((h, w), dtype=np.uint8)
    for poly in segmentation:
        if len(poly) < 6:
            continue
        pts = np.array(poly, dtype=np.float32).reshape(-1, 2).astype(np.int32)
        cv2.fillPoly(mask, [pts], 1)
    return mask


def bbox_to_mask(bbox: List[float], h: int, w: int) -> np.ndarray:
    mask = np.zeros((h, w), dtype=np.uint8)
    x, y, bw, bh = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
    mask[max(y,0):min(y+bh,h), max(x,0):min(x+bw,w)] = 1
    return mask


def mask_iou_pair(a: np.ndarray, b: np.ndarray) -> float:
    inter = np.logical_and(a, b).sum()
    union = np.logical_or(a, b).sum()
    return float(inter) / float(union) if union > 0 else 0.0


def seg_bbox(segmentation: List) -> Optional[List[float]]:
    """Compute bbox from segmentation polygon (fast, no mask needed)."""
    all_pts = []
    for poly in segmentation:
        if len(poly) < 4:
            continue
        pts = np.array(poly, dtype=np.float32).reshape(-1, 2)
        all_pts.append(pts)
    if not all_pts:
        return None
    pts = np.vstack(all_pts)
    x1, y1 = pts[:,0].min(), pts[:,1].min()
    x2, y2 = pts[:,0].max(), pts[:,1].max()
    return [float(x1), float(y1), float(x2-x1), float(y2-y1)]


# ── prediction index  (bbox-indexed, no mask pre-caching) ────────────────────

class LightPredictionIndex:
    """
    Stores predictions indexed by image_id.
    For each prediction, only stores: bbox, segmentation, category_name, score.
    NO masks are stored — masks are computed on-demand only for candidates
    that pass the bbox pre-filter.
    """

    def __init__(self, predictions: List[Dict]):
        # image_id → list of compact prediction dicts
        self._by_image: Dict[int, List[Dict]] = defaultdict(list)
        skipped = 0
        for p in predictions:
            seg  = p.get("segmentation", [])
            bbox = p.get("bbox")

            # Derive bbox from segmentation if missing
            if not bbox and seg:
                bbox = seg_bbox(seg)

            if not bbox:
                skipped += 1
                continue

            self._by_image[p["image_id"]].append({
                "seg":   seg,
                "bbox":  bbox,
                "name":  p["category_name"],
                "score": float(p["score"]),
                "_h":    p.get("_h", 0),
                "_w":    p.get("_w", 0),
            })

        log.info("LightPredictionIndex: %d image_ids, %d preds loaded, %d skipped (no bbox)",
                 len(self._by_image), sum(len(v) for v in self._by_image.values()), skipped)

    def best_match(
        self,
        image_id: int,
        ann_seg: List,
        ann_bbox: List[float],
        img_h: int,
        img_w: int,
        iou_thresh: float,
        bbox_pre_thresh: float = 0.05,  # loose bbox filter before expensive mask IoU
    ) -> Optional[str]:
        candidates = self._by_image.get(image_id)
        if not candidates:
            return None

        # Derive annotation bbox if not given
        if not ann_bbox and ann_seg:
            ann_bbox = seg_bbox(ann_seg) or []

        if not ann_bbox:
            return None

        best_score = -1.0
        best_name: Optional[str] = None

        for pred in candidates:
            # ── Step 1: fast bbox pre-filter ─────────────────────────────
            biou = bbox_iou(ann_bbox, pred["bbox"])
            if biou < bbox_pre_thresh:
                continue

            # ── Step 2: precise mask IoU (only for bbox-passing preds) ───
            ph = pred["_h"] or img_h
            pw = pred["_w"] or img_w

            # Build annotation mask at prediction resolution
            if ann_seg:
                # Scale annotation coords to prediction image size
                sx = pw / max(img_w, 1)
                sy = ph / max(img_h, 1)
                if abs(sx - 1.0) > 0.01 or abs(sy - 1.0) > 0.01:
                    scaled_seg = []
                    for poly in ann_seg:
                        pts = np.array(poly, dtype=np.float32).reshape(-1, 2)
                        pts[:, 0] *= sx
                        pts[:, 1] *= sy
                        scaled_seg.append(pts.flatten().tolist())
                    a_mask = seg_to_mask(scaled_seg, ph, pw)
                else:
                    a_mask = seg_to_mask(ann_seg, ph, pw)
            else:
                sbbox = [ann_bbox[0] * pw / max(img_w,1),
                         ann_bbox[1] * ph / max(img_h,1),
                         ann_bbox[2] * pw / max(img_w,1),
                         ann_bbox[3] * ph / max(img_h,1)]
                a_mask = bbox_to_mask(sbbox, ph, pw)

            if a_mask.sum() == 0:
                continue

            # Build prediction mask
            if pred["seg"]:
                p_mask = seg_to_mask(pred["seg"], ph, pw)
            else:
                p_mask = bbox_to_mask(pred["bbox"], ph, pw)

            miou = mask_iou_pair(a_mask, p_mask)
            if miou < iou_thresh:
                continue

            score = IOU_WEIGHT * miou + CONF_WEIGHT * pred["score"]
            if score > best_score:
                best_score = score
                best_name  = pred["name"]

        return best_name


# ── I/O helpers ───────────────────────────────────────────────────────────────

def load_json(path: Path) -> Dict:
    log.info("Loading %s ...", path)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json_atomic(data: Dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        tmp.replace(path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


# ── streaming attribute update ────────────────────────────────────────────────

def update_attributes_streaming(
    base_coco: Dict,
    mat_index: LightPredictionIndex,
    col_index: LightPredictionIndex,
    iou_thresh: float,
    output_path: Path,
    checkpoint_every: int = 50_000,
) -> None:
    """
    Process annotations one at a time (no deepcopy of full list).
    Writes a checkpoint every N annotations so progress is never fully lost.
    """
    # Build image_id → (height, width) index
    img_size: Dict[int, Tuple[int, int]] = {}
    for img in base_coco["images"]:
        img_size[img["id"]] = (img.get("height", 1080), img.get("width", 1920))

    annotations = base_coco["annotations"]
    total = len(annotations)

    stats = {"mat_matched": 0, "col_matched": 0, "both_default": 0}

    # ── Load existing checkpoint if present ──────────────────────
    ckpt_path = output_path.with_suffix(".ckpt.json")
    done_ann_ids: set = set()
    updated_anns: List[Dict] = []

    if ckpt_path.exists():
        try:
            ckpt = load_json(ckpt_path)
            updated_anns  = ckpt["annotations"]
            done_ann_ids  = {a["id"] for a in updated_anns}
            log.info("Checkpoint loaded: %d annotations already done", len(done_ann_ids))
        except Exception as exc:
            log.warning("Could not load checkpoint: %s", exc)

    todo = [a for a in annotations if a["id"] not in done_ann_ids]
    log.info("Updating %d / %d annotations (skipping %d from checkpoint) ...",
             len(todo), total, len(done_ann_ids))

    t0 = time.perf_counter()

    with tqdm(total=len(todo), desc="Updating attributes", unit="ann") as pbar:
        for i, ann in enumerate(todo):
            image_id = ann["image_id"]
            h, w = img_size.get(image_id, (1080, 1920))

            seg  = ann.get("segmentation", [])
            bbox = ann.get("bbox", [])

            mat_cls = mat_index.best_match(image_id, seg, bbox, h, w, iou_thresh)
            col_cls = col_index.best_match(image_id, seg, bbox, h, w, iou_thresh)

            # Shallow copy annotation, only update attributes
            new_ann = dict(ann)
            attrs   = dict(ann.get("attributes") or {})
            attrs["Material"] = mat_cls if mat_cls else DEFAULT_MATERIAL
            attrs["Colour"]   = col_cls if col_cls else DEFAULT_COLOUR
            new_ann["attributes"] = attrs
            updated_anns.append(new_ann)

            if mat_cls:
                stats["mat_matched"] += 1
            if col_cls:
                stats["col_matched"] += 1
            if not mat_cls and not col_cls:
                stats["both_default"] += 1

            pbar.update(1)

            # Checkpoint
            if (i + 1) % checkpoint_every == 0:
                log.info("Checkpoint at %d annotations ...", len(updated_anns))
                save_json_atomic({"annotations": updated_anns}, ckpt_path)

    elapsed = time.perf_counter() - t0
    rate    = len(todo) / elapsed if elapsed > 0 else 0

    log.info("Attribute update complete: %.1fs  (%.0f ann/s)", elapsed, rate)
    log.info("  Material matched : %d / %d (%.1f%%)",
             stats["mat_matched"], total, 100*stats["mat_matched"]/max(total,1))
    log.info("  Colour matched   : %d / %d (%.1f%%)",
             stats["col_matched"], total, 100*stats["col_matched"]/max(total,1))
    log.info("  Both default     : %d / %d (%.1f%%)",
             stats["both_default"], total, 100*stats["both_default"]/max(total,1))

    # ── Assemble and save final COCO ──────────────────────────────
    log.info("Assembling final COCO JSON ...")
    out_coco = {
        "info":        base_coco.get("info", {}),
        "licenses":    base_coco.get("licenses", []),
        "categories":  base_coco.get("categories", []),
        "images":      base_coco.get("images", []),
        "annotations": updated_anns,
    }
    log.info("Saving → %s", output_path)
    save_json_atomic(out_coco, output_path)

    # Remove checkpoint after successful save
    if ckpt_path.exists():
        ckpt_path.unlink()
        log.info("Checkpoint removed.")


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(
        description="Stage 3: Memory-efficient attribute update using pre-generated predictions",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--base_coco",   required=True, help="Base COCO JSON (input, never modified)")
    p.add_argument("--mat_pred",    required=True, help="_predictions_material.json")
    p.add_argument("--col_pred",    required=True, help="_predictions_color.json")
    p.add_argument("--output_dir",  required=True, help="Output directory")
    p.add_argument("--output_name", default="coco_updated.json", help="Output filename")
    p.add_argument("--iou_thresh",  type=float, default=0.1,  help="Min mask IoU for match")
    p.add_argument("--bbox_pre",    type=float, default=0.05, help="Bbox pre-filter threshold")
    p.add_argument("--checkpoint_every", type=int, default=50_000,
                   help="Save checkpoint every N annotations")
    p.add_argument("--log_level",   default="INFO",
                   choices=["DEBUG","INFO","WARNING","ERROR"])
    args = p.parse_args()

    logging.getLogger().setLevel(getattr(logging, args.log_level))

    output_dir  = Path(args.output_dir)
    output_path = output_dir / args.output_name
    base_path   = Path(args.base_coco)
    mat_path    = Path(args.mat_pred)
    col_path    = Path(args.col_pred)

    # Safety check
    if output_path.resolve() == base_path.resolve():
        log.error("Output path == input path! Use a different --output_dir or --output_name.")
        sys.exit(1)

    for label, path in [("--base_coco", base_path),
                         ("--mat_pred",  mat_path),
                         ("--col_pred",  col_path)]:
        if not path.exists():
            log.error("%s not found: %s", label, path)
            sys.exit(1)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Load base COCO
    base_coco = load_json(base_path)
    log.info("Base COCO: images=%d  annotations=%d  categories=%d",
             len(base_coco.get("images", [])),
             len(base_coco.get("annotations", [])),
             len(base_coco.get("categories", [])))

    # Load predictions
    log.info("Loading material predictions ...")
    mat_preds = load_json(mat_path)["predictions"]
    log.info("Loading color predictions ...")
    col_preds = load_json(col_path)["predictions"]

    # Build indexes
    log.info("Building prediction indexes ...")
    mat_index = LightPredictionIndex(mat_preds)
    del mat_preds  # free RAM
    col_index = LightPredictionIndex(col_preds)
    del col_preds  # free RAM

    # Run update
    update_attributes_streaming(
        base_coco, mat_index, col_index,
        iou_thresh=args.iou_thresh,
        output_path=output_path,
        checkpoint_every=args.checkpoint_every,
    )

    log.info("=" * 60)
    log.info("DONE  →  %s", output_path)
    log.info("Input untouched: %s", base_path)
    log.info("=" * 60)


if __name__ == "__main__":
    main()