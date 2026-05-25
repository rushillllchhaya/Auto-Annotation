# import os
# import shutil
# from collections import defaultdict

# # =======================
# # CONFIG
# # =======================
# SRC_DIR = "cropped_by_colour"
# DST_DIR = "cropped_by_colour_flat"

# EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}

# # =======================
# # CREATE DEST DIR
# # =======================
# os.makedirs(DST_DIR, exist_ok=True)

# # =======================
# # TRACK DUPLICATES
# # =======================
# seen = set()
# duplicates = defaultdict(list)
# copied = 0

# # =======================
# # WALK & COPY
# # =======================
# for root, _, files in os.walk(SRC_DIR):
#     for fname in files:
#         ext = os.path.splitext(fname)[1].lower()
#         if ext not in EXTENSIONS:
#             continue

#         src_path = os.path.join(root, fname)
#         dst_path = os.path.join(DST_DIR, fname)

#         if fname in seen:
#             duplicates[fname].append(src_path)
#             continue

#         if not os.path.exists(dst_path):
#             shutil.copy2(src_path, dst_path)
#             seen.add(fname)
#             copied += 1
#         else:
#             duplicates[fname].append(src_path)

# # =======================
# # SUMMARY
# # =======================
# print(f"✅ Copied images : {copied}")
# print(f"⚠️ Duplicate names: {len(duplicates)}")

# if duplicates:
#     print("\nExamples of duplicates:")
#     for k in list(duplicates.keys())[:5]:
#         print(f"  {k}")
import os
import shutil
from collections import defaultdict

# ==================================================
# CONFIG (MATCHES YOUR REAL PATH)
# ==================================================
SRC_DIR = "/media/wi/ssd_hub/Avinash_work/cropped_objects"
DST_DIR = "/media/wi/ssd_hub/Avinash_work/cropped_objects_flat"

VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp"}

# ==================================================
# SETUP
# ==================================================
os.makedirs(DST_DIR, exist_ok=True)

seen = set()
duplicates = defaultdict(list)
copied = 0
skipped = 0

# ==================================================
# WALK & COPY
# ==================================================
for class_name in os.listdir(SRC_DIR):
    class_dir = os.path.join(SRC_DIR, class_name)
    if not os.path.isdir(class_dir):
        continue

    for fname in os.listdir(class_dir):
        ext = os.path.splitext(fname)[1].lower()
        if ext not in VALID_EXTS:
            continue

        src_path = os.path.join(class_dir, fname)
        dst_path = os.path.join(DST_DIR, fname)

        if fname in seen or os.path.exists(dst_path):
            duplicates[fname].append(src_path)
            skipped += 1
            continue

        shutil.copy2(src_path, dst_path)
        seen.add(fname)
        copied += 1

# ==================================================
# SUMMARY
# ==================================================
print("\n====== FLATTEN SUMMARY ======")
print(f"Source dir     : {SRC_DIR}")
print(f"Destination dir: {DST_DIR}")
print(f"Copied images  : {copied}")
print(f"Skipped dupes  : {skipped}")
print(f"Duplicate names: {len(duplicates)}")

if duplicates:
    print("\nExample duplicates:")
    for k in list(duplicates.keys())[:5]:
        print(f"  {k}")
