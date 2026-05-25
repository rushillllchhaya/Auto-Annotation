# import os
# import time
# import boto3
# import threading
# from datetime import datetime, timezone
# from concurrent.futures import ThreadPoolExecutor, as_completed
# from botocore.config import Config
# from tqdm import tqdm

# # =========================================================
# # CONFIG
# # =========================================================
# BUCKET = "wi-dataset"
# PREFIXES = [
#     "IN-UMBERGAUM-LP-24-09-2025-VU0001/images/",
#     "IN-UMBERGAUM-LP-24-09-2025-VU0002/images/",
#     "IN-UMBERGAUM-LP-24-09-2025-VU0003/images/",
# ]

# BASE_DIR = "/media/wi/ssd_hub/Avinash_work"
# V9_DIR = f"{BASE_DIR}/downloaded_images_v9"
# V10_DIR = f"{BASE_DIR}/downloaded_images_v10"

# MAX_WORKERS = 24
# MAX_RETRIES = 3
# RETRY_DELAY = 2
# ALLOWED_EXTS = (".jpg", ".jpeg", ".png")

# os.makedirs(V10_DIR, exist_ok=True)


# # =========================================================
# # USER INPUT
# # =========================================================
# def get_date_range() -> tuple[datetime, datetime]:
#     start = input("Enter start date (YYYY-MM-DD): ").strip()
#     end = input("Enter end date   (YYYY-MM-DD): ").strip()

#     start_dt = datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc)
#     end_dt = datetime.strptime(end, "%Y-%m-%d").replace(
#         hour=23, minute=59, second=59, tzinfo=timezone.utc
#     )
#     return start_dt, end_dt


# # =========================================================
# # STEP 1: GET LATEST TIMESTAMP FROM V9
# # =========================================================
# def get_latest_timestamp(directory: str) -> datetime | None:
#     """
#     Returns the latest filesystem mtime among all image files in `directory`.
#     Prints the result.
#     """
#     latest_dt = None
#     latest_file = None

#     for fname in os.listdir(directory):
#         if not fname.lower().endswith(ALLOWED_EXTS):
#             continue
#         fpath = os.path.join(directory, fname)
#         mtime = os.path.getmtime(fpath)
#         file_dt = datetime.fromtimestamp(mtime, tz=timezone.utc)
#         if latest_dt is None or file_dt > latest_dt:
#             latest_dt = file_dt
#             latest_file = fname

#     if latest_dt:
#         print(f"\n📅 Latest timestamp in v9: {latest_dt.strftime('%Y-%m-%d %H:%M:%S UTC')}  ({latest_file})")
#     else:
#         print(f"\n⚠️  No images found in v9 directory: {directory}")

#     return latest_dt


# # =========================================================
# # STEP 2: REPORT DUPLICATES (v10 ∩ v9) — no files deleted
# # =========================================================
# def report_duplicates(v9_dir: str, v10_dir: str) -> set[str]:
#     """
#     Finds filenames that exist in both v9 and v10 (by filename only).
#     Prints the duplicate names — does NOT delete anything.
#     Returns the set of v9 filenames.
#     """
#     v9_names = {
#         f for f in os.listdir(v9_dir)
#         if f.lower().endswith(ALLOWED_EXTS)
#     }
#     v10_names = {
#         f for f in os.listdir(v10_dir)
#         if f.lower().endswith(ALLOWED_EXTS)
#     }

#     duplicates = sorted(v9_names & v10_names)

#     print(f"\n🔍 Duplicate images found in both v9 and v10: {len(duplicates)}")
#     if duplicates:
#         for fname in duplicates:
#             print(f"   ↳ {fname}")
#     else:
#         print("   ✅ No duplicates found.")

#     return v9_names


# # =========================================================
# # STEP 3: BUILD EXISTING FILENAMES SET (v9 + cleaned v10)
# # =========================================================
# def build_existing_set(v9_dir: str, v10_dir: str) -> set[str]:
#     """
#     Returns the union of filenames present in v9 and (cleaned) v10.
#     Used to skip already-local files during S3 download.
#     """
#     v9_names = {f for f in os.listdir(v9_dir) if f.lower().endswith(ALLOWED_EXTS)}
#     v10_names = {f for f in os.listdir(v10_dir) if f.lower().endswith(ALLOWED_EXTS)}
#     combined = v9_names | v10_names
#     print(f"\n📁 Existing local images: {len(combined)}  (v9={len(v9_names)}, v10={len(v10_names)})")
#     return combined


