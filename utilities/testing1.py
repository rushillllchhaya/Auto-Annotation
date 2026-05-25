# import os
# import cv2
# import numpy as np

# # =========================================================
# # PATHS — using full labels2 (train + val) for statistics
# # =========================================================
# IMAGE_DIR   = "/home/wi/Avinash_Works/waste-masknet/waste/data/images"
# LABEL_DIRS  = [
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels2/train",
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels2/val",
# ]

# CLASS_NAMES = [
#     "Blue_HD",          # 0
#     "Red_HD",           # 1
#     "White_HD",         # 2
#     "Color_HD",         # 3
#     "Unknown",          # 4
#     "Film",             # 5
#     "Oil_Pouch",        # 6
#     "Milk_Packaging",   # 7
#     "HMLD",             # 8
#     "Clear_PP",         # 9
#     "White_PP",         # 10
#     "Black_PP",         # 11
#     "Color_PP",         # 12
#     "Red_PP",           # 13
#     "HIPS",             # 14
#     "MLP",              # 15
#     "Newspaper",        # 16
#     "Cardboard",        # 17
#     "Paper",            # 18
#     "Greyboard",        # 19
#     "Aluminium_Cans",   # 20
#     "Aluminium_Foil",   # 21
#     "Steel",            # 22
#     "PET",              # 23
#     "Glass_PP",         # 24
#     "Green_HD",         # 25
#     "Black_HD",         # 26
#     "Blue_PP",          # 27
#     "Green_PP",         # 28
# ]
# CLASS_ID_TO_NAME = {i: name for i, name in enumerate(CLASS_NAMES)}

# TARGET_CLASSES = {"Red_PP", "Blue_PP", "Green_PP", "Black_PP"}

# # =========================================================
# # BUILD IMAGE STEM → PATH LOOKUP
# # =========================================================
# print("🗂  Indexing images...")
# image_index = {}
# for f in os.listdir(IMAGE_DIR):
#     if f.lower().endswith((".jpg", ".jpeg", ".png")):
#         stem = os.path.splitext(f)[0]
#         image_index[stem] = os.path.join(IMAGE_DIR, f)
# print(f"   {len(image_index)} images indexed.")

# # =========================================================
# # COLLECT HSV STATS
# # =========================================================
# MAX_PER_CLASS = 500   # cap samples per class for speed
# stats = {cls: {"h": [], "s": [], "v": []} for cls in TARGET_CLASSES}

# for label_dir in LABEL_DIRS:
#     print(f"\n📂 Scanning: {label_dir}")
#     txt_files = sorted([f for f in os.listdir(label_dir) if f.endswith(".txt")])

#     for txt_file in txt_files:
#         # Check if all classes are saturated
#         if all(len(stats[c]["h"]) >= MAX_PER_CLASS for c in TARGET_CLASSES):
#             break

#         stem      = os.path.splitext(txt_file)[0]
#         img_path  = image_index.get(stem)
#         if img_path is None:
#             continue

#         img = cv2.imread(img_path)
#         if img is None:
#             continue

#         h, w = img.shape[:2]
#         hsv  = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

#         with open(os.path.join(label_dir, txt_file)) as f:
#             for line in f:
#                 parts = line.strip().split()
#                 if len(parts) < 5:
#                     continue
#                 try:
#                     cls_id = int(parts[0])
#                     coords = list(map(float, parts[1:]))
#                 except ValueError:
#                     continue

#                 if len(coords) < 6 or len(coords) % 2 != 0:
#                     continue

#                 cls_name = CLASS_ID_TO_NAME.get(cls_id, "")
#                 if cls_name not in TARGET_CLASSES:
#                     continue
#                 if len(stats[cls_name]["h"]) >= MAX_PER_CLASS:
#                     continue

#                 pts = np.array([
#                     [int(coords[i] * w), int(coords[i+1] * h)]
#                     for i in range(0, len(coords), 2)
#                 ], np.int32)

#                 mask = np.zeros((h, w), dtype=np.uint8)
#                 cv2.fillPoly(mask, [pts], 255)
#                 mask_bool = mask.astype(bool)
#                 if mask_bool.sum() == 0:
#                     continue

#                 h_mean = float(np.mean(hsv[:, :, 0][mask_bool]))
#                 s_mean = float(np.mean(hsv[:, :, 1][mask_bool]))
#                 v_mean = float(np.mean(hsv[:, :, 2][mask_bool]))

#                 stats[cls_name]["h"].append(h_mean)
#                 stats[cls_name]["s"].append(s_mean)
#                 stats[cls_name]["v"].append(v_mean)

# # =========================================================
# # PRINT RESULTS
# # =========================================================
# print("\n" + "=" * 65)
# print(f"{'Class':<12} {'N':>5}  {'H mean':>7} {'H min':>7} {'H max':>7}  {'S mean':>7} {'V mean':>7}")
# print("=" * 65)
# for cls_name in sorted(TARGET_CLASSES):
#     d = stats[cls_name]
#     n = len(d["h"])
#     if n == 0:
#         print(f"{cls_name:<12} {'0':>5}  (no samples)")
#         continue
#     h_arr = np.array(d["h"])
#     s_arr = np.array(d["s"])
#     v_arr = np.array(d["v"])
#     print(f"{cls_name:<12} {n:>5}  "
#           f"{h_arr.mean():>7.1f} {h_arr.min():>7.1f} {h_arr.max():>7.1f}  "
#           f"{s_arr.mean():>7.1f} {v_arr.mean():>7.1f}")

# print("\n📊 Hue percentiles (p10 / p25 / p50 / p75 / p90):")
# print(f"{'Class':<12}   {'p10':>6} {'p25':>6} {'p50':>6} {'p75':>6} {'p90':>6}")
# print("-" * 55)
# for cls_name in sorted(TARGET_CLASSES):
#     d = stats[cls_name]
#     if not d["h"]:
#         continue
#     p = np.percentile(np.array(d["h"]), [10, 25, 50, 75, 90])
#     print(f"{cls_name:<12}   {p[0]:>6.1f} {p[1]:>6.1f} {p[2]:>6.1f} {p[3]:>6.1f} {p[4]:>6.1f}")

# print("\n📊 Saturation percentiles (p10 / p25 / p50 / p75 / p90):")
# print(f"{'Class':<12}   {'p10':>6} {'p25':>6} {'p50':>6} {'p75':>6} {'p90':>6}")
# print("-" * 55)
# for cls_name in sorted(TARGET_CLASSES):
#     d = stats[cls_name]
#     if not d["s"]:
#         continue
#     p = np.percentile(np.array(d["s"]), [10, 25, 50, 75, 90])
#     print(f"{cls_name:<12}   {p[0]:>6.1f} {p[1]:>6.1f} {p[2]:>6.1f} {p[3]:>6.1f} {p[4]:>6.1f}")

# print("\n📊 Value (brightness) percentiles (p10 / p25 / p50 / p75 / p90):")
# print(f"{'Class':<12}   {'p10':>6} {'p25':>6} {'p50':>6} {'p75':>6} {'p90':>6}")
# print("-" * 55)
# for cls_name in sorted(TARGET_CLASSES):
#     d = stats[cls_name]
#     if not d["v"]:
#         continue
#     p = np.percentile(np.array(d["v"]), [10, 25, 50, 75, 90])
#     print(f"{cls_name:<12}   {p[0]:>6.1f} {p[1]:>6.1f} {p[2]:>6.1f} {p[3]:>6.1f} {p[4]:>6.1f}")

# print("\n✅ Done. Share output to set correct thresholds.")


# import os

# IMAGE_DIR   = "/home/wi/Avinash_Works/waste-masknet/waste/data/images"
# LABEL_DIRS  = [
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels2/train",
#     "/media/wi/ssd_hub/Avinash_work/dataset/labels2/val",
# ]

# CLASS_NAMES = [
#     "Blue_HD", "Red_HD", "White_HD", "Color_HD", "Unknown",
#     "Film", "Oil_Pouch", "Milk_Packaging", "HMLD", "Clear_PP",
#     "White_PP", "Black_PP", "Color_PP", "Red_PP", "HIPS",
#     "MLP", "Newspaper", "Cardboard", "Paper", "Greyboard",
#     "Aluminium_Cans", "Aluminium_Foil", "Steel", "PET", "Glass_PP",
#     "Green_HD", "Black_HD", "Blue_PP", "Green_PP",
# ]
# CLASS_ID_TO_NAME = {i: name for i, name in enumerate(CLASS_NAMES)}
# TARGET_CLASSES = {"Red_PP", "Blue_PP", "Green_PP", "Black_PP"}

# # ── 1. Show sample image stems ─────────────────────────────────────────────
# print("=== Sample IMAGE filenames (first 5) ===")
# img_files = os.listdir(IMAGE_DIR)[:5]
# for f in img_files:
#     print(f"  file : {f}")
#     print(f"  stem : {os.path.splitext(f)[0]}")
#     print()

# # ── 2. Show sample label stems ─────────────────────────────────────────────
# print("=== Sample LABEL filenames from train (first 5) ===")
# train_dir   = LABEL_DIRS[0]
# label_files = os.listdir(train_dir)[:5]
# for f in label_files:
#     print(f"  file : {f}")
#     print(f"  stem : {os.path.splitext(f)[0]}")
#     print()

# # ── 3. Try to find ANY matching label that has Red/Blue/Green/Black_PP ─────
# print("=== Scanning labels2 for Red/Blue/Green/Black_PP entries ===")
# found = {c: [] for c in TARGET_CLASSES}

# for label_dir in LABEL_DIRS:
#     for txt_file in sorted(os.listdir(label_dir)):
#         if not txt_file.endswith(".txt"):
#             continue
#         if all(len(found[c]) >= 3 for c in TARGET_CLASSES):
#             break
#         with open(os.path.join(label_dir, txt_file)) as f:
#             for line in f:
#                 parts = line.strip().split()
#                 if not parts:
#                     continue
#                 try:
#                     cls_id = int(parts[0])
#                 except ValueError:
#                     continue
#                 cls_name = CLASS_ID_TO_NAME.get(cls_id, "")
#                 if cls_name in TARGET_CLASSES and len(found[cls_name]) < 3:
#                     found[cls_name].append(txt_file)

# print()
# for cls_name, files in found.items():
#     print(f"  {cls_name}: {files if files else 'NONE FOUND'}")

# # ── 4. Check if those label stems exist in image folder ────────────────────
# print("\n=== Checking if label stems exist in IMAGE_DIR ===")
# image_stems = {os.path.splitext(f)[0] for f in os.listdir(IMAGE_DIR)}

# for cls_name, files in found.items():
#     for txt_file in files:
#         stem = os.path.splitext(txt_file)[0]
#         match = stem in image_stems
#         print(f"  [{cls_name}] stem='{stem}'  →  image found: {match}")


# import os
# import subprocess

# # One known stem that has Red/Blue/Green/Black_PP labels
# SEARCH_STEMS = [
#     "IN-UMBERGAUM-LP-24-09-2025-VU0001_20260302_152049_",
#     "IN-UMBERGAUM-LP-24-09-2025-VU0001_20260302_152324_",
#     "IN-SURAT-EV-01-03-2025-VU0001_20250425_160637_Color_Mix_HDPE_rigid",
# ]

# print("🔍 Searching filesystem for matching images...")
# print("   (searching under /home and /media — may take a moment)\n")

# for stem in SEARCH_STEMS:
#     print(f"Stem: {stem}")
#     for ext in ["jpeg", "jpg", "png"]:
#         filename = f"{stem}.{ext}"
#         try:
#             result = subprocess.run(
#                 ["find", "/home", "/media", "-name", filename, "-type", "f"],
#                 capture_output=True, text=True, timeout=30
#             )
#             if result.stdout.strip():
#                 for path in result.stdout.strip().split("\n"):
#                     print(f"  ✅ FOUND: {path}")
#             else:
#                 print(f"  ❌ Not found: {filename}")
#         except subprocess.TimeoutExpired:
#             print(f"  ⏱  Timeout searching for {filename}")
#     print()



# import json
# from collections import Counter

# ORIGINAL_COCO = "/media/wi/ssd_hub/output_v8/coco_added_cats.json"
# UPDATED_COCO = "/media/wi/ssd_hub/output_v8/coco_updated.json"
# s
# with open(ORIGINAL_COCO) as f:
#     original = json.load(f)

# with open(UPDATED_COCO) as f:
#     updated = json.load(f)

# # Build category id → name map
# id_to_name = {cat["id"]: cat["name"] for cat in updated["categories"]}

# # =========================================================
# # CHECK 1: Basic structure
# # =========================================================
# print("=== STRUCTURE CHECK ===")
# print(f"Images    — original: {len(original['images'])}  updated: {len(updated['images'])}")
# print(f"Anns      — original: {len(original['annotations'])}  updated: {len(updated['annotations'])}")
# print(f"Categories— original: {len(original['categories'])}  updated: {len(updated['categories'])}")

# # =========================================================
# # CHECK 2: How many annotations changed
# # =========================================================
# print("\n=== CHANGE CHECK ===")
# orig_cats = {ann["id"]: ann["category_id"] for ann in original["annotations"]}
# upd_cats  = {ann["id"]: ann["category_id"] for ann in updated["annotations"]}

# changed = sum(1 for aid in orig_cats if orig_cats[aid] != upd_cats.get(aid))
# unchanged = sum(1 for aid in orig_cats if orig_cats[aid] == upd_cats.get(aid))
# print(f"Annotations changed  : {changed}")
# print(f"Annotations unchanged: {unchanged}")

# # =========================================================
# # CHECK 3: Category distribution after update
# # =========================================================
# print("\n=== CATEGORY DISTRIBUTION (updated) ===")
# cat_counter = Counter(ann["category_id"] for ann in updated["annotations"])
# for cat_id, count in sorted(cat_counter.items(), key=lambda x: -x[1]):
#     print(f"  {id_to_name.get(cat_id, '???'):25s} (id={cat_id}): {count}")

