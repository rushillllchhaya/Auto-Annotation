# import os
# import json
# import time
# import boto3
# import cv2
# import numpy as np
# from datetime import datetime, timezone
# from ultralytics import YOLO
# from pycocotools.coco import COCO
# from tqdm import tqdm

# # =========================================================
# # CONFIG
# # =========================================================
# BUCKET = "wi-dataset"
# PREFIXES = [
#     "IN-UMBERGAUM-LP-24-09-2025-VU0001/images/",
#     "IN-UMBERGAUM-LP-24-09-2025-VU0002/images/",
#     "IN-UMBERGAUM-LP-24-09-2025-VU0003/images/"
# ]

# BASE_DIR = "/media/wi/ssd_hub/Avinash_work"
# IMAGE_DIR = f"{BASE_DIR}/downloaded_images_v5"
# OUTPUT_DIR = f"{BASE_DIR}/output_v4"
# VIS_DIR = f"{OUTPUT_DIR}/yolo_vis"
# CROP_DIR = f"{OUTPUT_DIR}/cropped_by_label_polygon"
# COCO_JSON = f"{OUTPUT_DIR}/coco.json"
# MANIFEST_PATH = f"{OUTPUT_DIR}/manifest.jsonl"

# MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260205_162236/weights/best.pt"
# CONF = 0.20
# MIN_AREA = 200
# PAD_RATIO = 0.05
# CLASS_NAME = "yolo_object"

# os.makedirs(IMAGE_DIR, exist_ok=True)
# os.makedirs(VIS_DIR, exist_ok=True)
# os.makedirs(CROP_DIR, exist_ok=True)

# # =========================================================
# # USER DATE INPUT
# # =========================================================
# def get_date_range():
#     start = input("Enter start date (YYYY-MM-DD): ").strip()
#     end = input("Enter end date   (YYYY-MM-DD): ").strip()

#     start_dt = datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc)
#     end_dt = datetime.strptime(end, "%Y-%m-%d").replace(
#         hour=23, minute=59, second=59, tzinfo=timezone.utc
#     )

#     return start_dt, end_dt


# # =========================================================
# # UTILS
# # =========================================================
# def polygon_area(x, y):
#     return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


# # =========================================================
# # S3 DOWNLOAD WITH DATE FILTER
# # =========================================================
# def download_images(start_dt, end_dt):
#     print("📥 Downloading images from S3...")
#     # s3 = boto3.client("s3")
#     s3 = boto3.client("s3", region_name="ap-south-1")

#     paginator = s3.get_paginator("list_objects_v2")

#     downloaded = 0
#     skipped = 0

#     for prefix in PREFIXES:
#         for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
#             for obj in page.get("Contents", []):

#                 last_modified = obj["LastModified"]

#                 if not (start_dt <= last_modified <= end_dt):
#                     skipped += 1
#                     continue

#                 key = obj["Key"]
#                 fname = os.path.basename(key)

#                 if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
#                     continue

#                 out_path = os.path.join(IMAGE_DIR, fname)
#                 if os.path.exists(out_path):
#                     continue

#                 s3.download_file(BUCKET, key, out_path)
#                 downloaded += 1

#     print(f"✅ Downloaded: {downloaded} | Skipped by date: {skipped}")


# # =========================================================
# # YOLO → COCO POLYGON
# # =========================================================
# def run_yolo_and_create_coco():
#     print("🚀 Running YOLO segmentation...")
#     model = YOLO(MODEL_PATH)

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id": 1, "name": CLASS_NAME}]
#     }

#     ann_id = 1
#     img_id = 0
#     start = time.time()

#     images = sorted(f for f in os.listdir(IMAGE_DIR)
#                     if f.lower().endswith((".jpg", ".jpeg", ".png")))

#     for fname in images:
#         img_path = os.path.join(IMAGE_DIR, fname)
#         r = model(img_path, conf=CONF, verbose=False)[0]

#         h, w = r.orig_shape

#         coco["images"].append({
#             "id": img_id,
#             "file_name": fname,
#             "width": w,
#             "height": h
#         })