# # =========================================================
# # S3 CLIENT FACTORY  (thread-local, avoids contention)
# # =========================================================
# _thread_local = threading.local()

# def _get_s3_client() -> boto3.client:
#     if not hasattr(_thread_local, "client"):
#         _thread_local.client = boto3.client(
#             "s3",
#             region_name="ap-south-1",
#             config=Config(
#                 retries={"max_attempts": 5, "mode": "standard"},
#                 max_pool_connections=MAX_WORKERS,
#             ),
#         )
#     return _thread_local.client


# # =========================================================
# # STEP 4: DOWNLOAD IMAGES FROM S3 (incremental + unique)
# # =========================================================
# def _download_one(key: str, out_path: str) -> bool:
#     """
#     Downloads a single S3 object to `out_path` with retry logic.
#     Returns True on success, False on failure.
#     """
#     s3 = _get_s3_client()
#     for attempt in range(1, MAX_RETRIES + 1):
#         try:
#             s3.download_file(BUCKET, key, out_path)
#             return True
#         except Exception as exc:
#             if attempt < MAX_RETRIES:
#                 time.sleep(RETRY_DELAY)
#             else:
#                 print(f"\n  ❌ Failed ({attempt}/{MAX_RETRIES}): {key} → {exc}")
#                 return False
#     return False  # unreachable, satisfies type checker


# def download_images(
#     start_dt: datetime,
#     end_dt: datetime,
#     existing: set[str],
#     save_dir: str,
# ) -> None:
#     """
#     Scans S3 under all PREFIXES, filters by LastModified and filename,
#     then downloads new images in parallel into `save_dir`.
#     """
#     print("\n📥 Scanning S3 for new images…")
#     s3 = _get_s3_client()
#     paginator = s3.get_paginator("list_objects_v2")

#     candidates: list[tuple[str, str]] = []   # (s3_key, local_out_path)
#     total_scanned = 0

#     for prefix in PREFIXES:
#         for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
#             for obj in page.get("Contents", []):
#                 total_scanned += 1
#                 fname = os.path.basename(obj["Key"])

#                 # Filter 1 – allowed extension
#                 if not fname.lower().endswith(ALLOWED_EXTS):
#                     continue

#                 # Filter 2 – date range
#                 last_modified: datetime = obj["LastModified"]
#                 if not (start_dt <= last_modified <= end_dt):
#                     continue

#                 # Filter 3 – not already local
#                 if fname in existing:
#                     continue

#                 out_path = os.path.join(save_dir, fname)
#                 candidates.append((obj["Key"], out_path))

#     print(f"   S3 objects scanned   : {total_scanned}")
#     print(f"   Files to download    : {len(candidates)}")

#     if not candidates:
#         print("✅ Nothing new to download.")
#         return

#     downloaded = 0
#     with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
#         futures = {
#             executor.submit(_download_one, key, out): key
#             for key, out in candidates
#         }
#         with tqdm(total=len(candidates), desc="Downloading", unit="img") as pbar:
#             for future in as_completed(futures):
#                 if future.result():
#                     downloaded += 1
#                 pbar.update(1)

#     print(f"\n✅ Download complete: {downloaded}/{len(candidates)} succeeded.")


# # =========================================================
# # MAIN
# # =========================================================
# def main():
#     print("=" * 60)
#     print("  S3 Dataset Pipeline")
#     print("=" * 60)

#     # Step 7 – user input
#     start_dt, end_dt = get_date_range()
#     print(f"\n📆 Date range: {start_dt.date()} → {end_dt.date()} (UTC)")

#     # Step 1 – latest timestamp in v9
#     get_latest_timestamp(V9_DIR)

#     # Step 2 – report duplicates between v9 and v10 (nothing is deleted)
#     report_duplicates(V9_DIR, V10_DIR)

#     # Step 3 – build full existing set
#     existing = build_existing_set(V9_DIR, V10_DIR)