# # =========================================================
# # CHECK 4: Sample — show before/after for 10 changed anns
# # =========================================================
# print("\n=== SAMPLE CHANGES (first 10) ===")
# shown = 0
# for ann in updated["annotations"]:
#     aid = ann["id"]
#     if orig_cats[aid] != ann["category_id"]:
#         before = id_to_name.get(orig_cats[aid], "???")
#         after  = id_to_name.get(ann["category_id"], "???")
#         print(f"  ann_id={aid:8d}  {before:15s} → {after}")
#         shown += 1
#         if shown >= 10:
#             break


# import json
# from collections import Counter

# ORIGINAL_COCO = "/media/wi/ssd_hub/output_v8/coco_added_cats.json"
# UPDATED_COCO  = "/media/wi/ssd_hub/output_v8/coco_updated.json"

# # =========================================================
# # CHECK 1: Basic counts (stream — no full load)
# # =========================================================
# print("=== STRUCTURE CHECK ===")

# for label, path in [("Original", ORIGINAL_COCO), ("Updated", UPDATED_COCO)]:
#     with open(path) as f:
#         data = json.load(f)
#     print(f"{label}:")
#     print(f"  Images      : {len(data['images'])}")
#     print(f"  Annotations : {len(data['annotations'])}")
#     print(f"  Categories  : {len(data['categories'])}")
#     del data

# # =========================================================
# # CHECK 2: Category distribution — load updated only
# # =========================================================
# print("\n=== CATEGORY DISTRIBUTION (updated) ===")
# with open(UPDATED_COCO) as f:
#     updated = json.load(f)

# id_to_name = {cat["id"]: cat["name"] for cat in updated["categories"]}
# cat_counter = Counter(ann["category_id"] for ann in updated["annotations"])

# for cat_id, count in sorted(cat_counter.items(), key=lambda x: -x[1]):
#     print(f"  {id_to_name.get(cat_id, '???'):25s} (id={cat_id}): {count}")

# # =========================================================
# # CHECK 3: Sample 10 annotations
# # =========================================================
# print("\n=== SAMPLE ANNOTATIONS (first 10) ===")
# for ann in updated["annotations"][:10]:
#     print(f"  ann_id={ann['id']:8d}  category={id_to_name.get(ann['category_id'], '???')}")

# del updated


#!/usr/bin/env python3
# """
# find_images.py
# ==============
# Searches the entire Avinash_work directory tree for image files
# matching any of the 25 target timestamps.

# Run this first to discover the actual location of the images,
# then update the visualizer with the correct path.

# Usage:
#   python find_images.py
# """

# import sys
# from pathlib import Path

# SEARCH_ROOT = Path("/media/wi/ssd_hub/Avinash_work")

# FIXED_PREFIX = "IN-SURAT-EV-01-03-2025-VU0001_20250310_"

# TARGET_TIMESTAMPS = {
#     "121621", "121625", "121628", "121630", "121631", "121632",
#     "121638", "121642", "121643", "121647", "121651", "121654",
#     "121655", "121658", "121704", "121708", "121715", "121719",
#     "121721", "121725", "121732", "121742", "121748", "121752",
#     "121753",
# }

# IMAGE_EXTS = {".jpg", ".jpeg", ".png"}

# def extract_timestamp(stem: str) -> str | None:
#     if FIXED_PREFIX not in stem:
#         return None
#     after = stem[stem.index(FIXED_PREFIX) + len(FIXED_PREFIX):]
#     ts = ""
#     for ch in after:
#         if ch.isdigit():
#             ts += ch
#         elif ts:
#             break
#     return ts if ts else None

# print(f"Searching under: {SEARCH_ROOT}")
# print(f"Looking for {len(TARGET_TIMESTAMPS)} timestamps...\n")

# found: dict[str, list[Path]] = {}
# scanned = 0

# for entry in SEARCH_ROOT.rglob("*"):
#     if not entry.is_file():
#         continue
#     if entry.suffix.lower() not in IMAGE_EXTS:
#         continue
#     scanned += 1
#     ts = extract_timestamp(entry.stem)
#     if ts and ts in TARGET_TIMESTAMPS:
#         found.setdefault(ts, []).append(entry)

# print(f"Files scanned : {scanned}")
# print(f"Timestamps found : {len(found)} / {len(TARGET_TIMESTAMPS)}\n")

# if found:
#     print("FOUND:")
#     # Show unique directories
#     dirs_seen = set()
#     for ts in sorted(found):
#         for p in found[ts]:
#             print(f"  [{ts}]  {p}")
#             dirs_seen.add(str(p.parent))
#     print(f"\nUnique directories containing these images:")
#     for d in sorted(dirs_seen):
#         print(f"  {d}")
# else:
#     print("NO IMAGES FOUND anywhere under", SEARCH_ROOT)
#     print("These images may be on a different drive or not yet copied.")

# missing = TARGET_TIMESTAMPS - set(found.keys())
# if missing:
#     print(f"\nStill missing ({len(missing)}):")
#     for ts in sorted(missing):
#         print(f"  {ts}")



# import shutil
# from pathlib import Path
# from tqdm import tqdm

# # ==========================================================
# # INPUT FOLDERS
# # ==========================================================
# BASE_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/merged_reclassification_labels")
# NEW_DIR  = Path("/media/wi/ssd_hub/Avinash_work/yolo_labels2_remapped_remaining")

# # ==========================================================
# # OUTPUT FOLDER
# # ==========================================================
# OUTPUT_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/final_merged_labels")

# # ==========================================================
# # CREATE OUTPUT
# # ==========================================================
# OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# # ==========================================================
# # LOAD FILES
# # ==========================================================
# base_files = {
#     f.name: f for f in BASE_DIR.glob("*.txt")
#     if f.is_file()
# }

# new_files = {
#     f.name: f for f in NEW_DIR.glob("*.txt")
#     if f.is_file()
# }

# # ==========================================================
# # MERGE PRIORITY
# # NEW_DIR overrides duplicates in BASE_DIR
# # ==========================================================
# print("📌 Copying priority labels from remapped_remaining...")

# for name, src in tqdm(new_files.items()):
#     shutil.copy2(src, OUTPUT_DIR / name)

# print("📌 Copying remaining labels from merged_reclassification_labels...")

# copied = 0
# skipped = 0

# for name, src in tqdm(base_files.items()):
#     dst = OUTPUT_DIR / name

#     if name in new_files:
#         skipped += 1
#         continue

#     shutil.copy2(src, dst)
#     copied += 1

# # ==========================================================
# # SUMMARY
# # ==========================================================
# total = len(list(OUTPUT_DIR.glob("*.txt")))

# print("\n================ DONE ================")
# print(f"Priority labels copied      : {len(new_files)}")
# print(f"Base labels copied          : {copied}")
# print(f"Duplicates removed         : {skipped}")
# print(f"Final merged labels        : {total}")
# print(f"Saved to                   : {OUTPUT_DIR}")



# import shutil
# from pathlib import Path
# from tqdm import tqdm

# # ==========================================================
# # INPUT FOLDERS
# # ==========================================================
# TRAIN_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/labels/train")
# VAL_DIR   = Path("/media/wi/ssd_hub/Avinash_work/dataset/labels/val")

# FINAL_DIR = Path("/media/wi/ssd_hub/Avinash_work/dataset/final_merged_labels")

# # ==========================================================
# # OUTPUT FOLDERS
# # ==========================================================
# OUT_BASE  = Path("/media/wi/ssd_hub/Avinash_work/dataset/updated_labels")
# OUT_TRAIN = OUT_BASE / "train"
# OUT_VAL   = OUT_BASE / "val"

# OUT_TRAIN.mkdir(parents=True, exist_ok=True)
# OUT_VAL.mkdir(parents=True, exist_ok=True)

# # ==========================================================
# # LOAD FINAL LABELS
# # ==========================================================
# final_files = {
#     f.name: f for f in FINAL_DIR.glob("*.txt")
#     if f.is_file()
# }

# # ==========================================================
# # MERGE TRAIN
# # ==========================================================
# print("📌 Processing TRAIN labels...")

# train_total = 0
# train_replaced = 0
# train_original = 0

# for f in tqdm(list(TRAIN_DIR.glob("*.txt"))):
#     train_total += 1
#     dst = OUT_TRAIN / f.name

#     if f.name in final_files:
#         shutil.copy2(final_files[f.name], dst)
#         train_replaced += 1
#     else:
#         shutil.copy2(f, dst)
#         train_original += 1

# # ==========================================================
# # MERGE VAL
# # ==========================================================
# print("📌 Processing VAL labels...")

# val_total = 0
# val_replaced = 0
# val_original = 0

# for f in tqdm(list(VAL_DIR.glob("*.txt"))):
#     val_total += 1
#     dst = OUT_VAL / f.name

#     if f.name in final_files:
#         shutil.copy2(final_files[f.name], dst)
#         val_replaced += 1
#     else:
#         shutil.copy2(f, dst)
#         val_original += 1

# # ==========================================================
# # SUMMARY
# # ==========================================================
# print("\n================ MERGE COMPLETE ================\n")

# print("TRAIN")
# print(f"Total labels          : {train_total}")
# print(f"Replaced by final     : {train_replaced}")
# print(f"Kept original         : {train_original}")

# print("\nVAL")
# print(f"Total labels          : {val_total}")
# print(f"Replaced by final     : {val_replaced}")
# print(f"Kept original         : {val_original}")

# print("\nOutput saved to:")
# print(OUT_BASE)

# print("\n================================================")



# """
# Sanity-check the combined COCO JSON file.

# Usage:
#     python3 testing1.py --coco /media/wi/ssd_hub/Ishika_works/coco_combined.json
# """

# import json
# import argparse
# from collections import Counter, defaultdict


# def verify(coco_path):
#     print(f"Loading {coco_path} ...")
#     with open(coco_path) as f:
#         coco = json.load(f)

#     images      = coco.get("images", [])
#     annotations = coco.get("annotations", [])
#     categories  = coco.get("categories", [])

#     cat_ids   = {c["id"] for c in categories}
#     image_ids = {img["id"] for img in images}

#     print(f"\n── Counts ───────────────────────────────")
#     print(f"  Images      : {len(images)}")
#     print(f"  Annotations : {len(annotations)}")
#     print(f"  Categories  : {len(categories)}")

#     # ── duplicate image IDs ───────────────────────────────────────
#     img_id_counts = Counter(img["id"] for img in images)
#     dup_img_ids = [id_ for id_, cnt in img_id_counts.items() if cnt > 1]
#     print(f"\n── Duplicate image IDs : {len(dup_img_ids)}", "✅" if not dup_img_ids else f"❌ {dup_img_ids[:5]}")

#     # ── duplicate annotation IDs ──────────────────────────────────
#     ann_id_counts = Counter(a["id"] for a in annotations)
#     dup_ann_ids = [id_ for id_, cnt in ann_id_counts.items() if cnt > 1]
#     print(f"── Duplicate ann IDs   : {len(dup_ann_ids)}", "✅" if not dup_ann_ids else f"❌ {dup_ann_ids[:5]}")

#     # ── orphan annotations (image_id not in images) ───────────────
#     orphan_anns = [a["id"] for a in annotations if a["image_id"] not in image_ids]
#     print(f"── Orphan annotations  : {len(orphan_anns)}", "✅" if not orphan_anns else f"❌ sample: {orphan_anns[:5]}")

#     # ── invalid category_id ───────────────────────────────────────
#     bad_cat = [a["id"] for a in annotations if a["category_id"] not in cat_ids]
#     print(f"── Invalid category_id : {len(bad_cat)}", "✅" if not bad_cat else f"❌ sample: {bad_cat[:5]}")

#     # ── annotations with empty/degenerate segmentation ───────────
#     bad_seg = [a["id"] for a in annotations if not a.get("segmentation") or len(a["segmentation"][0]) < 6]
#     print(f"── Degenerate segs     : {len(bad_seg)}", "✅" if not bad_seg else f"⚠️  sample: {bad_seg[:5]}")

#     # ── annotations with zero area ────────────────────────────────
#     zero_area = [a["id"] for a in annotations if a.get("area", -1) == 0]
#     print(f"── Zero-area anns      : {len(zero_area)}", "✅" if not zero_area else f"⚠️  {len(zero_area)} found")

#     # ── images with no annotations ────────────────────────────────
#     img_ids_with_ann = {a["image_id"] for a in annotations}
#     unannotated = [img["id"] for img in images if img["id"] not in img_ids_with_ann]
#     print(f"── Images w/o anns     : {len(unannotated)}", "✅" if not unannotated else f"⚠️  {len(unannotated)} images have no annotations")

#     # ── annotation count per category ────────────────────────────
#     print(f"\n── Annotations per category ─────────────────────────────")
#     cat_id_to_name = {c["id"]: c["name"] for c in categories}
#     ann_per_cat = Counter(a["category_id"] for a in annotations)
#     for cat_id, count in sorted(ann_per_cat.items(), key=lambda x: -x[1]):
#         name = cat_id_to_name.get(cat_id, "???")
#         bar = "█" * min(50, count // max(1, max(ann_per_cat.values()) // 50))
#         print(f"  [{cat_id:>3}] {name:<50s} {count:>8,}  {bar}")

#     # ── categories with zero annotations ─────────────────────────
#     zero_ann_cats = [cat_id_to_name[c["id"]] for c in categories if c["id"] not in ann_per_cat]
#     if zero_ann_cats:
#         print(f"\n⚠️  Categories with 0 annotations: {zero_ann_cats}")