#         cv2.imwrite(os.path.join(VIS_DIR, fname), r.plot())

#         if r.masks is not None:
#             for poly in r.masks.xy:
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

#     print("✅ COCO polygon saved")


# # =========================================================
# # CVAT MANIFEST GENERATION
# # =========================================================
# def create_cvat_manifest():
#     print("📄 Creating CVAT manifest...")
#     images = sorted(os.listdir(IMAGE_DIR))

#     with open(MANIFEST_PATH, "w") as f:
#         for img in images:
#             if img.lower().endswith((".jpg", ".jpeg", ".png")):
#                 f.write(json.dumps({"name": img}) + "\n")

#     print(f"✅ CVAT manifest saved: {MANIFEST_PATH}")


# # =========================================================
# # POLYGON-TIGHT CROPPING
# # =========================================================
# def crop_from_coco():
#     print("✂️ Polygon-tight cropping...")
#     coco = COCO(COCO_JSON)

#     for img_id in tqdm(coco.getImgIds()):
#         img_info = coco.loadImgs(img_id)[0]
#         img = cv2.imread(os.path.join(IMAGE_DIR, img_info["file_name"]))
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

#     print("✅ Cropping done")


# # =========================================================
# # MAIN
# # =========================================================
# if __name__ == "__main__":
#     start_dt, end_dt = get_date_range()
#     download_images(start_dt, end_dt)
#     run_yolo_and_create_coco()
#     create_cvat_manifest()
#     crop_from_coco()
# # --------------------------------------------------



import os
import json
import time
import boto3
import cv2
import numpy as np
from datetime import datetime, timezone
from ultralytics import YOLO
from pycocotools.coco import COCO
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from botocore.config import Config

# =========================================================
# CONFIG
# =========================================================
BUCKET = "wi-dataset"
PREFIXES = [
    "IN-UMBERGAUM-LP-24-09-2025-VU0001/images/",
    "IN-UMBERGAUM-LP-24-09-2025-VU0002/images/",
    "IN-UMBERGAUM-LP-24-09-2025-VU0003/images/"
]

BASE_DIR = "/media/wi/ssd_hub/Avinash_work"
IMAGE_DIR = f"{BASE_DIR}/downloaded_images_v10"
OUTPUT_DIR = f"{BASE_DIR}/output_v6"
VIS_DIR = f"{OUTPUT_DIR}/yolo_vis"
CROP_DIR = f"{OUTPUT_DIR}/cropped_by_label_polygon"
COCO_JSON = f"{OUTPUT_DIR}/coco.json"
MANIFEST_PATH = f"{OUTPUT_DIR}/manifest.jsonl"

MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260205_162236/weights/best.pt"
CONF = 0.20
MIN_AREA = 200
PAD_RATIO = 0.05
CLASS_NAME = "yolo_object"

# Parallel download settings
MAX_WORKERS = 24
MAX_RETRIES = 3
RETRY_DELAY = 2

os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(VIS_DIR, exist_ok=True)
os.makedirs(CROP_DIR, exist_ok=True)