#     # Step 4 – download new images
#     download_images(start_dt, end_dt, existing, V10_DIR)

#     print("\n🏁 Pipeline finished.")


# if __name__ == "__main__":
#     main()



#  import os
# import json
# import time
# import cv2
# import numpy as np
# from ultralytics import YOLO
# from pycocotools.coco import COCO
# from tqdm import tqdm

# # =========================================================
# # CONFIG
# # =========================================================
# BASE_DIR = "auto_annotation_pipeline"

# IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/downloaded_images_v4"
# OUTPUT_DIR = f"{BASE_DIR}/output_v5"

# VIS_DIR = f"{OUTPUT_DIR}/yolo_vis"
# CROP_DIR = f"{OUTPUT_DIR}/cropped_by_label_polygon"
# COCO_JSON = f"{OUTPUT_DIR}/coco.json"
# MANIFEST_PATH = f"{OUTPUT_DIR}/manifest.jsonl"

# MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260202_174102/weights/best.pt"

# CONF = 0.25
# MIN_AREA = 200
# PAD_RATIO = 0.05
# CLASS_NAME = "yolo_object"

# os.makedirs(VIS_DIR, exist_ok=True)
# os.makedirs(CROP_DIR, exist_ok=True)

# # =========================================================
# # UTILS
# # =========================================================
# def polygon_area(x, y):
#     return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))

# # =========================================================
# # YOLO → COCO POLYGON
# # =========================================================
# def run_yolo_and_create_coco():
#     print("🚀 Running YOLOv8 segmentation...")
#     model = YOLO(MODEL_PATH)

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id": 1, "name": CLASS_NAME}]
#     }

#     ann_id = 1
#     img_id = 0
#     start = time.time()

#     images = sorted(
#         f for f in os.listdir(IMAGE_DIR)
#         if f.lower().endswith((".jpg", ".jpeg", ".png"))
#     )

#     for fname in images:
#         img_path = os.path.join(IMAGE_DIR, fname)
#         result = model(img_path, conf=CONF, verbose=False)[0]

#         h, w = result.orig_shape

#         coco["images"].append({
#             "id": img_id,
#             "file_name": fname,
#             "width": w,
#             "height": h
#         })

#         # Visualization
#         cv2.imwrite(os.path.join(VIS_DIR, fname), result.plot())

#         if result.masks is not None:
#             for poly in result.masks.xy:
#                 poly = np.array(poly)
#                 if poly.shape[0] < 3:
#                     continue

#                 area = polygon_area(poly[:, 0], poly[:, 1])

#                 coco["annotations"].append({
#                     "id": ann_id,
#                     "image_id": img_id,
#                     "category_id": 1,
#                     "segmentation": [poly.flatten().tolist()],
#                     "area": float(area),
#                     "iscrowd": 0
#                 })
#                 ann_id += 1

#         img_id += 1

#         if img_id % 10 == 0:
#             print(f"⏳ {img_id}/{len(images)} | {(time.time()-start)/img_id:.2f}s/img")

#     with open(COCO_JSON, "w") as f:
#         json.dump(coco, f, indent=2)

#     print(f"✅ COCO saved → {COCO_JSON}")

# # =========================================================
# # CVAT MANIFEST
# # =========================================================
# def create_cvat_manifest():
#     print("📄 Creating CVAT manifest...")
#     images = sorted(os.listdir(IMAGE_DIR))

#     with open(MANIFEST_PATH, "w") as f:
#         for img in images:
#             if img.lower().endswith((".jpg", ".jpeg", ".png")):
#                 f.write(json.dumps({"name": img}) + "\n")

#     print(f"✅ Manifest saved → {MANIFEST_PATH}")

# # =========================================================
# # POLYGON-TIGHT CROPPING
# # =========================================================
# def crop_from_coco():
#     print("✂️ Polygon-tight cropping...")
#     coco = COCO(COCO_JSON)

#     for img_id in tqdm(coco.getImgIds()):
#         img_info = coco.loadImgs(img_id)[0]
#         img_path = os.path.join(IMAGE_DIR, img_info["file_name"])
#         img = cv2.imread(img_path)

#         if img is None:
#             continue

