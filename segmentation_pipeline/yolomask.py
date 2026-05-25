import os
import json
import time
import numpy as np
import cv2
from ultralytics import YOLO

# =========================
# CONFIG
# =========================
IMAGE_DIR = "data/downloaded_images"
MODEL_PATH = "best.pt"   # 🔴 CHANGE THIS
CONF = 0.25

# =========================
# HELPERS
# =========================
def polygon_area(x, y):
    """Shoelace formula"""
    return 0.5 * abs(
        np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))
    )

# =========================
# MAIN
# =========================
def main():
    images = sorted([
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ])

    if not images:
        raise RuntimeError("No images found")

    print(f"✅ Images found: {len(images)}")
    print("🚀 Loading YOLOv8 segmentation model...")

    model = YOLO(MODEL_PATH)

    # -------------------------
    # OUTPUT DIRS
    # -------------------------
    base_dir = os.path.dirname(IMAGE_DIR)
    output_dir = os.path.join(base_dir, "output")
    vis_dir = os.path.join(output_dir, "yolo_vis")

    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(vis_dir, exist_ok=True)

    coco_path = os.path.join(output_dir, "coco.json")

    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    ann_id = 1
    img_id = 0
    start = time.time()

    print("🚀 Starting auto-masking...")

    for fname in images:
        img_path = os.path.join(IMAGE_DIR, fname)

        results = model(
            img_path,
            conf=CONF,
            verbose=False
        )

        r = results[0]
        h, w = r.orig_shape

        coco["images"].append({
            "id": img_id,
            "file_name": fname,
            "width": w,
            "height": h
        })

        # -------------------------
        # SAVE VISUALIZATION
        # -------------------------
        vis_img = r.plot()  # YOLO overlay image
        cv2.imwrite(
            os.path.join(vis_dir, fname),
            vis_img
        )

        # -------------------------
        # SAVE MASK POLYGONS
        # -------------------------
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
            avg = (time.time() - start) / img_id
            print(f"⏳ {img_id}/{len(images)} | {avg:.2f}s/img")

    # -------------------------
    # SAVE COCO
    # -------------------------
    with open(coco_path, "w") as f:
        json.dump(coco, f, indent=2)

    print("\n✅ DONE")
    print(f"📄 COCO saved : {coco_path}")
    print(f"🖼 Images     : {len(coco['images'])}")
    print(f"🧩 Masks      : {len(coco['annotations'])}")
    print(f"🎨 YOLO vis   : {vis_dir}")

# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    main()