#     print("\n── Done ─────────────────────────────────")


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser()
#     parser.add_argument("--coco", required=True, help="Path to combined COCO JSON file")
#     args = parser.parse_args()
#     verify(args.coco)

# {"stem_index_size": 31508, "image_dir": "/media/wi/ssd_hub/Avinash_work/dataset/images/val", "sample_coco_filenames": ["IN-SURAT-EV-01-03-2025-VU0001_20250425_160500_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160501_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160502_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160503_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160504_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160505_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160506_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160507_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160508_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160509_Color_Mix_HDPE_rigid.jpg"], "sample_stem_index_keys": ["in-umbergaum-lp-24-09-2025-vu0003_20260221_113422_", "in-surat-ev-01-03-2025-vu0001_20250603_124955_mix_rigid", "in-umbergaum-lp-24-09-2025-vu0002_20260127_160757_", "in-umbergaum-lp-24-09-2025-vu0001_20260307_112817_", "in-surat-ev-01-03-2025-vu0001_20250716_121843_mix_rigid", "in-umbergaum-lp-24-09-2025-vu0002_20260307_123605_", "in-umbergaum-lp-24-09-2025-vu0001_20260306_134618_", "in-umbergaum-lp-24-09-2025-vu0002_20260228_150205_", "in-umbergaum-lp-24-09-2025-vu0002_20260312_163019_", "in-umbergaum-lp-24-09-2025-vu0003_20260127_150006_"], "resolved_sample": [{"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160500_Color_Mix_HDPE_rigid.jpg", "resolved": null, "exists": false}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160501_Color_Mix_HDPE_rigid.jpg", "resolved": null, "exists": false}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160502_Color_Mix_HDPE_rigid.jpg", "resolved": null, "exists": false}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160503_Color_Mix_HDPE_rigid.jpg", "resolved": null, "exists": false}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160504_Color_Mix_HDPE_rigid.jpg", "resolved": null, "exists": false}]}
# {"stem_index_size": 126031, "image_dir": "/media/wi/ssd_hub/Avinash_work/dataset/images/train", "sample_coco_filenames": ["IN-SURAT-EV-01-03-2025-VU0001_20250425_160500_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160501_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160502_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160503_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160504_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160505_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160506_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160507_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160508_Color_Mix_HDPE_rigid.jpg", "IN-SURAT-EV-01-03-2025-VU0001_20250425_160509_Color_Mix_HDPE_rigid.jpg"], "sample_stem_index_keys": ["in-umbergaum-lp-24-09-2025-vu0001_20260127_104038_", "in-umbergaum-lp-24-09-2025-vu0003_20260220_194851_", "in-umbergaum-lp-24-09-2025-vu0002_20260306_115908_", "in-umbergaum-lp-24-09-2025-vu0001_20260306_163137_", "in-umbergaum-lp-24-09-2025-vu0001_20260309_164750_", "in-umbergaum-lp-24-09-2025-vu0002_20260309_165243_", "in-umbergaum-lp-24-09-2025-vu0002_20260306_162856_", "in-surat-ev-01-03-2025-vu0001_20250528_160107_", "in-umbergaum-lp-24-09-2025-vu0001_20260109_162157_", "in-umbergaum-lp-24-09-2025-vu0001_20260307_111347_"], "resolved_sample": [{"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160500_Color_Mix_HDPE_rigid.jpg", "resolved": "/media/wi/ssd_hub/Avinash_work/dataset/images/train/IN-SURAT-EV-01-03-2025-VU0001_20250425_160500_Color_Mix_HDPE_rigid.jpeg", "exists": true}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160501_Color_Mix_HDPE_rigid.jpg", "resolved": "/media/wi/ssd_hub/Avinash_work/dataset/images/train/IN-SURAT-EV-01-03-2025-VU0001_20250425_160501_Color_Mix_HDPE_rigid.jpeg", "exists": true}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160502_Color_Mix_HDPE_rigid.jpg", "resolved": "/media/wi/ssd_hub/Avinash_work/dataset/images/train/IN-SURAT-EV-01-03-2025-VU0001_20250425_160502_Color_Mix_HDPE_rigid.jpeg", "exists": true}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160503_Color_Mix_HDPE_rigid.jpg", "resolved": "/media/wi/ssd_hub/Avinash_work/dataset/images/train/IN-SURAT-EV-01-03-2025-VU0001_20250425_160503_Color_Mix_HDPE_rigid.jpeg", "exists": true}, {"coco_file_name": "IN-SURAT-EV-01-03-2025-VU0001_20250425_160504_Color_Mix_HDPE_rigid.jpg", "resolved": "/media/wi/ssd_hub/Avinash_work/dataset/images/train/IN-SURAT-EV-01-03-2025-VU0001_20250425_160504_Color_Mix_HDPE_rigid.jpeg", "exists": true}]}



#!/usr/bin/env python3
"""
Human-in-the-Loop Review Server  (stdlib edition — zero Flask)
==============================================================
Drop-in replacement for review_server.py using only Python stdlib + Pillow.

No pip installs beyond:  pip install pillow

Usage
-----
  python testing1.py \\
      --coco       /media/wi/ssd_hub/Ishika_works/pipeline_outputs/output/coco_updated.json \\
      --images     /media/wi/ssd_hub/Avinash_work/downloaded_images_v10 \\
      --output_dir /media/wi/ssd_hub/Ishika_works/pipeline_outputs/output/review_output \\
      --batch_size 1000 \\
      --port       5000

Then open http://localhost:5000

What changed vs the Flask version
----------------------------------
  • Flask + flask-cors removed entirely
  • http.server.ThreadingHTTPServer replaces Werkzeug
  • @app.route → manual path dispatch in do_GET / do_POST
  • jsonify()  → self.send_json()
  • send_file() → self.send_bytes() / self.serve_image()
  • request.get_json() → rfile.read + json.loads
  • CORS handled with a single Access-Control-Allow-Origin header
  • All image / annotation / correction logic is identical to the original
"""

from __future__ import annotations

import argparse
import io
import json
import logging
import os
import re
import shutil
import time
import urllib.parse
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List, Optional

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("review_server")

# ── Global state ───────────────────────────────────────────────────────────────
COCO: Dict = {}
IMAGE_DIR: Path = Path(".")
OUTPUT_DIR: Path = Path(".")
BATCH_SIZE: int = 1000
CORRECTIONS_FILE: Path = Path("corrections.json")
PROGRESS_FILE: Path    = Path("review_progress.json")

ANN_BY_IMAGE: Dict[int, List[Dict]] = defaultdict(list)
IMAGE_BY_ID:  Dict[int, Dict]       = {}
BATCHES:      List[List[int]]       = []
ATTR_CLASSES: Dict[str, List[str]]  = {}

IMG_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}
MIME_MAP = {
    ".jpg":  "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png":  "image/png",
    ".webp": "image/webp",
    ".bmp":  "image/bmp",
    ".tiff": "image/tiff",
    ".tif":  "image/tiff",
}
STEM_INDEX: Dict[str, Path] = {}


# ── Image discovery ────────────────────────────────────────────────────────────

def build_stem_index(root: Path) -> None:
    global STEM_INDEX
    STEM_INDEX = {}
    count = 0
    for p in root.rglob("*"):
        if p.suffix.lower() in IMG_EXTENSIONS:
            key = p.stem.lower()
            if key not in STEM_INDEX:
                STEM_INDEX[key] = p
            count += 1
    log.info("Stem index built: %d image files indexed from %s", count, root)


def find_image_path(file_name: str) -> Optional[Path]:
    """Try multiple strategies to locate a COCO image file on disk."""
    p_fname = Path(file_name)
    stem    = p_fname.stem.lower()

    # Strategy 1: exact stem match in index
    if stem in STEM_INDEX:
        return STEM_INDEX[stem]

    # Strategy 2: stem with trailing underscores stripped
    stripped = stem.rstrip("_")
    if stripped != stem and stripped in STEM_INDEX:
        return STEM_INDEX[stripped]

    # Strategy 3: try the path as-is relative to IMAGE_DIR (e.g. "val/foo.jpg")
    direct = IMAGE_DIR / file_name
    if direct.exists():
        return direct

    # Strategy 4: just the basename relative to IMAGE_DIR (e.g. "foo.jpg")
    by_name = IMAGE_DIR / p_fname.name
    if by_name.exists():
        return by_name

    # Strategy 5: stem exists on disk with any image extension
    for ext in IMG_EXTENSIONS:
        candidate = IMAGE_DIR / (p_fname.stem + ext)
        if candidate.exists():
            return candidate

    # Strategy 6: fuzzy prefix match in stem index (last resort)
    for key, path in STEM_INDEX.items():
        if key.startswith(stem) or stem.startswith(key):
            log.debug("Fuzzy match '%s' → '%s'", stem, key)
            return path

    log.warning("Image not found for file_name='%s' (stem='%s'). "
                "Check /api/debug/stem to see index vs COCO filenames.",
                file_name, stem)
    return None


# ── Corrections / progress ─────────────────────────────────────────────────────

def load_corrections() -> Dict[int, Dict]:
    if not CORRECTIONS_FILE.exists():
        return {}
    try:
        with open(CORRECTIONS_FILE) as f:
            return {int(k): v for k, v in json.load(f).items()}
    except Exception as exc:
        log.warning("Could not load corrections: %s", exc)
        return {}


def save_corrections(corrections: Dict[int, Dict]) -> None:
    tmp = CORRECTIONS_FILE.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump({str(k): v for k, v in corrections.items()}, f, indent=2)
    tmp.replace(CORRECTIONS_FILE)


def load_progress() -> Dict:
    if not PROGRESS_FILE.exists():
        return {"approved_batches": [], "total_corrections": 0}
    with open(PROGRESS_FILE) as f:
        return json.load(f)


def save_progress(progress: Dict) -> None:
    tmp = PROGRESS_FILE.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(progress, f, indent=2)
    tmp.replace(PROGRESS_FILE)


def patch_coco(corrections: Dict[int, Dict], coco_path: Path) -> None:
    log.info("Patching COCO file with %d corrections …", len(corrections))
    with open(coco_path) as f:
        coco = json.load(f)
    patched = 0
    for ann in coco["annotations"]:
        if ann["id"] in corrections:
            ann.setdefault("attributes", {})
            ann["attributes"]["Material"] = corrections[ann["id"]]["Material"]
            ann["attributes"]["Colour"]   = corrections[ann["id"]]["Colour"]
            patched += 1
    tmp = coco_path.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump(coco, f, ensure_ascii=False, indent=2)
    tmp.replace(coco_path)
    log.info("COCO patched: %d annotations updated", patched)


# ── Index builder ──────────────────────────────────────────────────────────────

def build_indexes(coco: Dict) -> None:
    global ANN_BY_IMAGE, IMAGE_BY_ID, BATCHES, ATTR_CLASSES

    for img in coco.get("images", []):
        IMAGE_BY_ID[img["id"]] = img
    for ann in coco.get("annotations", []):
        ANN_BY_IMAGE[ann["image_id"]].append(ann)

    attr_sets: Dict[str, set] = {}
    for ann in coco.get("annotations", []):
        attrs = ann.get("attributes") or {}
        for key, val in attrs.items():
            if isinstance(val, str) and val.strip():
                attr_sets.setdefault(key, set()).add(val.strip())

    def _sort_class_list(values: set) -> List[str]:
        tail = {v for v in values if v.lower() in ("unknown", "other", "n/a", "none")}
        body = sorted(values - tail)
        return body + sorted(tail)

    ATTR_CLASSES = {k: _sort_class_list(v) for k, v in attr_sets.items()}

    if ATTR_CLASSES:
        for k, v in ATTR_CLASSES.items():
            log.info("  Attribute '%s': %d unique values — %s", k, len(v), v[:8])
    else:
        log.warning("No annotation attributes found — dropdowns will be empty.")

    annotated_ids = sorted(iid for iid in IMAGE_BY_ID if ANN_BY_IMAGE.get(iid))
    BATCHES = [annotated_ids[i: i + BATCH_SIZE]
               for i in range(0, len(annotated_ids), BATCH_SIZE)]
    log.info("Index built: %d images with annotations, %d batches of %d",
             len(annotated_ids), len(BATCHES), BATCH_SIZE)


# ── Business logic (same as Flask version) ─────────────────────────────────────

def api_info_data() -> Dict:
    progress    = load_progress()
    corrections = load_corrections()
    return {
        "total_images":      len(IMAGE_BY_ID),
        "total_annotations": sum(len(v) for v in ANN_BY_IMAGE.values()),
        "total_batches":     len(BATCHES),
        "batch_size":        BATCH_SIZE,
        "approved_batches":  sorted(set(progress.get("approved_batches", []))),
        "total_corrections": len(corrections),
        "categories":        COCO.get("categories", []),
        "attr_classes":      ATTR_CLASSES,
    }


def api_batch_data(batch_idx: int) -> Optional[Dict]:
    if batch_idx < 0 or batch_idx >= len(BATCHES):
        return None
    corrections = load_corrections()
    items = []
    for image_id in BATCHES[batch_idx]:
        img_entry = IMAGE_BY_ID.get(image_id)
        if not img_entry:
            continue
        anns = ANN_BY_IMAGE.get(image_id, [])
        if not anns:
            continue
        ann_list = []
        for ann in anns:
            attrs    = ann.get("attributes") or {}
            override = corrections.get(ann["id"], {})
            ann_list.append({
                "id":           ann["id"],
                "category_id":  ann["category_id"],
                "bbox":         ann.get("bbox", []),
                "segmentation": ann.get("segmentation", []),
                "material":     override.get("Material", attrs.get("Material", "PP")),
                "colour":       override.get("Colour",   attrs.get("Colour",   "Unknown")),
                "corrected":    ann["id"] in corrections,
            })
        items.append({
            "image_id":    image_id,
            "file_name":   img_entry["file_name"],
            "width":       img_entry.get("width",  1920),
            "height":      img_entry.get("height", 1200),
            "annotations": ann_list,
        })
    progress = load_progress()
    approved = set(progress.get("approved_batches", []))
    return {
        "batch_idx":     batch_idx,
        "total_batches": len(BATCHES),
        "approved":      batch_idx in approved,
        "items":         items,
    }