#         H, W = img.shape[:2]
#         anns = coco.loadAnns(coco.getAnnIds(imgIds=img_id))

#         for idx, ann in enumerate(anns):
#             xs, ys = [], []
#             for poly in ann["segmentation"]:
#                 xs.extend(poly[0::2])
#                 ys.extend(poly[1::2])

#             if not xs:
#                 continue

#             x1, x2 = int(min(xs)), int(max(xs))
#             y1, y2 = int(min(ys)), int(max(ys))

#             if (x2 - x1) * (y2 - y1) < MIN_AREA:
#                 continue

#             px = int((x2 - x1) * PAD_RATIO)
#             py = int((y2 - y1) * PAD_RATIO)

#             x1, y1 = max(0, x1 - px), max(0, y1 - py)
#             x2, y2 = min(W, x2 + px), min(H, y2 + py)

#             crop = img[y1:y2, x1:x2]
#             if crop.size == 0:
#                 continue

#             out_dir = os.path.join(CROP_DIR, CLASS_NAME)
#             os.makedirs(out_dir, exist_ok=True)

#             out_name = f"{os.path.splitext(img_info['file_name'])[0]}_obj{idx}.jpg"
#             cv2.imwrite(os.path.join(out_dir, out_name), crop)

#     print("✅ Cropping completed")

# # =========================================================
# # MAIN
# # =========================================================
# if __name__ == "__main__":
#     run_yolo_and_create_coco()
#     create_cvat_manifest()
#     crop_from_coco()


# import os
# import json
# import time
# import cv2
# import numpy as np
# from ultralytics import YOLO
# from pycocotools.coco import COCO
# from tqdm import tqdm

# # =========================================================
# # PATH SETUP (ABSOLUTE & PIPELINE-SAFE)
# # =========================================================
# SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# BASE_DIR = os.path.join(SCRIPT_DIR, "auto_annotation_pipeline")

# IMAGE_DIR = "/media/wi/ssd_hub/Avinash_work/downloaded_images_v10"
# OUTPUT_DIR = os.path.join(BASE_DIR, "output_v8")

# VIS_DIR = os.path.join(OUTPUT_DIR, "yolo_vis")
# CROP_DIR = os.path.join(OUTPUT_DIR, "cropped_by_label_polygon")
# COCO_JSON = os.path.join(OUTPUT_DIR, "coco.json")
# MANIFEST_PATH = os.path.join(OUTPUT_DIR, "manifest.jsonl")

# MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260205_162236/weights/best.pt"

# CONF = 0.20
# MIN_AREA = 200
# PAD_RATIO = 0.05
# CLASS_NAME = "yolo_object"

# os.makedirs(VIS_DIR, exist_ok=True)
# os.makedirs(CROP_DIR, exist_ok=True)

# # =========================================================
# # UTILS
# # =========================================================
# def polygon_area(x, y):
#     return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))

# # =========================================================
# # YOLO → COCO CREATION
# # =========================================================
# def run_yolo_and_create_coco():
#     print("🚀 Running YOLOv8 segmentation...")
#     model = YOLO(MODEL_PATH)

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id": 1, "name": CLASS_NAME}]
#     }

#     ann_id = 1
#     img_id = 0
#     start = time.time()

#     images = sorted(
#         f for f in os.listdir(IMAGE_DIR)
#         if f.lower().endswith((".jpg", ".jpeg", ".png"))
#     )

#     for fname in images:
#         img_path = os.path.join(IMAGE_DIR, fname)
#         result = model(img_path, conf=CONF, verbose=False)[0]

#         h, w = result.orig_shape

#         coco["images"].append({
#             "id": img_id,
#             "file_name": fname,
#             "width": w,
#             "height": h
#         })

#         cv2.imwrite(os.path.join(VIS_DIR, fname), result.plot())

#         if result.masks is not None:
#             for poly in result.masks.xy:
#                 poly = np.asarray(poly)
#                 if poly.shape[0] < 3:
#                     continue

#                 area = polygon_area(poly[:, 0], poly[:, 1])

#                 coco["annotations"].append({
#                     "id": ann_id,
#                     "image_id": img_id,
#                     "category_id": 1,
#                     "segmentation": [poly.flatten().tolist()],
#                     "area": float(area),
#                     "iscrowd": 0
#                 })
#                 ann_id += 1

