import os
import json
import time
import cv2
import numpy as np
from ultralytics import YOLO
from tqdm import tqdm

# =========================================================
# CONFIG
# =========================================================
IMAGE_DIR = "auto_annotation_pipeline/downloaded_images"
OUTPUT_DIR = "auto_annotation_pipeline/output"
COCO_JSON = os.path.join(OUTPUT_DIR, "coco_polygon.json")
VIS_DIR = os.path.join(OUTPUT_DIR, "yolo_vis_1")

MODEL_PATH = "best.pt"
CONF = 0.25
CLASS_NAME = "yolo_object"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(VIS_DIR, exist_ok=True)

# =========================================================
# UTILS
# =========================================================
def polygon_area(xs, ys):
    return 0.5 * abs(
        np.dot(xs, np.roll(ys, 1)) - np.dot(ys, np.roll(xs, 1))
    )

# =========================================================
# MAIN
# =========================================================
def main():
    print("🚀 Loading YOLO model...")
    model = YOLO(MODEL_PATH)

    coco = {
        "images": [],
        "annotations": [],
        "categories": [
            {"id": 1, "name": CLASS_NAME}
        ]
    }

    ann_id = 1
    img_id = 0
    start = time.time()

    images = sorted(
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )

    print(f"🖼 Found {len(images)} images")

    for fname in tqdm(images, desc="Segmenting"):
        img_path = os.path.join(IMAGE_DIR, fname)
        results = model(img_path, conf=CONF, verbose=False)

        if not results:
            continue

        r = results[0]
        h, w = r.orig_shape

        coco["images"].append({
            "id": img_id,
            "file_name": fname,
            "width": int(w),
            "height": int(h)
        })

        cv2.imwrite(
            os.path.join(VIS_DIR, fname),
            r.plot()
        )

        if r.masks is not None:
            for obj_idx, poly in enumerate(r.masks.xy):
                poly = np.asarray(poly, dtype=np.float32)

                # 🔒 Hard safety checks
                if poly.ndim != 2 or poly.shape[0] < 3:
                    continue

                flat = poly.flatten()
                if flat.size % 2 != 0:
                    continue

                xs = flat[0::2]
                ys = flat[1::2]

                area = polygon_area(xs, ys)

                coco["annotations"].append({
                    "id": ann_id,
                    "image_id": img_id,
                    "category_id": 1,
                    "segmentation": [flat.tolist()],
                    "area": float(area),
                    "iscrowd": 0,
                    "obj_index": obj_idx  # important for later mapping
                })

                ann_id += 1

        img_id += 1

    # 🔒 Validate JSON before writing
    json.dumps(coco)

    with open(COCO_JSON, "w") as f:
        json.dump(coco, f, indent=2)

    # 🔒 Validate after writing
    with open(COCO_JSON) as f:
        json.load(f)

    print("\n✅ DONE")
    print(f"📄 COCO polygon saved: {COCO_JSON}")
    print(f"🧩 Total images     : {len(coco['images'])}")
    print(f"🔺 Total polygons   : {len(coco['annotations'])}")
    print(f"⏱ Avg time/image   : {(time.time()-start)/max(1,len(images)):.2f}s")

# =========================================================
# ENTRY
# =========================================================
if __name__ == "__main__":
    main()