def api_save_corrections(data: Dict) -> Dict:
    existing    = load_corrections()
    batch_idx   = data.get("batch_idx", -1)
    new_entries = data.get("corrections", [])
    ts = time.strftime("%Y-%m-%dT%H:%M:%S")
    for entry in new_entries:
        ann_id = int(entry["ann_id"])
        existing[ann_id] = {
            "Material":  entry["Material"],
            "Colour":    entry["Colour"],
            "batch_idx": batch_idx,
            "timestamp": ts,
        }
    save_corrections(existing)
    log.info("Saved %d corrections for batch %d", len(new_entries), batch_idx)
    return {"saved": len(new_entries), "total_corrections": len(existing)}


def api_approve(batch_idx: int) -> Dict:
    if batch_idx < 0 or batch_idx >= len(BATCHES):
        return {"error": "Invalid batch index"}
    progress = load_progress()
    approved = set(progress.get("approved_batches", []))
    if batch_idx in approved:
        return {"status": "already_approved", "batch_idx": batch_idx}
    corrections = load_corrections()
    coco_path   = OUTPUT_DIR / "coco_updated.json"
    try:
        patch_coco(corrections, coco_path)
    except Exception as exc:
        log.error("COCO patch failed: %s", exc)
        return {"error": str(exc)}
    approved.add(batch_idx)
    progress["approved_batches"]  = sorted(approved)
    progress["total_corrections"] = len(corrections)
    progress["last_approved_at"]  = time.strftime("%Y-%m-%dT%H:%M:%S")
    save_progress(progress)
    log.info("Batch %d approved. Total: %d/%d", batch_idx, len(approved), len(BATCHES))
    return {
        "status":            "approved",
        "batch_idx":         batch_idx,
        "total_approved":    len(approved),
        "total_batches":     len(BATCHES),
        "total_corrections": len(corrections),
    }


def api_unapprove(batch_idx: int) -> Dict:
    progress = load_progress()
    approved = set(progress.get("approved_batches", []))
    approved.discard(batch_idx)
    progress["approved_batches"] = sorted(approved)
    save_progress(progress)
    return {"status": "unapproved", "batch_idx": batch_idx}


def api_debug_image(image_id: int) -> Dict:
    img_entry = IMAGE_BY_ID.get(image_id)
    if not img_entry:
        return {"error": "image_id not in COCO"}
    img_path = find_image_path(img_entry["file_name"])
    return {
        "image_id":      image_id,
        "coco_filename": img_entry["file_name"],
        "resolved_path": str(img_path) if img_path else None,
        "file_exists":   img_path.exists() if img_path else False,
        "file_size_kb":  round(img_path.stat().st_size / 1024, 1)
                         if img_path and img_path.exists() else None,
    }


def serve_image_bytes(image_id: int):
    """Return (bytes, mime_type) for image_id, or (None, None) if not found."""
    img_entry = IMAGE_BY_ID.get(image_id)
    if not img_entry:
        log.warning("serve_image: image_id=%d not in IMAGE_BY_ID", image_id)
        return None, None

    img_path = find_image_path(img_entry["file_name"])
    if not img_path:
        return None, None

    ext  = img_path.suffix.lower()
    mime = MIME_MAP.get(ext, "image/jpeg")

    # ── Fast path: serve raw bytes for JPEG / WEBP (no Pillow needed) ────────
    if ext in (".jpg", ".jpeg", ".webp"):
        try:
            data = img_path.read_bytes()
            log.debug("Served image_id=%d raw from %s (%d KB)",
                      image_id, img_path.name, len(data) // 1024)
            return data, mime
        except Exception as exc:
            log.warning("Raw read failed for %s: %s", img_path, exc)

    # ── Pillow path: PNG / BMP / TIFF, or raw-read failed ────────────────────
    try:
        from PIL import Image as PILImage
        with PILImage.open(str(img_path)) as pil_img:
            max_w = 1920
            if pil_img.width > max_w:
                ratio   = max_w / pil_img.width
                new_h   = int(pil_img.height * ratio)
                pil_img = pil_img.resize((max_w, new_h), PILImage.LANCZOS)
            if pil_img.mode not in ("RGB", "L"):
                pil_img = pil_img.convert("RGB")
            buf = io.BytesIO()
            pil_img.save(buf, format="JPEG", quality=85)
            return buf.getvalue(), "image/jpeg"
    except Exception as exc:
        log.error("Pillow failed for image_id=%d (%s): %s", image_id, img_path, exc)
        # Last-resort: raw bytes even if Pillow couldn't open it
        try:
            return img_path.read_bytes(), mime
        except Exception as exc2:
            log.error("Raw fallback also failed: %s", exc2)
            return None, None


# ── HTTP handler ───────────────────────────────────────────────────────────────

class ReviewHandler(BaseHTTPRequestHandler):

    # ── logging ──────────────────────────────────────────────────────────────
    def log_message(self, fmt, *args):
        pass  # silence per-request noise; startup messages use `log`

    # ── shared response helpers ───────────────────────────────────────────────
    def _cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def send_json(self, obj: object, status: int = 200) -> None:
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, html: str) -> None:
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_bytes(self, body: bytes, mime: str,
                   cache_seconds: int = 0) -> None:
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        if cache_seconds:
            self.send_header("Cache-Control", f"max-age={cache_seconds}")
        self._cors_headers()
        self.end_headers()
        self.wfile.write(body)
        self.wfile.flush()

    def send_error_json(self, msg: str, status: int = 400) -> None:
        self.send_json({"error": msg}, status)

    def _read_json_body(self) -> Optional[Dict]:
        length = int(self.headers.get("Content-Length", 0))
        if not length:
            return None
        try:
            return json.loads(self.rfile.read(length))
        except Exception:
            return None

    # ── OPTIONS (pre-flight CORS) ─────────────────────────────────────────────
    def do_OPTIONS(self):
        self.send_response(204)
        self._cors_headers()
        self.end_headers()

    # ── GET ───────────────────────────────────────────────────────────────────
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path

        # ── /api/info ──────────────────────────────────────────────────────
        if path == "/api/info":
            return self.send_json(api_info_data())

        # ── /api/batch/<idx> ───────────────────────────────────────────────
        m = re.fullmatch(r"/api/batch/(\d+)", path)
        if m:
            data = api_batch_data(int(m.group(1)))
            if data is None:
                return self.send_error_json("Invalid batch index", 404)
            return self.send_json(data)

        # ── /api/image/<id> ────────────────────────────────────────────────
        m = re.fullmatch(r"/api/image/(\d+)", path)
        if m:
            image_id = int(m.group(1))
            data, mime = serve_image_bytes(image_id)
            if data is None:
                return self.send_error_json("Image not found", 404)
            return self.send_bytes(data, mime, cache_seconds=3600)

        # ── /api/debug/<id> ────────────────────────────────────────────────
        m = re.fullmatch(r"/api/debug/(\d+)", path)
        if m:
            result = api_debug_image(int(m.group(1)))
            status = 404 if "error" in result else 200
            return self.send_json(result, status)

        # ── /api/debug/stem  (diagnose filename mismatches) ────────────────
        if path == "/api/debug/stem":
            sample_coco = [
                img["file_name"]
                for img in list(IMAGE_BY_ID.values())[:10]
            ]
            sample_index = list(STEM_INDEX.keys())[:10]
            # also show resolved paths for first 5 COCO entries
            resolved = []
            for fn in sample_coco[:5]:
                p = find_image_path(fn)
                resolved.append({
                    "coco_file_name": fn,
                    "resolved": str(p) if p else None,
                    "exists": p.exists() if p else False,
                })
            return self.send_json({
                "stem_index_size": len(STEM_INDEX),
                "image_dir": str(IMAGE_DIR),
                "sample_coco_filenames": sample_coco,
                "sample_stem_index_keys": sample_index,
                "resolved_sample": resolved,
            })

        # ── /api/export ────────────────────────────────────────────────────
        if path == "/api/export":
            if not CORRECTIONS_FILE.exists():
                return self.send_error_json("No corrections yet", 404)
            body = CORRECTIONS_FILE.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header(
                "Content-Disposition",
                'attachment; filename="corrections.json"'
            )
            self._cors_headers()
            self.end_headers()
            self.wfile.write(body)
            return

        # ── frontend (catch-all) ───────────────────────────────────────────
        return self.send_html(FRONTEND_HTML)

    # ── POST ──────────────────────────────────────────────────────────────────
    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path

        # ── /api/corrections ───────────────────────────────────────────────
        if path == "/api/corrections":
            data = self._read_json_body()
            if not data:
                return self.send_error_json("No data")
            return self.send_json(api_save_corrections(data))

        # ── /api/approve/<idx> ─────────────────────────────────────────────
        m = re.fullmatch(r"/api/approve/(\d+)", path)
        if m:
            result = api_approve(int(m.group(1)))
            status = 500 if "error" in result and result.get("error") not in ("",) else 200
            # refine: real errors get 500, invalid index gets 404
            if "error" in result:
                status = 404 if "Invalid" in result["error"] else 500
            return self.send_json(result, status)

        # ── /api/unapprove/<idx> ───────────────────────────────────────────
        m = re.fullmatch(r"/api/unapprove/(\d+)", path)
        if m:
            return self.send_json(api_unapprove(int(m.group(1))))

        self.send_error_json("Not found", 404)


# ══════════════════════════════════════════════════════════════════════════════
# Embedded frontend  (identical to original Flask version)
# ══════════════════════════════════════════════════════════════════════════════

# FRONTEND_HTML = r"""<!DOCTYPE html>
# <html lang="en">
# <head>
# <meta charset="UTF-8"/>
# <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
# <title>Waste Dataset Review</title>
# <style>
# /* Offline-safe: no Google Fonts fetch */
# :root {
#   --bg:       #0d0f12;
#   --surface:  #141820;
#   --surface2: #1c2330;
#   --border:   #252d3d;
#   --accent:   #00e5a0;
#   --accent2:  #0091ff;
#   --warn:     #ffb800;
#   --danger:   #ff4757;
#   --text:     #e8edf5;
#   --muted:    #5a6a82;
#   --mono:     'Cascadia Code', 'Fira Mono', 'Consolas', 'Liberation Mono', monospace;
#   --sans:     'Segoe UI', 'Inter', system-ui, sans-serif;
# }

# * { box-sizing: border-box; margin: 0; padding: 0; }
# body { background: var(--bg); color: var(--text); font-family: var(--sans);
#        height: 100vh; display: flex; flex-direction: column; overflow: hidden; }

# header {
#   display: flex; align-items: center; gap: 16px;
#   padding: 12px 24px; background: var(--surface);
#   border-bottom: 1px solid var(--border); flex-shrink: 0;
# }
# .logo { font-family: var(--mono); font-weight: 700; font-size: 14px;
#         color: var(--accent); letter-spacing: 2px; }
# .logo span { color: var(--muted); }
# .stats-bar { display: flex; gap: 20px; margin-left: auto; align-items: center; }
# .stat { font-family: var(--mono); font-size: 11px; color: var(--muted); }
# .stat strong { color: var(--text); font-size: 13px; }

# .btn {
#   font-family: var(--mono); font-size: 11px; font-weight: 600;
#   padding: 7px 16px; border-radius: 6px; border: none; cursor: pointer;
#   transition: all .15s; letter-spacing: 1px; text-transform: uppercase;
# }
# .btn-accent { background: var(--accent);  color: #000; }
# .btn-accent:hover { background: #00ffb3; }
# .btn-warn   { background: var(--warn);    color: #000; }
# .btn-danger { background: var(--danger);  color: #fff; }
# .btn-blue   { background: var(--accent2); color: #fff; }
# .btn-blue:hover { background: #33aaff; }
# .btn-ghost  { background: transparent; color: var(--muted); border: 1px solid var(--border); }
# .btn-ghost:hover { border-color: var(--accent); color: var(--accent); }
# .btn:disabled { opacity: .4; cursor: not-allowed; }

# .layout { display: flex; flex: 1; overflow: hidden; }

# .sidebar {
#   width: 280px; flex-shrink: 0; background: var(--surface);
#   border-right: 1px solid var(--border);
#   display: flex; flex-direction: column; overflow: hidden;
# }
# .sidebar-header { padding: 16px; border-bottom: 1px solid var(--border);
#   font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: 1px; }
# .batch-list { flex: 1; overflow-y: auto; }
# .batch-item {
#   padding: 10px 16px; cursor: pointer; border-bottom: 1px solid var(--border);
#   display: flex; align-items: center; gap: 10px; transition: background .1s; font-size: 13px;
# }
# .batch-item:hover { background: var(--surface2); }
# .batch-item.active { background: #00e5a015; border-left: 2px solid var(--accent); }
# .batch-item.approved { opacity: .6; }
# .badge {
#   font-family: var(--mono); font-size: 9px; font-weight: 700;
#   padding: 2px 6px; border-radius: 3px; letter-spacing: 1px;
# }
# .badge-approved { background: #00e5a022; color: var(--accent); }
# .badge-pending  { background: #ffb80022; color: var(--warn); }
# .badge-active   { background: var(--accent2); color: #fff; }
# .batch-info { flex: 1; }
# .batch-name { font-weight: 500; }
# .batch-sub  { font-size: 11px; color: var(--muted); margin-top: 2px; }