#         img_id += 1

#         if img_id % 10 == 0:
#             print(f"⏳ {img_id}/{len(images)} | {(time.time()-start)/img_id:.2f}s/img")

#     with open(COCO_JSON, "w") as f:
#         json.dump(coco, f, indent=2)

#     print(f"✅ COCO annotations CREATED at:\n{COCO_JSON}")

# # =========================================================
# # CVAT MANIFEST
# # =========================================================
# def create_cvat_manifest():
#     print("📄 Creating CVAT manifest...")

#     with open(MANIFEST_PATH, "w") as f:
#         for img in sorted(os.listdir(IMAGE_DIR)):
#             if img.lower().endswith((".jpg", ".jpeg", ".png")):
#                 f.write(json.dumps({"name": img}) + "\n")

#     print(f"✅ Manifest saved → {MANIFEST_PATH}")

# # =========================================================
# # POLYGON-TIGHT CROPPING (READS COCO)
# # =========================================================
# def crop_from_coco():
#     print("✂️ Polygon-tight cropping...")

#     if not os.path.exists(COCO_JSON):
#         raise FileNotFoundError(
#             f"❌ COCO file not found.\n"
#             f"Expected at: {COCO_JSON}\n"
#             f"👉 Run YOLO step first."
#         )

#     coco = COCO(COCO_JSON)

#     for img_id in tqdm(coco.getImgIds()):
#         img_info = coco.loadImgs(img_id)[0]
#         img_path = os.path.join(IMAGE_DIR, img_info["file_name"])
#         img = cv2.imread(img_path)

#         if img is None:
#             continue

#         H, W = img.shape[:2]
#         anns = coco.loadAnns(coco.getAnnIds(imgIds=img_id))

#         for idx, ann in enumerate(anns):
#             xs, ys = [], []
#             for poly in ann["segmentation"]:
#                 xs.extend(poly[0::2])
#                 ys.extend(poly[1::2])

#             if not xs:
#                 continue

#             x1, x2 = int(min(xs)), int(max(xs))
#             y1, y2 = int(min(ys)), int(max(ys))

#             if (x2 - x1) * (y2 - y1) < MIN_AREA:
#                 continue

#             px = int((x2 - x1) * PAD_RATIO)
#             py = int((y2 - y1) * PAD_RATIO)

#             x1, y1 = max(0, x1 - px), max(0, y1 - py)
#             x2, y2 = min(W, x2 + px), min(H, y2 + py)

#             crop = img[y1:y2, x1:x2]
#             if crop.size == 0:
#                 continue

#             out_dir = os.path.join(CROP_DIR, CLASS_NAME)
#             os.makedirs(out_dir, exist_ok=True)

#             out_name = f"{os.path.splitext(img_info['file_name'])[0]}_obj{idx}.jpg"
#             cv2.imwrite(os.path.join(out_dir, out_name), crop)

#     print("✅ Cropping completed")

# # =========================================================
# # MAIN
# # =========================================================
# if __name__ == "__main__":
#     run_yolo_and_create_coco()
#     create_cvat_manifest()
#     crop_from_coco()





import os
import json
import time
import cv2
import numpy as np
from ultralytics import YOLO
from pycocotools.coco import COCO
from tqdm import tqdm

# =========================================================
# PATH SETUP (ABSOLUTE & PIPELINE-SAFE)
# =========================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_DIR = "/media/wi/ssd_hub/Avinash_work/downloaded_images_v10"
OUTPUT_DIR = "/media/wi/ssd_hub/output_v8"

CROP_DIR       = os.path.join(OUTPUT_DIR, "cropped_by_label_polygon")
COCO_JSON      = os.path.join(OUTPUT_DIR, "coco.json")
MANIFEST_PATH  = os.path.join(OUTPUT_DIR, "manifest.jsonl")

# Intermediate streaming files (avoid OOM)
IMAGES_JSONL   = os.path.join(OUTPUT_DIR, "coco_images.jsonl")
ANNS_JSONL     = os.path.join(OUTPUT_DIR, "coco_anns.jsonl")

MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260205_162236/weights/best.pt"

