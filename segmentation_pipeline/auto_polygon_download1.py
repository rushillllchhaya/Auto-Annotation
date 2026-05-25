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
BASE_DIR = os.path.join(SCRIPT_DIR, "auto_annotation_pipeline")

IMAGE_DIR = "/media/wi/ssd_hub/Avinash_work/downloaded_images_v10"
OUTPUT_DIR = "/media/wi/ssd_hub/output_v8"

CROP_DIR = os.path.join(OUTPUT_DIR, "cropped_by_label_polygon")
COCO_JSON = os.path.join(OUTPUT_DIR, "coco.json")
MANIFEST_PATH = os.path.join(OUTPUT_DIR, "manifest.jsonl")

MODEL_PATH = "/home/wi/Avinash_Works/waste-masknet/outputs/runs/yolov8m-seg_seg_20260217_123427/weights/best.pt"

CONF = 0.20
MIN_AREA = 200
PAD_RATIO = 0.05
CLASS_NAME = "yolo_object"
CHECKPOINT_EVERY = 500  # save coco.json every N images

os.makedirs(CROP_DIR, exist_ok=True)

# =========================================================
# UTILS
# =========================================================
def polygon_area(x, y):
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))

def is_valid_image(img_path):
    """Returns True if file is readable and decodable by OpenCV."""
    try:
        raw = np.fromfile(img_path, dtype=np.uint8)
        if raw.size == 0:
            return False
        img = cv2.imdecode(raw, cv2.IMREAD_COLOR)
        return img is not None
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
        img_path = os.path.join(IMAGE_DIR, fname)
        if not is_valid_image(img_path):
            corrupted.append(img_path)

    if not corrupted:
        print("✅ No corrupted images found.")
        return

    print(f"\n❌ Found {len(corrupted)} corrupted files:")
    for p in corrupted:
        print(f"   {p}")

    confirm = input(f"\n⚠️  Delete all {len(corrupted)} corrupted files? [y/N]: ").strip().lower()
    if confirm == "y":
        for p in corrupted:
            os.remove(p)
            print(f"🗑️  Deleted: {p}")
        print(f"✅ Deleted {len(corrupted)} corrupted files.")
    else:
        print("⏭️  Skipping deletion. Corrupted files will be skipped during YOLO processing.")

# =========================================================
# YOLO → COCO CREATION  (with resume + skip guard)
# =========================================================
def run_yolo_and_create_coco():
    print("\n🚀 Running YOLOv8 segmentation...")
    model = YOLO(MODEL_PATH)

    # ── Resume logic ──────────────────────────────────────
    if os.path.exists(COCO_JSON):
        print(f"🔄 Existing COCO JSON found — resuming...")
        with open(COCO_JSON) as f:
            coco = json.load(f)
        processed = {img["file_name"] for img in coco["images"]}
        ann_id = max((a["id"] for a in coco["annotations"]), default=0) + 1
        img_id = max((i["id"] for i in coco["images"]), default=-1) + 1
        print(f"   ✅ Already processed: {len(processed)} images — skipping these.")
    else:
        coco = {
            "images": [],
            "annotations": [],
            "categories": [{"id": 1, "name": CLASS_NAME}]
        }
        processed = set()
        ann_id = 1
        img_id = 0
    # ──────────────────────────────────────────────────────

    all_images = sorted(
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )
    remaining = [f for f in all_images if f not in processed]
    print(f"   📂 Total images : {len(all_images)}")
    print(f"   ⏭️  Remaining    : {len(remaining)}\n")

    start = time.time()
    count = 0
    skipped = 0

    for fname in remaining:
        img_path = os.path.join(IMAGE_DIR, fname)

        # ── Skip guard: corrupted / unreadable ────────────
        if not is_valid_image(img_path):
            print(f"⚠️  Skipping corrupted: {fname}")
            skipped += 1
            continue
        # ──────────────────────────────────────────────────

        try:
            result = model(img_path, conf=CONF, verbose=False)[0]
        except Exception as e:
            print(f"⚠️  YOLO failed on {fname}: {e} — skipping.")
            skipped += 1
            continue

        h, w = result.orig_shape

        coco["images"].append({
            "id": img_id,
            "file_name": fname,
            "width": w,
            "height": h
        })

        if result.masks is not None:
            for poly in result.masks.xy:
                poly = np.asarray(poly)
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
        count += 1

        # ── Progress log ──────────────────────────────────
        if count % 10 == 0:
            elapsed = time.time() - start
            print(f"⏳ +{count} new | total {img_id}/{len(all_images)} | {elapsed/count:.2f}s/img | skipped {skipped}")

        # ── Checkpoint save every N images ────────────────
        if count % CHECKPOINT_EVERY == 0:
            with open(COCO_JSON, "w") as f:
                json.dump(coco, f)
            print(f"💾 Checkpoint saved at {img_id} images.")
        # ──────────────────────────────────────────────────

    # Final save
    with open(COCO_JSON, "w") as f:
        json.dump(coco, f, indent=2)

    print(f"\n✅ COCO annotations saved → {COCO_JSON}")
    print(f"   Processed : {count} | Skipped : {skipped} | Total annotations : {len(coco['annotations'])}")

# =========================================================
# CVAT MANIFEST
# =========================================================
def create_cvat_manifest():
    print("\n📄 Creating CVAT manifest...")

    with open(MANIFEST_PATH, "w") as f:
        for img in sorted(os.listdir(IMAGE_DIR)):
            if img.lower().endswith((".jpg", ".jpeg", ".png")):
                f.write(json.dumps({"name": img}) + "\n")

    print(f"✅ Manifest saved → {MANIFEST_PATH}")

# =========================================================
# POLYGON-TIGHT CROPPING (READS COCO)
# =========================================================
def crop_from_coco():
    print("\n✂️  Polygon-tight cropping...")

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
        img = cv2.imread(img_path)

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

    print("✅ Cropping completed")

# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    delete_corrupted_images()   # Step 0: scan + optionally delete bad files
    run_yolo_and_create_coco()  # Step 1: YOLO → COCO (with resume + skip guard)
    create_cvat_manifest()      # Step 2: CVAT manifest
    crop_from_coco()            # Step 3: polygon-tight crops