# .main { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
# .toolbar {
#   padding: 10px 20px; background: var(--surface);
#   border-bottom: 1px solid var(--border);
#   display: flex; align-items: center; gap: 12px; flex-shrink: 0;
# }
# .toolbar-title { font-family: var(--mono); font-size: 12px; color: var(--muted); flex: 1; }
# .toolbar-title strong { color: var(--text); }

# .image-grid {
#   flex: 1; overflow-y: auto; padding: 16px;
#   display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
#   gap: 16px; align-content: start;
# }

# .img-card {
#   background: var(--surface); border: 1px solid var(--border);
#   border-radius: 10px; overflow: hidden; transition: border-color .2s;
# }
# .img-card.has-corrections { border-color: var(--warn); }
# .img-card.all-correct { border-color: var(--accent); }

# .canvas-wrap {
#   position: relative;
#   background: #111416;
#   line-height: 0;
#   overflow: hidden;
# }
# .canvas-wrap img {
#   display: block;
#   width: 100%;
#   height: auto;
#   max-height: 300px;
#   object-fit: contain;
#   position: relative;
#   z-index: 1;
# }
# .canvas-wrap canvas {
#   position: absolute;
#   top: 0; left: 0;
#   width: 100%; height: 100%;
#   pointer-events: none;
#   z-index: 2;
# }

# .img-meta {
#   padding: 8px 12px; font-family: var(--mono); font-size: 10px; color: var(--muted);
#   border-bottom: 1px solid var(--border); display: flex; justify-content: space-between;
# }

# .ann-list { padding: 8px 12px; display: flex; flex-direction: column; gap: 6px; }
# .ann-row {
#   display: grid; grid-template-columns: 1fr 1fr 1fr auto;
#   gap: 6px; align-items: center; padding: 6px 8px;
#   background: var(--surface2); border-radius: 6px;
#   border: 1px solid transparent; transition: border-color .15s;
# }
# .ann-row:hover { border-color: var(--accent2); }
# .ann-row.corrected { border-color: var(--warn); }
# .ann-cat {
#   font-family: var(--mono); font-size: 10px; color: var(--muted);
#   white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
# }
# .ann-select {
#   font-family: var(--mono); font-size: 11px;
#   background: var(--bg); color: var(--text);
#   border: 1px solid var(--border); border-radius: 4px;
#   padding: 4px 6px; width: 100%; transition: border-color .15s;
# }
# .ann-select:focus { outline: none; border-color: var(--accent); }
# .ann-select.changed { border-color: var(--warn); background: #ffb80010; }
# .btn-reset {
#   background: none; border: none; cursor: pointer; color: var(--muted);
#   font-size: 14px; padding: 2px 4px; border-radius: 3px; transition: color .15s;
# }
# .btn-reset:hover { color: var(--danger); }

# .approve-bar {
#   padding: 12px 20px; background: var(--surface);
#   border-top: 1px solid var(--border);
#   display: flex; align-items: center; gap: 12px; flex-shrink: 0;
# }
# .approve-info { font-size: 13px; color: var(--muted); flex: 1; }
# .approve-info strong { color: var(--text); }

# .poly-legend {
#   padding: 6px 12px; font-family: var(--mono); font-size: 10px;
#   display: flex; gap: 14px; border-bottom: 1px solid var(--border);
# }
# .legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; }

# .center-msg {
#   flex: 1; display: flex; flex-direction: column;
#   align-items: center; justify-content: center;
#   gap: 12px; color: var(--muted); font-family: var(--mono); font-size: 13px;
# }
# .spinner {
#   width: 32px; height: 32px; border-radius: 50%;
#   border: 3px solid var(--border); border-top-color: var(--accent);
#   animation: spin .8s linear infinite;
# }
# @keyframes spin { to { transform: rotate(360deg); } }

# .toast-container { position: fixed; bottom: 20px; right: 20px; z-index: 999;
#                    display: flex; flex-direction: column; gap: 8px; }
# .toast {
#   font-family: var(--mono); font-size: 12px; padding: 10px 16px; border-radius: 6px;
#   animation: slideIn .2s ease; min-width: 200px;
# }
# .toast-ok   { background: #00e5a022; border: 1px solid var(--accent);  color: var(--accent); }
# .toast-err  { background: #ff475722; border: 1px solid var(--danger);  color: var(--danger); }
# .toast-info { background: #0091ff22; border: 1px solid var(--accent2); color: var(--accent2); }
# @keyframes slideIn { from { transform: translateX(40px); opacity: 0; } to { transform: translateX(0); opacity: 1; } }

# ::-webkit-scrollbar { width: 6px; }
# ::-webkit-scrollbar-track { background: transparent; }
# ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
# ::-webkit-scrollbar-thumb:hover { background: var(--muted); }

# .modal-backdrop {
#   position: fixed; inset: 0; background: rgba(0,0,0,.7);
#   z-index: 100; display: flex; align-items: center; justify-content: center;
# }
# .modal {
#   background: var(--surface); border: 1px solid var(--border);
#   border-radius: 12px; padding: 28px; max-width: 420px; width: 90%;
# }
# .modal h3 { font-family: var(--mono); font-size: 14px; margin-bottom: 12px; }
# .modal p  { font-size: 13px; color: var(--muted); line-height: 1.6; margin-bottom: 20px; }
# .modal-btns { display: flex; gap: 10px; justify-content: flex-end; }
# </style>
# </head>
# <body>

# <header>
#   <div class="logo">WASTE<span>/</span>REVIEW</div>
#   <div class="stats-bar">
#     <div class="stat">Images      <strong id="hd-images">—</strong></div>
#     <div class="stat">Annotations <strong id="hd-anns">—</strong></div>
#     <div class="stat">Batches     <strong id="hd-batches">—</strong></div>
#     <div class="stat">Corrections <strong id="hd-corrections">0</strong></div>
#     <button class="btn btn-ghost" onclick="exportCorrections()">↓ Export</button>
#   </div>
# </header>

# <div class="layout">
#   <aside class="sidebar">
#     <div class="sidebar-header">BATCHES</div>
#     <div class="batch-list" id="batchList"></div>
#   </aside>
#   <div class="main" id="mainPanel">
#     <div class="center-msg" id="welcomeMsg">
#       <div style="font-size:32px">👁</div>
#       <div>Select a batch from the left to begin review</div>
#     </div>
#   </div>
# </div>

# <div class="toast-container" id="toasts"></div>

# <div class="modal-backdrop" id="approveModal" style="display:none">
#   <div class="modal">
#     <h3>✅ Approve Batch</h3>
#     <p>This will save all corrections and patch <code>coco_updated.json</code> atomically.<br>
#        You can still re-open this batch later for further corrections.</p>
#     <div class="modal-btns">
#       <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
#       <button class="btn btn-accent" onclick="confirmApprove()">Approve & Patch COCO</button>
#     </div>
#   </div>
# </div>

# <script>
# let INFO              = null;
# let CURRENT_BATCH_IDX = null;
# let BATCH_DATA        = null;
# let LOCAL_EDITS       = {};
# let ORIGINALS         = {};
# let ATTR_CLASSES      = {};

# window.onload = async () => {
#   INFO = await apiFetch('/api/info');
#   if (!INFO) return;
#   document.getElementById('hd-images').textContent      = INFO.total_images.toLocaleString();
#   document.getElementById('hd-anns').textContent        = INFO.total_annotations.toLocaleString();
#   document.getElementById('hd-batches').textContent     = INFO.total_batches;
#   document.getElementById('hd-corrections').textContent = INFO.total_corrections.toLocaleString();
#   ATTR_CLASSES = INFO.attr_classes || {};
#   renderBatchList();
# };

# async function apiFetch(url, opts = {}) {
#   try {
#     const r = await fetch(url, opts);
#     return await r.json();
#   } catch (e) {
#     toast('Network error: ' + e.message, 'err');
#     return null;
#   }
# }

# function renderBatchList() {
#   const approved = new Set(INFO.approved_batches);
#   const list = document.getElementById('batchList');
#   list.innerHTML = '';
#   for (let i = 0; i < INFO.total_batches; i++) {
#     const isApproved = approved.has(i);
#     const isActive   = i === CURRENT_BATCH_IDX;
#     const div = document.createElement('div');
#     div.className = 'batch-item' + (isApproved ? ' approved' : '') + (isActive ? ' active' : '');
#     const start = i * INFO.batch_size + 1;
#     const end   = Math.min((i + 1) * INFO.batch_size, INFO.total_images);
#     div.innerHTML = `
#       <div class="batch-info">
#         <div class="batch-name">Batch ${i + 1}</div>
#         <div class="batch-sub">images ${start} – ${end}</div>
#       </div>
#       <span class="badge ${isActive ? 'badge-active' : isApproved ? 'badge-approved' : 'badge-pending'}">
#         ${isActive ? 'OPEN' : isApproved ? '✓ DONE' : 'PENDING'}
#       </span>`;
#     div.onclick = () => loadBatch(i);
#     list.appendChild(div);
#   }
# }

# async function loadBatch(idx) {
#   if (idx === CURRENT_BATCH_IDX) return;
#   CURRENT_BATCH_IDX = idx;
#   LOCAL_EDITS = {};
#   ORIGINALS   = {};
#   renderBatchList();
#   showLoading();
#   BATCH_DATA = await apiFetch(`/api/batch/${idx}`);
#   if (!BATCH_DATA) { showWelcome(); return; }
#   for (const item of BATCH_DATA.items) {
#     for (const ann of item.annotations) {
#       ORIGINALS[ann.id] = { material: ann.material, colour: ann.colour };
#       if (ann.corrected)
#         LOCAL_EDITS[ann.id] = { Material: ann.material, Colour: ann.colour };
#     }
#   }
#   renderBatch();
# }

# function renderBatch() {
#   if (!BATCH_DATA) return;
#   const corrCount = Object.keys(LOCAL_EDITS).length;
#   const approved  = BATCH_DATA.approved;
#   const main = document.getElementById('mainPanel');
#   main.innerHTML = `
#     <div class="toolbar">
#       <div class="toolbar-title">
#         Batch <strong>${CURRENT_BATCH_IDX + 1}</strong> of ${BATCH_DATA.total_batches}
#         &nbsp;·&nbsp; ${BATCH_DATA.items.length} images
#         &nbsp;·&nbsp; <span id="corrBadge" style="color:var(--warn)">${corrCount} correction${corrCount !== 1 ? 's' : ''}</span>
#         ${approved ? '&nbsp;·&nbsp; <span style="color:var(--accent)">✓ APPROVED</span>' : ''}
#       </div>
#       <button class="btn btn-ghost" onclick="saveCorrections()" style="margin-right:4px">💾 Save</button>
#       ${approved
#         ? `<button class="btn btn-ghost" onclick="unapprove()">Re-open</button>`
#         : `<button class="btn btn-accent" onclick="openApproveModal()">✅ Approve Batch</button>`
#       }
#     </div>
#     <div class="poly-legend">
#       <span><span class="legend-dot" style="background:rgba(90,160,255,0.55)"></span>Original</span>
#       <span><span class="legend-dot" style="background:rgba(255,184,0,0.65)"></span>Edited</span>
#       <span><span class="legend-dot" style="background:rgba(0,229,160,0.55)"></span>Bbox fallback</span>
#     </div>
#     <div class="image-grid" id="imageGrid"></div>
#     <div class="approve-bar">
#       <div class="approve-info">
#         <strong id="pendingCount">${BATCH_DATA.items.length - correctedImageCount()}</strong> unchecked
#         &nbsp;·&nbsp;
#         <strong id="correctedCount">${correctedImageCount()}</strong> corrected
#       </div>
#       <button class="btn btn-blue" onclick="saveCorrections()">💾 Save corrections</button>
#     </div>`;
#   renderImageGrid();
# }

# function correctedImageCount() {
#   if (!BATCH_DATA) return 0;
#   return BATCH_DATA.items.filter(item => item.annotations.some(a => LOCAL_EDITS[a.id])).length;
# }

# // ── Image loader: direct img.src with semaphore ───────────────────────────────
# // Strategy: set img.src directly (browser handles the HTTP GET natively).
# // A semaphore limits how many images load simultaneously so the stdlib server
# // is never overwhelmed. img.onload / img.onerror release the semaphore slot.
# // IntersectionObserver ensures off-screen cards don't even start loading.

# const CONCURRENCY = 4;
# let _queue    = [];   // [{img, src, canvas, item}]
# let _active   = 0;
# let _observer = null;

# function _drainQueue() {
#   while (_active < CONCURRENCY && _queue.length > 0) {
#     const job = _queue.shift();
#     _active++;
#     job.img.onload = () => {
#       requestAnimationFrame(() => {
#         drawAnnotations(job.canvas, job.img, job.item.annotations,
#                         job.item.width, job.item.height);
#       });
#       _active--;
#       _drainQueue();
#     };
#     job.img.onerror = () => {
#       // Retry once after 800 ms — stdlib server may have been busy
#       setTimeout(() => {
#         job.img.onload = () => {
#           requestAnimationFrame(() => {
#             drawAnnotations(job.canvas, job.img, job.item.annotations,
#                             job.item.width, job.item.height);
#           });
#           _active--;
#           _drainQueue();
#         };
#         job.img.onerror = () => { _active--; _drainQueue(); };
#         job.img.src = job.src + '?r=' + Date.now(); // cache-bust retry
#       }, 800);
#     };
#     job.img.src = job.src;
#   }
# }

# function renderImageGrid() {
#   const grid = document.getElementById('imageGrid');
#   if (!grid) return;

#   // Reset state for this batch
#   _queue  = [];
#   _active = 0;
#   if (_observer) { _observer.disconnect(); _observer = null; }
#   grid.innerHTML = '';