CONF       = 0.20
MIN_AREA   = 200
PAD_RATIO  = 0.05
CLASS_NAME = "yolo_object"

os.makedirs(CROP_DIR, exist_ok=True)

# =========================================================
# UTILS
# =========================================================
def polygon_area(x, y):
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))

def is_valid_image(img_path):
    """Returns True if file exists, is non-empty, and OpenCV can decode it."""
    try:
        raw = np.fromfile(img_path, dtype=np.uint8)
        if raw.size == 0:
            return False
        return cv2.imdecode(raw, cv2.IMREAD_COLOR) is not None
    except Exception:
        return False

# =========================================================
# STEP 0 — SCAN & DELETE CORRUPTED IMAGES
# =========================================================
def delete_corrupted_images():
    print("🔍 Scanning for corrupted images...")

    images = sorted(
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )

    corrupted = []
    for fname in tqdm(images, desc="Scanning"):
        if not is_valid_image(os.path.join(IMAGE_DIR, fname)):
            corrupted.append(fname)

    if not corrupted:
        print("✅ No corrupted images found.\n")
        return

    print(f"\n❌ Found {len(corrupted)} corrupted files:")
    for f in corrupted:
        print(f"   {f}")

    confirm = input(f"\n⚠️  Delete all {len(corrupted)} corrupted files? [y/N]: ").strip().lower()
    if confirm == "y":
        for f in corrupted:
            os.remove(os.path.join(IMAGE_DIR, f))
            print(f"🗑️  Deleted: {f}")
        print(f"✅ Deleted {len(corrupted)} corrupted files.\n")
    else:
        print("⏭️  Skipping deletion. They will be skipped during YOLO processing.\n")

# =========================================================
# STEP 1 — YOLO → COCO  (streaming writes + resume)
# =========================================================
def run_yolo_and_create_coco():
    print("🚀 Running YOLOv8 segmentation...")
    model = YOLO(MODEL_PATH)

    # ── Resume logic ──────────────────────────────────────
    if os.path.exists(IMAGES_JSONL):
        print("🔄 Resuming from existing progress...")

        processed = set()
        img_id = 0
        with open(IMAGES_JSONL) as f:
            for line in f:
                if line.strip():
                    d = json.loads(line)
                    processed.add(d["file_name"])
                    img_id = max(img_id, d["id"])
        img_id += 1  # next id

        ann_id = 0
        with open(ANNS_JSONL) as f:
            for line in f:
                if line.strip():
                    ann_id = max(ann_id, json.loads(line)["id"])
        ann_id += 1  # next id

        print(f"   ✅ Already processed : {len(processed)} images")
    else:
        processed = set()
        img_id    = 0
        ann_id    = 1
    # ──────────────────────────────────────────────────────

    all_images = sorted(
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )
    remaining = [f for f in all_images if f not in processed]

    print(f"   📂 Total images  : {len(all_images)}")
    print(f"   ⏭️  Remaining     : {len(remaining)}\n")

    start   = time.time()
    count   = 0
    skipped = 0

    # ── Stream directly to disk — zero RAM accumulation ───
    img_f = open(IMAGES_JSONL, "a")
    ann_f = open(ANNS_JSONL,   "a")

    try:
        for fname in remaining:
            img_path = os.path.join(IMAGE_DIR, fname)

            # Skip guard — corrupted / unreadable
            if not is_valid_image(img_path):
                print(f"⚠️  Skipping corrupted: {fname}")
                skipped += 1
                continue

            try:
                result = model(img_path, conf=CONF, verbose=False)[0]
            except Exception as e:
                print(f"⚠️  YOLO failed on {fname}: {e} — skipping.")
                skipped += 1
                continue

            h, w = result.orig_shape

            # Write image entry to disk immediately
            img_f.write(json.dumps({
                "id":        img_id,
                "file_name": fname,
                "width":     w,
                "height":    h
            }) + "\n")
            img_f.flush()

            # Write annotations to disk immediately
            if result.masks is not None:
                for poly in result.masks.xy:
                    poly = np.asarray(poly)
                    if poly.shape[0] < 3:
                        continue

                    area = polygon_area(poly[:, 0], poly[:, 1])

                    ann_f.write(json.dumps({
                        "id":           ann_id,
                        "image_id":     img_id,
                        "category_id":  1,
                        "segmentation": [poly.flatten().tolist()],
                        "area":         float(area),
                        "iscrowd":      0
                    }) + "\n")
                    ann_f.flush()
                    ann_id += 1

            img_id += 1
            count  += 1

            if count % 10 == 0:
                elapsed = time.time() - start
                print(f"⏳ +{count} new | total {img_id}/{len(all_images)} | "
                      f"{elapsed/count:.2f}s/img | skipped {skipped}")

    finally:
        img_f.close()
        ann_f.close()

    print(f"\n✅ Streaming done — merging into final coco.json...")
    _merge_jsonl_to_coco()
    print(f"✅ COCO saved → {COCO_JSON}")
    print(f"   Processed : {count} | Skipped : {skipped}\n")