# =========================================================
# USER DATE INPUT
# =========================================================
def get_date_range():
    start = input("Enter start date (YYYY-MM-DD): ").strip()
    end = input("Enter end date   (YYYY-MM-DD): ").strip()

    start_dt = datetime.strptime(start, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    end_dt = datetime.strptime(end, "%Y-%m-%d").replace(
        hour=23, minute=59, second=59, tzinfo=timezone.utc
    )

    return start_dt, end_dt


# =========================================================
# UTILS
# =========================================================
def polygon_area(x, y):
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


# =========================================================
# PARALLEL S3 DOWNLOAD
# =========================================================
def create_s3_client():
    return boto3.client(
        "s3",
        region_name="ap-south-1",
        config=Config(
            retries={"max_attempts": 5, "mode": "standard"},
            max_pool_connections=MAX_WORKERS
        )
    )


def download_single(key_out_tuple):
    key, out_path = key_out_tuple
    s3 = create_s3_client()

    for attempt in range(MAX_RETRIES):
        try:
            s3.download_file(BUCKET, key, out_path)
            return True
        except Exception as e:
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
            else:
                print(f"❌ Failed: {key} | {e}")
                return False


def download_images(start_dt, end_dt):
    print("📥 Scanning S3 for images...")

    s3 = create_s3_client()
    paginator = s3.get_paginator("list_objects_v2")

    files_to_download = []

    # Step 1: Scan S3
    for prefix in PREFIXES:
        for page in paginator.paginate(Bucket=BUCKET, Prefix=prefix):
            for obj in page.get("Contents", []):

                last_modified = obj["LastModified"]

                if not (start_dt <= last_modified <= end_dt):
                    continue

                key = obj["Key"]
                fname = os.path.basename(key)

                if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue

                out_path = os.path.join(IMAGE_DIR, fname)

                if os.path.exists(out_path):
                    continue

                files_to_download.append((key, out_path))

    total = len(files_to_download)
    print(f"📦 Files to download: {total}")

    if total == 0:
        print("✅ Nothing to download")
        return

    # Step 2: Parallel download
    downloaded = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(download_single, item)
            for item in files_to_download
        ]

        for f in tqdm(as_completed(futures), total=total):
            if f.result():
                downloaded += 1

    print(f"✅ Downloaded: {downloaded}/{total}")


# =========================================================
# YOLO → COCO POLYGON
# =========================================================
def run_yolo_and_create_coco():
    print("🚀 Running YOLO segmentation...")
    model = YOLO(MODEL_PATH)

    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": CLASS_NAME}]
    }

    ann_id = 1
    img_id = 0
    start = time.time()

    images = sorted(f for f in os.listdir(IMAGE_DIR)
                    if f.lower().endswith((".jpg", ".jpeg", ".png")))

    for fname in images:
        img_path = os.path.join(IMAGE_DIR, fname)
        r = model(img_path, conf=CONF, verbose=False)[0]

        h, w = r.orig_shape

        coco["images"].append({
            "id": img_id,
            "file_name": fname,
            "width": w,
            "height": h
        })

        cv2.imwrite(os.path.join(VIS_DIR, fname), r.plot())

        if r.masks is not None:
            for poly in r.masks.xy:
                poly = np.array(poly)
                if poly.shape[0] < 3:
                    continue

                area = polygon_area(poly[:, 0], poly[:, 1])

                coco["annotations"].append({
                    "id": ann_id,
                    "image_id": img_id,
                    "category_id": 1,
                    "segmentation": [poly.flatten().tolist()],
                    "area": float(area),
                    "iscrowd": 0
                })
                ann_id += 1

        img_id += 1

        if img_id % 10 == 0:
            print(f"⏳ {img_id}/{len(images)} | {(time.time()-start)/img_id:.2f}s/img")

    with open(COCO_JSON, "w") as f:
        json.dump(coco, f, indent=2)

    print("✅ COCO polygon saved")


# =========================================================
# CVAT MANIFEST
# =========================================================
def create_cvat_manifest():
    print("📄 Creating CVAT manifest...")
    images = sorted(os.listdir(IMAGE_DIR))

    with open(MANIFEST_PATH, "w") as f:
        for img in images:
            if img.lower().endswith((".jpg", ".jpeg", ".png")):
                f.write(json.dumps({"name": img}) + "\n")

    print(f"✅ CVAT manifest saved: {MANIFEST_PATH}")


# =========================================================
# POLYGON-TIGHT CROPPING
# =========================================================
def crop_from_coco():
    print("✂️ Polygon-tight cropping...")
    coco = COCO(COCO_JSON)

    for img_id in tqdm(coco.getImgIds()):
        img_info = coco.loadImgs(img_id)[0]
        img = cv2.imread(os.path.join(IMAGE_DIR, img_info["file_name"]))
        if img is None:
            continue

        H, W = img.shape[:2]
        anns = coco.loadAnns(coco.getAnnIds(imgIds=img_id))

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

    print("✅ Cropping done")


# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    start_dt, end_dt = get_date_range()
    download_images(start_dt, end_dt)
    run_yolo_and_create_coco()
    create_cvat_manifest()
    crop_from_coco()