#   // Only start loading an image when its card is near the viewport
#   _observer = new IntersectionObserver((entries) => {
#     for (const e of entries) {
#       if (e.isIntersecting && e.target._imgJob) {
#         _observer.unobserve(e.target);
#         _queue.push(e.target._imgJob);
#         delete e.target._imgJob;
#         _drainQueue();
#       }
#     }
#   }, { root: grid, rootMargin: '300px' });

#   for (const item of BATCH_DATA.items) {
#     const card = buildImageCard(item);
#     grid.appendChild(card);
#     _observer.observe(card);
#   }
# }

# // ── Polygon rendering ─────────────────────────────────────────────────────────
# function drawAnnotations(canvas, img, annotations, imgW, imgH, attempt) {
#   attempt = attempt || 0;
#   const dispW = img.clientWidth;
#   const dispH = img.clientHeight;

#   // If layout hasn't happened yet, retry up to 15 times with growing delay
#   if ((!dispW || !dispH) && attempt < 15) {
#     setTimeout(() => drawAnnotations(canvas, img, annotations, imgW, imgH, attempt + 1),
#                50 * (attempt + 1));
#     return;
#   }
#   if (!dispW || !dispH) return; // give up

#   canvas.width  = dispW;
#   canvas.height = dispH;

#   const scaleX = dispW / imgW;
#   const scaleY = dispH / imgH;
#   const ctx = canvas.getContext('2d');
#   ctx.clearRect(0, 0, dispW, dispH);

#     for (const ann of annotations) {
#       const edited      = !!LOCAL_EDITS[ann.id];
#       ctx.fillStyle   = edited ? 'rgba(255,184,0,0.28)'   : 'rgba(90,160,255,0.22)';
#       ctx.strokeStyle = edited ? 'rgba(255,200,0,1)'       : 'rgba(100,170,255,1)';
#       ctx.lineWidth   = 1.5;

#       const segs = ann.segmentation;
#       const hasPolygon = segs && segs.length > 0 &&
#                          Array.isArray(segs[0]) && segs[0].length >= 6;

#       if (hasPolygon) {
#         for (const poly of segs) {
#           ctx.beginPath();
#           for (let i = 0; i < poly.length; i += 2) {
#             const px = poly[i]   * scaleX;
#             const py = poly[i+1] * scaleY;
#             i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
#           }
#           ctx.closePath();
#           ctx.fill();
#           ctx.stroke();
#         }
#       } else if (ann.bbox && ann.bbox.length === 4) {
#         const [bx, by, bw, bh] = ann.bbox;
#         ctx.fillStyle   = 'rgba(0,229,160,0.15)';
#         ctx.strokeStyle = 'rgba(0,229,160,0.9)';
#         ctx.strokeRect(bx*scaleX, by*scaleY, bw*scaleX, bh*scaleY);
#         ctx.fillRect  (bx*scaleX, by*scaleY, bw*scaleX, bh*scaleY);
#       }
#     }
# }

# function buildImageCard(item) {
#   const card = document.createElement('div');
#   const hasCorr = item.annotations.some(a => LOCAL_EDITS[a.id]);
#   card.className = 'img-card' + (hasCorr ? ' has-corrections' : '');
#   card.id = `card-${item.image_id}`;

#   const wrap = document.createElement('div');
#   wrap.className = 'canvas-wrap';

#   const canvas = document.createElement('canvas');
#   const img    = document.createElement('img');
#   img.alt      = item.file_name;
#   img.style.minHeight = '180px';

#   wrap.appendChild(img);
#   wrap.appendChild(canvas);

#   window.addEventListener('resize', () => {
#     if (img.naturalWidth > 0)
#       drawAnnotations(canvas, img, item.annotations, item.width, item.height);
#   });

#   const meta = document.createElement('div');
#   meta.className = 'img-meta';
#   meta.innerHTML = `<span>${item.file_name.split('/').pop()}</span><span>${item.annotations.length} obj</span>`;

#   const annList = document.createElement('div');
#   annList.className = 'ann-list';
#   annList.id = `ann-list-${item.image_id}`;
#   for (const ann of item.annotations) {
#     annList.insertAdjacentHTML('beforeend', buildAnnRow(ann, item.image_id));
#   }

#   card.appendChild(wrap);
#   card.appendChild(meta);
#   card.appendChild(annList);
#   card._imgJob = { img, src: `/api/image/${item.image_id}`, canvas, item };
#   return card;
# }

# function buildAnnRow(ann, imageId) {
#   const catName = getCatName(ann.category_id);
#   const cur     = LOCAL_EDITS[ann.id] || { Material: ann.material, Colour: ann.colour };
#   const orig    = ORIGINALS[ann.id]   || { material: ann.material, colour: ann.colour };
#   const matChanged = cur.Material !== orig.material;
#   const colChanged = cur.Colour   !== orig.colour;
#   const isCorrected = matChanged || colChanged;
#   return `
#     <div class="ann-row ${isCorrected ? 'corrected' : ''}" id="ann-row-${ann.id}">
#       <div class="ann-cat" title="${catName}">${catName}</div>
#       <select class="ann-select ${matChanged ? 'changed' : ''}" id="mat-${ann.id}"
#               onchange="onEdit(${ann.id}, ${imageId}, 'Material', this.value)">
#         ${buildOptions(getMaterialClasses(), cur.Material)}
#       </select>
#       <select class="ann-select ${colChanged ? 'changed' : ''}" id="col-${ann.id}"
#               onchange="onEdit(${ann.id}, ${imageId}, 'Colour', this.value)">
#         ${buildOptions(getColourClasses(), cur.Colour)}
#       </select>
#       <button class="btn-reset" title="Reset to original"
#               onclick="resetAnn(${ann.id}, ${imageId})">↺</button>
#     </div>`;
# }

# function buildOptions(list, selected) {
#   return list.map(v => `<option value="${v}"${v === selected ? ' selected' : ''}>${v}</option>`).join('');
# }
# function getCatName(catId) {
#   if (!INFO) return String(catId);
#   const c = INFO.categories.find(c => c.id === catId);
#   return c ? c.name : String(catId);
# }

# function onEdit(annId, imageId, field, value) {
#   const orig = ORIGINALS[annId] || {};
#   if (!LOCAL_EDITS[annId])
#     LOCAL_EDITS[annId] = { Material: orig.material, Colour: orig.colour };
#   LOCAL_EDITS[annId][field] = value;
#   const cur = LOCAL_EDITS[annId];
#   if (cur.Material === orig.material && cur.Colour === orig.colour)
#     delete LOCAL_EDITS[annId];
#   updateRowStyle(annId);
#   updateCardStyle(imageId);
#   updateCounts();
#   redrawCard(imageId);
# }

# function resetAnn(annId, imageId) {
#   delete LOCAL_EDITS[annId];
#   const orig = ORIGINALS[annId];
#   if (!orig) return;
#   const matSel = document.getElementById(`mat-${annId}`);
#   const colSel = document.getElementById(`col-${annId}`);
#   if (matSel) matSel.value = orig.material;
#   if (colSel) colSel.value = orig.colour;
#   updateRowStyle(annId);
#   updateCardStyle(imageId);
#   updateCounts();
#   redrawCard(imageId);
# }

# function redrawCard(imageId) {
#   const item = BATCH_DATA?.items.find(i => i.image_id === imageId);
#   if (!item) return;
#   const wrap = document.querySelector(`#card-${imageId} .canvas-wrap`);
#   if (!wrap) return;
#   const img    = wrap.querySelector('img');
#   const canvas = wrap.querySelector('canvas');
#   if (img && canvas && img.complete && img.naturalWidth > 0)
#     drawAnnotations(canvas, img, item.annotations, item.width, item.height);
# }

# function updateRowStyle(annId) {
#   const row   = document.getElementById(`ann-row-${annId}`);
#   const matEl = document.getElementById(`mat-${annId}`);
#   const colEl = document.getElementById(`col-${annId}`);
#   if (!row) return;
#   const orig = ORIGINALS[annId] || {};
#   const cur  = LOCAL_EDITS[annId] || { Material: orig.material, Colour: orig.colour };
#   const matChanged  = cur.Material !== orig.material;
#   const colChanged  = cur.Colour   !== orig.colour;
#   const isCorrected = matChanged || colChanged;
#   row.className = `ann-row ${isCorrected ? 'corrected' : ''}`;
#   if (matEl) matEl.className = `ann-select ${matChanged ? 'changed' : ''}`;
#   if (colEl) colEl.className = `ann-select ${colChanged ? 'changed' : ''}`;
# }

# function updateCardStyle(imageId) {
#   const card = document.getElementById(`card-${imageId}`);
#   if (!card || !BATCH_DATA) return;
#   const item = BATCH_DATA.items.find(i => i.image_id === imageId);
#   if (!item) return;
#   const hasCorr = item.annotations.some(a => LOCAL_EDITS[a.id]);
#   card.className = 'img-card' + (hasCorr ? ' has-corrections' : '');
# }

# function updateCounts() {
#   const n = Object.keys(LOCAL_EDITS).length;
#   const corrBadge = document.getElementById('corrBadge');
#   const pendingEl = document.getElementById('pendingCount');
#   const corrEl    = document.getElementById('correctedCount');
#   if (corrBadge) corrBadge.textContent = `${n} correction${n !== 1 ? 's' : ''}`;
#   if (pendingEl) pendingEl.textContent = BATCH_DATA.items.length - correctedImageCount();
#   if (corrEl)    corrEl.textContent    = correctedImageCount();
#   document.getElementById('hd-corrections').textContent = n.toLocaleString();
# }

# async function saveCorrections() {
#   if (Object.keys(LOCAL_EDITS).length === 0) { toast('No corrections to save', 'info'); return; }
#   const payload = {
#     batch_idx:   CURRENT_BATCH_IDX,
#     corrections: Object.entries(LOCAL_EDITS).map(([ann_id, vals]) => ({
#       ann_id: parseInt(ann_id), Material: vals.Material, Colour: vals.Colour,
#     })),
#   };
#   const res = await apiFetch('/api/corrections', {
#     method: 'POST', headers: { 'Content-Type': 'application/json' },
#     body: JSON.stringify(payload),
#   });
#   if (res) {
#     toast(`✓ ${res.saved} corrections saved`, 'ok');
#     document.getElementById('hd-corrections').textContent = res.total_corrections.toLocaleString();
#   }
# }

# function openApproveModal() { document.getElementById('approveModal').style.display = 'flex'; }
# function closeModal()       { document.getElementById('approveModal').style.display = 'none'; }

# async function confirmApprove() {
#   closeModal();
#   if (Object.keys(LOCAL_EDITS).length > 0) await saveCorrections();
#   const res = await apiFetch(`/api/approve/${CURRENT_BATCH_IDX}`, { method: 'POST' });
#   if (res && res.status === 'approved') {
#     toast(`✓ Batch ${CURRENT_BATCH_IDX + 1} approved & COCO patched!`, 'ok');
#     BATCH_DATA.approved = true;
#     if (!INFO.approved_batches.includes(CURRENT_BATCH_IDX))
#       INFO.approved_batches.push(CURRENT_BATCH_IDX);
#     renderBatchList(); renderBatch();
#   } else if (res && res.status === 'already_approved') {
#     toast('Already approved', 'info');
#   }
# }

# async function unapprove() {
#   const res = await apiFetch(`/api/unapprove/${CURRENT_BATCH_IDX}`, { method: 'POST' });
#   if (res) {
#     toast(`Batch ${CURRENT_BATCH_IDX + 1} re-opened for review`, 'info');
#     BATCH_DATA.approved = false;
#     INFO.approved_batches = INFO.approved_batches.filter(i => i !== CURRENT_BATCH_IDX);
#     renderBatchList(); renderBatch();
#   }
# }

# function exportCorrections() { window.location.href = '/api/export'; }

# function showLoading() {
#   document.getElementById('mainPanel').innerHTML =
#     `<div class="center-msg"><div class="spinner"></div><div>Loading batch…</div></div>`;
# }
# function showWelcome() {
#   document.getElementById('mainPanel').innerHTML =
#     `<div class="center-msg"><div style="font-size:32px">👁</div><div>Select a batch from the left to begin review</div></div>`;
# }
# function toast(msg, type = 'ok') {
#   const tc  = document.getElementById('toasts');
#   const div = document.createElement('div');
#   div.className = `toast toast-${type}`;
#   div.textContent = msg;
#   tc.appendChild(div);
#   setTimeout(() => div.remove(), 3000);
# }

# function getMaterialClasses() {
#   return ATTR_CLASSES["Material"] || ATTR_CLASSES["material"] ||
#          ["PP","HDPE","LDPE","PET","PS","PVC","Unknown"];
# }
# function getColourClasses() {
#   return ATTR_CLASSES["Colour"] || ATTR_CLASSES["colour"] || ATTR_CLASSES["Color"] ||
#          ["White opaque","Black opaque","Transparent clear","Unknown"];
# }
# </script>
# </body>
# </html>"""