def _merge_jsonl_to_coco():
    """Merge coco_images.jsonl + coco_anns.jsonl → coco.json (done once at end)."""
    images, anns = [], []

    with open(IMAGES_JSONL) as f:
        for line in f:
            if line.strip():
                images.append(json.loads(line))

    with open(ANNS_JSONL) as f:
        for line in f:
            if line.strip():
                anns.append(json.loads(line))

    with open(COCO_JSON, "w") as f:
        json.dump({
            "images":      images,
            "annotations": anns,
            "categories":  [{"id": 1, "name": CLASS_NAME}]
        }, f, indent=2)

# =========================================================
# STEP 2 — CVAT MANIFEST
# =========================================================
def create_cvat_manifest():
    print("📄 Creating CVAT manifest...")

    with open(MANIFEST_PATH, "w") as f:
        for img in sorted(os.listdir(IMAGE_DIR)):
            if img.lower().endswith((".jpg", ".jpeg", ".png")):
                f.write(json.dumps({"name": img}) + "\n")

    print(f"✅ Manifest saved → {MANIFEST_PATH}\n")

# =========================================================
# STEP 3 — POLYGON-TIGHT CROPPING  (reads coco.json)
# =========================================================
def crop_from_coco():
    print("✂️  Polygon-tight cropping...")

    if not os.path.exists(COCO_JSON):
        raise FileNotFoundError(
            f"❌ COCO file not found.\n"
            f"Expected at: {COCO_JSON}\n"
            f"👉 Run YOLO step first."
        )

    coco = COCO(COCO_JSON)

    for img_id in tqdm(coco.getImgIds()):
        img_info = coco.loadImgs(img_id)[0]
        img_path = os.path.join(IMAGE_DIR, img_info["file_name"])
        img      = cv2.imread(img_path)

        if img is None:
            continue

        H, W = img.shape[:2]
        anns  = coco.loadAnns(coco.getAnnIds(imgIds=img_id))

        for idx, ann in enumerate(anns):
            xs, ys = [], []
            for poly in ann["segmentation"]:
                xs.extend(poly[0::2])
                ys.extend(poly[1::2])

            if not xs:
                continue

            x1, x2 = int(min(xs)), int(max(xs))
            y1, y2 = int(min(ys)), int(max(ys))

            if (x2 - x1) * (y2 - y1) < MIN_AREA:
                continue

            px = int((x2 - x1) * PAD_RATIO)
            py = int((y2 - y1) * PAD_RATIO)

            x1, y1 = max(0, x1 - px), max(0, y1 - py)
            x2, y2 = min(W, x2 + px), min(H, y2 + py)

            crop = img[y1:y2, x1:x2]
            if crop.size == 0:
                continue

            out_dir = os.path.join(CROP_DIR, CLASS_NAME)
            os.makedirs(out_dir, exist_ok=True)

            out_name = f"{os.path.splitext(img_info['file_name'])[0]}_obj{idx}.jpg"
            cv2.imwrite(os.path.join(out_dir, out_name), crop)

    print("✅ Cropping completed\n")

# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    delete_corrupted_images()   # Step 0 — scan + optionally delete bad files
    run_yolo_and_create_coco()  # Step 1 — YOLO → stream to .jsonl → merge to coco.json
    create_cvat_manifest()      # Step 2 — CVAT manifest
    crop_from_coco()            # Step 3 — polygon-tight crops