FRONTEND_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Waste Dataset Review</title>
<style>
/* ... (Keep your existing CSS exactly as it is) ... */
:root {
  --bg:       #0d0f12;
  --surface:  #141820;
  --surface2: #1c2330;
  --border:   #252d3d;
  --accent:   #00e5a0;
  --accent2:  #0091ff;
  --warn:     #ffb800;
  --danger:   #ff4757;
  --text:     #e8edf5;
  --muted:    #5a6a82;
  --mono:     'Cascadia Code', 'Fira Mono', 'Consolas', 'Liberation Mono', monospace;
  --sans:     'Segoe UI', 'Inter', system-ui, sans-serif;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: var(--bg); color: var(--text); font-family: var(--sans);
       height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
header {
  display: flex; align-items: center; gap: 16px;
  padding: 12px 24px; background: var(--surface);
  border-bottom: 1px solid var(--border); flex-shrink: 0;
}
.logo { font-family: var(--mono); font-weight: 700; font-size: 14px;
        color: var(--accent); letter-spacing: 2px; }
.logo span { color: var(--muted); }
.stats-bar { display: flex; gap: 20px; margin-left: auto; align-items: center; }
.stat { font-family: var(--mono); font-size: 11px; color: var(--muted); }
.stat strong { color: var(--text); font-size: 13px; }
.btn {
  font-family: var(--mono); font-size: 11px; font-weight: 600;
  padding: 7px 16px; border-radius: 6px; border: none; cursor: pointer;
  transition: all .15s; letter-spacing: 1px; text-transform: uppercase;
}
.btn-accent { background: var(--accent);  color: #000; }
.btn-accent:hover { background: #00ffb3; }
.btn-warn   { background: var(--warn);    color: #000; }
.btn-danger { background: var(--danger);  color: #fff; }
.btn-blue   { background: var(--accent2); color: #fff; }
.btn-blue:hover { background: #33aaff; }
.btn-ghost  { background: transparent; color: var(--muted); border: 1px solid var(--border); }
.btn-ghost:hover { border-color: var(--accent); color: var(--accent); }
.btn:disabled { opacity: .4; cursor: not-allowed; }
.layout { display: flex; flex: 1; overflow: hidden; }
.sidebar {
  width: 280px; flex-shrink: 0; background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.sidebar-header { padding: 16px; border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: 1px; }
.batch-list { flex: 1; overflow-y: auto; }
.batch-item {
  padding: 10px 16px; cursor: pointer; border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 10px; transition: background .1s; font-size: 13px;
}
.batch-item:hover { background: var(--surface2); }
.batch-item.active { background: #00e5a015; border-left: 2px solid var(--accent); }
.batch-item.approved { opacity: .6; }
.badge {
  font-family: var(--mono); font-size: 9px; font-weight: 700;
  padding: 2px 6px; border-radius: 3px; letter-spacing: 1px;
}
.badge-approved { background: #00e5a022; color: var(--accent); }
.badge-pending  { background: #ffb80022; color: var(--warn); }
.badge-active   { background: var(--accent2); color: #fff; }
.batch-info { flex: 1; }
.batch-name { font-weight: 500; }
.batch-sub  { font-size: 11px; color: var(--muted); margin-top: 2px; }
.main { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.toolbar {
  padding: 10px 20px; background: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex; align-items: center; gap: 12px; flex-shrink: 0;
}
.toolbar-title { font-family: var(--mono); font-size: 12px; color: var(--muted); flex: 1; }
.toolbar-title strong { color: var(--text); }
.image-grid {
  flex: 1; overflow-y: auto; padding: 16px;
  display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
  gap: 16px; align-content: start;
}
.img-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 10px; overflow: hidden; transition: border-color .2s;
}
.img-card.has-corrections { border-color: var(--warn); }
.img-card.all-correct { border-color: var(--accent); }
.canvas-wrap {
  position: relative;
  background: #111416;
  line-height: 0;
  overflow: hidden;
  min-height: 200px;
}
.canvas-wrap img {
  display: block;
  width: 100%;
  height: auto;
  min-height: 200px;
  max-height: 400px;
  object-fit: contain;
  position: relative;
  z-index: 1;
}
.canvas-wrap canvas {
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 100%;
  pointer-events: none;
  z-index: 2;
}
.img-meta {
  padding: 8px 12px; font-family: var(--mono); font-size: 10px; color: var(--muted);
  border-bottom: 1px solid var(--border); display: flex; justify-content: space-between;
}
.ann-list { padding: 8px 12px; display: flex; flex-direction: column; gap: 6px; }
.ann-row {
  display: grid; grid-template-columns: 1fr 1fr 1fr auto;
  gap: 6px; align-items: center; padding: 6px 8px;
  background: var(--surface2); border-radius: 6px;
  border: 1px solid transparent; transition: border-color .15s;
}
.ann-row:hover { border-color: var(--accent2); }
.ann-row.corrected { border-color: var(--warn); }
.ann-cat {
  font-family: var(--mono); font-size: 10px; color: var(--muted);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.ann-select {
  font-family: var(--mono); font-size: 11px;
  background: var(--bg); color: var(--text);
  border: 1px solid var(--border); border-radius: 4px;
  padding: 4px 6px; width: 100%; transition: border-color .15s;
}
.ann-select:focus { outline: none; border-color: var(--accent); }
.ann-select.changed { border-color: var(--warn); background: #ffb80010; }
.btn-reset {
  background: none; border: none; cursor: pointer; color: var(--muted);
  font-size: 14px; padding: 2px 4px; border-radius: 3px; transition: color .15s;
}
.btn-reset:hover { color: var(--danger); }
.approve-bar {
  padding: 12px 20px; background: var(--surface);
  border-top: 1px solid var(--border);
  display: flex; align-items: center; gap: 12px; flex-shrink: 0;
}
.approve-info { font-size: 13px; color: var(--muted); flex: 1; }
.approve-info strong { color: var(--text); }
.poly-legend {
  padding: 6px 12px; font-family: var(--mono); font-size: 10px;
  display: flex; gap: 14px; border-bottom: 1px solid var(--border);
}
.legend-dot { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; }
.center-msg {
  flex: 1; display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  gap: 12px; color: var(--muted); font-family: var(--mono); font-size: 13px;
}
.spinner {
  width: 32px; height: 32px; border-radius: 50%;
  border: 3px solid var(--border); border-top-color: var(--accent);
  animation: spin .8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
.toast-container { position: fixed; bottom: 20px; right: 20px; z-index: 999;
                   display: flex; flex-direction: column; gap: 8px; }
.toast {
  font-family: var(--mono); font-size: 12px; padding: 10px 16px; border-radius: 6px;
  animation: slideIn .2s ease; min-width: 200px;
}
.toast-ok   { background: #00e5a022; border: 1px solid var(--accent);  color: var(--accent); }
.toast-err  { background: #ff475722; border: 1px solid var(--danger);  color: var(--danger); }
.toast-info { background: #0091ff22; border: 1px solid var(--accent2); color: var(--accent2); }
@keyframes slideIn { from { transform: translateX(40px); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--muted); }
.modal-backdrop {
  position: fixed; inset: 0; background: rgba(0,0,0,.7);
  z-index: 100; display: flex; align-items: center; justify-content: center;
}
.modal {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 12px; padding: 28px; max-width: 420px; width: 90%;
}
.modal h3 { font-family: var(--mono); font-size: 14px; margin-bottom: 12px; }
.modal p  { font-size: 13px; color: var(--muted); line-height: 1.6; margin-bottom: 20px; }
.modal-btns { display: flex; gap: 10px; justify-content: flex-end; }
</style>
</head>
<body>
<header>
  <div class="logo">WASTE<span>/</span>REVIEW</div>
  <div class="stats-bar">
    <div class="stat">Images      <strong id="hd-images">—</strong></div>
    <div class="stat">Annotations <strong id="hd-anns">—</strong></div>
    <div class="stat">Batches     <strong id="hd-batches">—</strong></div>
    <div class="stat">Corrections <strong id="hd-corrections">0</strong></div>
    <button class="btn btn-ghost" onclick="exportCorrections()">↓ Export</button>
  </div>
</header>
<div class="layout">
  <aside class="sidebar">
    <div class="sidebar-header">BATCHES</div>
    <div class="batch-list" id="batchList"></div>
  </aside>
  <div class="main" id="mainPanel">
    <div class="center-msg" id="welcomeMsg">
      <div style="font-size:32px">👁</div>
      <div>Select a batch from the left to begin review</div>
    </div>
  </div>
</div>
<div class="toast-container" id="toasts"></div>
<div class="modal-backdrop" id="approveModal" style="display:none">
  <div class="modal">
    <h3>✅ Approve Batch</h3>
    <p>This will save all corrections and patch <code>coco_updated.json</code> atomically.<br>
       You can still re-open this batch later for further corrections.</p>
    <div class="modal-btns">
      <button class="btn btn-ghost" onclick="closeModal()">Cancel</button>
      <button class="btn btn-accent" onclick="confirmApprove()">Approve & Patch COCO</button>
    </div>
  </div>
</div>
<script>
let INFO              = null;
let CURRENT_BATCH_IDX = null;
let BATCH_DATA        = null;
let LOCAL_EDITS       = {};
let ORIGINALS         = {};
let ATTR_CLASSES      = {};

window.onload = async () => {
  INFO = await apiFetch('/api/info');
  if (!INFO) return;
  document.getElementById('hd-images').textContent      = INFO.total_images.toLocaleString();
  document.getElementById('hd-anns').textContent        = INFO.total_annotations.toLocaleString();
  document.getElementById('hd-batches').textContent     = INFO.total_batches;
  document.getElementById('hd-corrections').textContent = INFO.total_corrections.toLocaleString();
  ATTR_CLASSES = INFO.attr_classes || {};
  renderBatchList();
};

async function apiFetch(url, opts = {}) {
  try {
    const r = await fetch(url, opts);
    if(!r.ok) throw new Error(r.statusText);
    return await r.json();
  } catch (e) {
    console.error("API Error:", e);
    toast('Network error: ' + e.message, 'err');
    return null;
  }
}

function renderBatchList() {
  const approved = new Set(INFO.approved_batches);
  const list = document.getElementById('batchList');
  list.innerHTML = '';
  for (let i = 0; i < INFO.total_batches; i++) {
    const isApproved = approved.has(i);
    const isActive   = i === CURRENT_BATCH_IDX;
    const div = document.createElement('div');
    div.className = 'batch-item' + (isApproved ? ' approved' : '') + (isActive ? ' active' : '');
    const start = i * INFO.batch_size + 1;
    const end   = Math.min((i + 1) * INFO.batch_size, INFO.total_images);
    div.innerHTML = `
      <div class="batch-info">
        <div class="batch-name">Batch ${i + 1}</div>
        <div class="batch-sub">images ${start} – ${end}</div>
      </div>
      <span class="badge ${isActive ? 'badge-active' : isApproved ? 'badge-approved' : 'badge-pending'}">
        ${isActive ? 'OPEN' : isApproved ? '✓ DONE' : 'PENDING'}
      </span>`;
    div.onclick = () => loadBatch(i);
    list.appendChild(div);
  }
}

async function loadBatch(idx) {
  if (idx === CURRENT_BATCH_IDX && BATCH_DATA) return;
  CURRENT_BATCH_IDX = idx;
  LOCAL_EDITS = {};
  ORIGINALS   = {};
  renderBatchList();
  showLoading();
  BATCH_DATA = await apiFetch(`/api/batch/${idx}`);
  if (!BATCH_DATA) { showWelcome(); return; }
  for (const item of BATCH_DATA.items) {
    if (!item.annotations) item.annotations = [];
    for (const ann of item.annotations) {
      ORIGINALS[ann.id] = { material: ann.material, colour: ann.colour };
      if (ann.corrected)
        LOCAL_EDITS[ann.id] = { Material: ann.material, Colour: ann.colour };
    }
  }
  renderBatch();
}

function renderBatch() {
  if (!BATCH_DATA) return;
  const corrCount = Object.keys(LOCAL_EDITS).length;
  const approved  = BATCH_DATA.approved;
  const main = document.getElementById('mainPanel');
  main.innerHTML = `
    <div class="toolbar">
      <div class="toolbar-title">
        Batch <strong>${CURRENT_BATCH_IDX + 1}</strong> of ${BATCH_DATA.total_batches}
        &nbsp;·&nbsp; ${BATCH_DATA.items.length} images
        &nbsp;·&nbsp; <span id="corrBadge" style="color:var(--warn)">${corrCount} correction${corrCount !== 1 ? 's' : ''}</span>
        ${approved ? '&nbsp;·&nbsp; <span style="color:var(--accent)">✓ APPROVED</span>' : ''}
      </div>
      <button class="btn btn-ghost" onclick="saveCorrections()" style="margin-right:4px">💾 Save</button>
      ${approved
        ? `<button class="btn btn-ghost" onclick="unapprove()">Re-open</button>`
        : `<button class="btn btn-accent" onclick="openApproveModal()">✅ Approve Batch</button>`
      }
    </div>
    <div class="poly-legend">
      <span><span class="legend-dot" style="background:rgba(90,160,255,0.55)"></span>Original</span>
      <span><span class="legend-dot" style="background:rgba(255,184,0,0.65)"></span>Edited</span>
      <span><span class="legend-dot" style="background:rgba(0,229,160,0.55)"></span>Bbox fallback</span>
    </div>
    <div class="image-grid" id="imageGrid"></div>
    <div class="approve-bar">
      <div class="approve-info">
        <strong id="pendingCount">${BATCH_DATA.items.length - correctedImageCount()}</strong> unchecked
        &nbsp;·&nbsp;
        <strong id="correctedCount">${correctedImageCount()}</strong> corrected
      </div>
      <button class="btn btn-blue" onclick="saveCorrections()">💾 Save corrections</button>
    </div>`;
  renderImageGrid();
}

function correctedImageCount() {
  if (!BATCH_DATA) return 0;
  return BATCH_DATA.items.filter(item => item.annotations && item.annotations.some(a => LOCAL_EDITS[a.id])).length;
}

const CONCURRENCY = 4;
let _queue    = [];   
let _active   = 0;
let _observer = null;

function _drainQueue() {
  while (_active < CONCURRENCY && _queue.length > 0) {
    const job = _queue.shift();
    _active++;
    job.img.onload = () => {
      requestAnimationFrame(() => {
        drawAnnotations(job.canvas, job.img, job.item.annotations,
                        job.item.width, job.item.height);
      });
      _active--;
      _drainQueue();
    };
    job.img.onerror = () => {
      // Retry once after 800 ms — server may have been momentarily busy
      setTimeout(() => {
        const retrySrc = job.src + '?r=' + Date.now();
        job.img.onload = () => { requestAnimationFrame(() => drawAnnotations(job.canvas, job.img, job.item.annotations, job.item.width, job.item.height)); _active--; _drainQueue(); };
        job.img.onerror = () => { console.warn('Image failed to load:', job.src); _active--; _drainQueue(); };
        job.img.src = retrySrc;
      }, 800);
    };
    job.img.src = job.src;
  }
}

function renderImageGrid() {
  const grid = document.getElementById('imageGrid');
  if (!grid) return;
  _queue  = [];
  _active = 0;
  if (_observer) { _observer.disconnect(); _observer = null; }
  grid.innerHTML = '';
  _observer = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting && e.target._imgJob) {
        _observer.unobserve(e.target);
        _queue.push(e.target._imgJob);
        delete e.target._imgJob;
        _drainQueue();
      }
    }
  }, { root: null, rootMargin: '400px' });
  for (const item of BATCH_DATA.items) {
    const card = buildImageCard(item);
    grid.appendChild(card);
    _observer.observe(card);
  }
}

function drawAnnotations(canvas, img, annotations, imgW, imgH, attempt = 0) {
  if (!img.complete || img.naturalWidth === 0) {
    if (attempt < 10) setTimeout(() => drawAnnotations(canvas, img, annotations, imgW, imgH, attempt + 1), 100);
    return;
  }
  const dispW = img.clientWidth || img.width;
  const dispH = img.clientHeight || img.height;
  if (dispW === 0 || dispH === 0) {
     if (attempt < 10) setTimeout(() => drawAnnotations(canvas, img, annotations, imgW, imgH, attempt + 1), 100);
     return;
  }
  canvas.width  = dispW;
  canvas.height = dispH;
  const scaleX = dispW / (imgW || 1);
  const scaleY = dispH / (imgH || 1);
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, dispW, dispH);
  if (!annotations) return;
  for (const ann of annotations) {
      const edited      = !!LOCAL_EDITS[ann.id];
      ctx.fillStyle   = edited ? 'rgba(255,184,0,0.28)'   : 'rgba(90,160,255,0.22)';
      ctx.strokeStyle = edited ? 'rgba(255,200,0,1)'       : 'rgba(100,170,255,1)';
      ctx.lineWidth   = 1.5;
      const segs = ann.segmentation;
      if (segs && segs.length > 0 && Array.isArray(segs[0])) {
        for (const poly of segs) {
          ctx.beginPath();
          for (let i = 0; i < poly.length; i += 2) {
            const px = poly[i]   * scaleX;
            const py = poly[i+1] * scaleY;
            i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
          }
          ctx.closePath(); ctx.fill(); ctx.stroke();
        }
      } else if (ann.bbox && ann.bbox.length === 4) {
        const [bx, by, bw, bh] = ann.bbox;
        ctx.fillStyle = 'rgba(0,229,160,0.15)';
        ctx.strokeStyle = 'rgba(0,229,160,0.9)';
        ctx.strokeRect(bx*scaleX, by*scaleY, bw*scaleX, bh*scaleY);
        ctx.fillRect(bx*scaleX, by*scaleY, bw*scaleX, bh*scaleY);
      }
  }
}

function buildImageCard(item) {
  const card = document.createElement('div');
  const hasCorr = item.annotations && item.annotations.some(a => LOCAL_EDITS[a.id]);
  card.className = 'img-card' + (hasCorr ? ' has-corrections' : '');
  card.id = `card-${item.image_id}`;
  const wrap = document.createElement('div');
  wrap.className = 'canvas-wrap';
  const canvas = document.createElement('canvas');
  const img    = document.createElement('img');
  img.alt      = item.file_name || "image";
  wrap.appendChild(img);
  wrap.appendChild(canvas);
  const meta = document.createElement('div');
  meta.className = 'img-meta';
  const shortName = item.file_name ? item.file_name.split('/').pop() : "unknown";
  meta.innerHTML = `<span>${shortName}</span><span>${(item.annotations||[]).length} obj</span>`;
  const annList = document.createElement('div');
  annList.className = 'ann-list';
  if (item.annotations) {
    for (const ann of item.annotations) {
      annList.insertAdjacentHTML('beforeend', buildAnnRow(ann, item.image_id));
    }
  }
  card.appendChild(wrap);
  card.appendChild(meta);
  card.appendChild(annList);
  card._imgJob = { img, src: `/api/image/${item.image_id}`, canvas, item };
  return card;
}

function buildAnnRow(ann, imageId) {
  const catName = getCatName(ann.category_id);
  const cur     = LOCAL_EDITS[ann.id] || { Material: ann.material, Colour: ann.colour };
  const orig    = ORIGINALS[ann.id]   || { material: ann.material, colour: ann.colour };
  const matChanged = cur.Material !== orig.material;
  const colChanged = cur.Colour   !== orig.colour;
  const isCorrected = matChanged || colChanged;
  return `
    <div class="ann-row ${isCorrected ? 'corrected' : ''}" id="ann-row-${ann.id}">
      <div class="ann-cat" title="${catName}">${catName}</div>
      <select class="ann-select ${matChanged ? 'changed' : ''}" id="mat-${ann.id}"
              onchange="onEdit(${ann.id}, ${imageId}, 'Material', this.value)">
        ${buildOptions(getMaterialClasses(), cur.Material)}
      </select>
      <select class="ann-select ${colChanged ? 'changed' : ''}" id="col-${ann.id}"
              onchange="onEdit(${ann.id}, ${imageId}, 'Colour', this.value)">
        ${buildOptions(getColourClasses(), cur.Colour)}
      </select>
      <button class="btn-reset" title="Reset" onclick="resetAnn(${ann.id}, ${imageId})">↺</button>
    </div>`;
}

function buildOptions(list, selected) {
  return list.map(v => `<option value="${v}"${v === selected ? ' selected' : ''}>${v}</option>`).join('');
}
function getCatName(catId) {
  if (!INFO || !INFO.categories) return String(catId);
  const c = INFO.categories.find(c => c.id === catId);
  return c ? c.name : String(catId);
}
function onEdit(annId, imageId, field, value) {
  const orig = ORIGINALS[annId] || {};
  if (!LOCAL_EDITS[annId]) LOCAL_EDITS[annId] = { Material: orig.material, Colour: orig.colour };
  LOCAL_EDITS[annId][field] = value;
  if (LOCAL_EDITS[annId].Material === orig.material && LOCAL_EDITS[annId].Colour === orig.colour) delete LOCAL_EDITS[annId];
  updateRowStyle(annId); updateCardStyle(imageId); updateCounts(); redrawCard(imageId);
}
function resetAnn(annId, imageId) {
  delete LOCAL_EDITS[annId];
  const orig = ORIGINALS[annId];
  if (!orig) return;
  const m = document.getElementById(`mat-${annId}`);
  const c = document.getElementById(`col-${annId}`);
  if (m) m.value = orig.material; if (c) c.value = orig.colour;
  updateRowStyle(annId); updateCardStyle(imageId); updateCounts(); redrawCard(imageId);
}
function redrawCard(imageId) {
  const item = BATCH_DATA?.items.find(i => i.image_id === imageId);
  const wrap = document.querySelector(`#card-${imageId} .canvas-wrap`);
  if (item && wrap) {
    const img = wrap.querySelector('img'); const can = wrap.querySelector('canvas');
    if (img.complete) drawAnnotations(can, img, item.annotations, item.width, item.height);
  }
}
function updateRowStyle(annId) {
  const row = document.getElementById(`ann-row-${annId}`);
  const m = document.getElementById(`mat-${annId}`);
  const c = document.getElementById(`col-${annId}`);
  if (!row) return;
  const o = ORIGINALS[annId] || {};
  const cur = LOCAL_EDITS[annId] || { Material: o.material, Colour: o.colour };
  const mc = cur.Material !== o.material; const cc = cur.Colour !== o.colour;
  row.className = `ann-row ${mc || cc ? 'corrected' : ''}`;
  if (m) m.className = `ann-select ${mc ? 'changed' : ''}`;
  if (c) c.className = `ann-select ${cc ? 'changed' : ''}`;
}
function updateCardStyle(imageId) {
  const card = document.getElementById(`card-${imageId}`);
  const item = BATCH_DATA?.items.find(i => i.image_id === imageId);
  if (card && item) card.className = 'img-card' + (item.annotations.some(a => LOCAL_EDITS[a.id]) ? ' has-corrections' : '');
}
function updateCounts() {
  const n = Object.keys(LOCAL_EDITS).length;
  document.getElementById('corrBadge').textContent = `${n} correction${n!==1?'s':''}`;
  document.getElementById('pendingCount').textContent = BATCH_DATA.items.length - correctedImageCount();
  document.getElementById('correctedCount').textContent = correctedImageCount();
  document.getElementById('hd-corrections').textContent = n.toLocaleString();
}
async function saveCorrections() {
  if (Object.keys(LOCAL_EDITS).length === 0) return;
  const res = await apiFetch('/api/corrections', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ batch_idx: CURRENT_BATCH_IDX, corrections: Object.entries(LOCAL_EDITS).map(([id,v])=>({ann_id:parseInt(id),...v}))}),
  });
  if (res) toast(`✓ ${res.saved} saved`, 'ok');
}
function openApproveModal() { document.getElementById('approveModal').style.display = 'flex'; }
function closeModal()       { document.getElementById('approveModal').style.display = 'none'; }
async function confirmApprove() {
  closeModal(); if (Object.keys(LOCAL_EDITS).length > 0) await saveCorrections();
  const res = await apiFetch(`/api/approve/${CURRENT_BATCH_IDX}`, { method: 'POST' });
  if (res?.status === 'approved') { toast('✓ Approved!', 'ok'); BATCH_DATA.approved = true; renderBatchList(); renderBatch(); }
}
async function unapprove() {
  const res = await apiFetch(`/api/unapprove/${CURRENT_BATCH_IDX}`, { method: 'POST' });
  if (res) { BATCH_DATA.approved = false; renderBatchList(); renderBatch(); }
}
function exportCorrections() { window.location.href = '/api/export'; }
function showLoading() { document.getElementById('mainPanel').innerHTML = '<div class="center-msg"><div class="spinner"></div><div>Loading…</div></div>'; }
function showWelcome() { document.getElementById('mainPanel').innerHTML = '<div class="center-msg"><div>👁</div><div>Select a batch</div></div>'; }
function toast(msg, type = 'ok') {
  const tc = document.getElementById('toasts'); const div = document.createElement('div');
  div.className = `toast toast-${type}`; div.textContent = msg; tc.appendChild(div);
  setTimeout(() => div.remove(), 3000);
}
function getMaterialClasses() { return ATTR_CLASSES["Material"] || ["PP","HDPE","LDPE","PET","PS","PVC","Unknown"]; }
function getColourClasses() { return ATTR_CLASSES["Colour"] || ["White opaque","Black opaque","Transparent clear","Unknown"]; }
</script>
</body>
</html>"""


# ── Startup ────────────────────────────────────────────────────────────────────

def main():
    global COCO, IMAGE_DIR, OUTPUT_DIR, BATCH_SIZE, CORRECTIONS_FILE, PROGRESS_FILE

    parser = argparse.ArgumentParser(
        description="Human-in-the-Loop Review Server (stdlib edition — no Flask)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--coco",       required=True)
    parser.add_argument("--images",     required=True)
    parser.add_argument("--output_dir", required=True)
    parser.add_argument("--batch_size", type=int, default=1000)
    parser.add_argument("--port",       type=int, default=5000)
    parser.add_argument("--host",       default="0.0.0.0")
    args = parser.parse_args()

    coco_src   = Path(args.coco)
    IMAGE_DIR  = Path(args.images)
    OUTPUT_DIR = Path(args.output_dir)
    BATCH_SIZE = args.batch_size

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CORRECTIONS_FILE = OUTPUT_DIR / "corrections.json"
    PROGRESS_FILE    = OUTPUT_DIR / "review_progress.json"

    build_stem_index(IMAGE_DIR)

    coco_dest = OUTPUT_DIR / "coco_updated.json"
    if not coco_dest.exists() or coco_dest.resolve() != coco_src.resolve():
        log.info("Copying COCO to output dir …")
        shutil.copy2(str(coco_src), str(coco_dest))

    log.info("Loading COCO (%s) …", coco_dest)
    with open(coco_dest) as f:
        COCO = json.load(f)
    log.info("  images=%d  annotations=%d  categories=%d",
             len(COCO.get("images", [])),
             len(COCO.get("annotations", [])),
             len(COCO.get("categories", [])))

    build_indexes(COCO)

    # Self-test
    if IMAGE_BY_ID:
        test_id    = next(iter(IMAGE_BY_ID))
        test_entry = IMAGE_BY_ID[test_id]
        test_path  = find_image_path(test_entry["file_name"])
        if test_path and test_path.exists():
            try:
                from PIL import Image as PILImage
                with PILImage.open(str(test_path)) as _img:
                    log.info("Self-test OK: opened %s (%dx%d)",
                             test_path.name, _img.width, _img.height)
            except Exception as e:
                log.error("Self-test FAILED — Pillow cannot open %s: %s", test_path, e)
        else:
            log.error("Self-test FAILED — cannot find file for image_id=%s (filename=%s)",
                      test_id, test_entry["file_name"])

    log.info("Starting review server at http://%s:%d", args.host, args.port)
    log.info("DIAGNOSTIC: open http://%s:%d/api/debug/1 to verify image lookup",
             args.host, args.port)

    server = ThreadingHTTPServer((args.host, args.port), ReviewHandler)
    log.info("Server ready — press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log.info("Shutting down.")
        server.server_close()


if __name__ == "__main__":
    main()