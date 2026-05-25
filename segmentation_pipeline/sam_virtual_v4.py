# /home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/images
# /home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/images

import os
import cv2
import json
import time
import numpy as np
from ultralytics import SAM

# =========================
# CONFIG
# =========================
INPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/images"
MODEL_NAME = "sam2.1_l.pt"
BATCH_SIZE = 1

# =========================
# ROI CONFIGS (HORIZONTAL ONLY)
# =========================
ROI_CONFIGS = {
    "Umbergaum_1": {"x": 194, "w": 1472},
    "Umbergaum_2": {"x": 384, "w": 1555},
}

# =========================
# HELPERS
# =========================
def detect_vision_box(path: str) -> str:
    p = path.lower()
    if "umbergaum_1" in p:
        return "Umbergaum_1"
    if "umbergaum_2" in p:
        return "Umbergaum_2"
    raise RuntimeError(
        "Cannot detect vision box from INPUT_DIR.\n"
        "Expected 'Umbergaum_1' or 'Umbergaum_2' in path."
    )

def mask_to_polygons(binary_mask: np.ndarray):
    binary_mask = (binary_mask.astype(np.uint8) * 255)
    contours, _ = cv2.findContours(
        binary_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    polygons = []
    for cnt in contours:
        if len(cnt) >= 3:
            poly = cnt.squeeze(1).flatten().tolist()
            if len(poly) >= 6:
                polygons.append(poly)
    return polygons

# =========================
# MAIN
# =========================
def main():
    if not os.path.isdir(INPUT_DIR):
        raise RuntimeError(f"Input directory not found: {INPUT_DIR}")

    images = sorted(
        f for f in os.listdir(INPUT_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )

    if not images:
        raise RuntimeError(f"No images found in {INPUT_DIR}")

    # ---------- Vision box & ROI ----------
    vision_box = detect_vision_box(INPUT_DIR)
    roi = ROI_CONFIGS[vision_box]
    rx, rw = roi["x"], roi["w"]

    print(f"✅ Vision box : {vision_box}")
    print(f"✅ ROI (X only): x={rx}, w={rw}")
    print(f"✅ Images     : {len(images)}")
    print(f"✅ Batch size : {BATCH_SIZE}")
    print("🚀 Loading SAM model...")

    model = SAM(MODEL_NAME)

    annotation_dir = os.path.join(INPUT_DIR, "annotations")
    os.makedirs(annotation_dir, exist_ok=True)
    coco_out = os.path.join(annotation_dir, "coco.json")

    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    ann_id = 1
    image_id = 0
    start_time = time.time()

    print("🚀 Starting batched inference...")

    # =========================
    # BATCH LOOP
    # =========================
    for start in range(0, len(images), BATCH_SIZE):
        batch_files = images[start:start + BATCH_SIZE]
        batch_imgs = []
        batch_meta = []

        for fname in batch_files:
            img_path = os.path.join(INPUT_DIR, fname)
            img = cv2.imread(img_path)
            if img is None:
                continue
            h, w = img.shape[:2]
            batch_imgs.append(img)
            batch_meta.append((fname, h, w))

        if not batch_imgs:
            continue

        results = model(batch_imgs, verbose=False)

        # ---------- Process batch ----------
        for i, result in enumerate(results):
            fname, h, w = batch_meta[i]

            coco["images"].append({
                "id": image_id,
                "file_name": fname,
                "width": w,
                "height": h
            })

            if result.masks is not None:
                masks = result.masks.data.cpu().numpy()

                for m in masks:
                    roi_mask = np.zeros((h, w), dtype=np.uint8)

                    # 🔑 HORIZONTAL-ONLY ROI
                    roi_mask[:, rx:rx + rw] = m[:, rx:rx + rw]

                    if roi_mask.sum() == 0:
                        continue

                    polygons = mask_to_polygons(roi_mask)
                    if not polygons:
                        continue

                    coco["annotations"].append({
                        "id": ann_id,
                        "image_id": image_id,
                        "category_id": 1,
                        "segmentation": polygons,
                        "area": int(roi_mask.sum()),
                        "iscrowd": 0
                    })
                    ann_id += 1

            image_id += 1

        # ---------- Progress ----------
        done = min(start + BATCH_SIZE, len(images))
        elapsed = time.time() - start_time
        avg = elapsed / done
        eta = avg * (len(images) - done)

        print(
            f"⏳ {done}/{len(images)} | "
            f"{avg:.2f}s/img | "
            f"ETA {eta/60:.1f} min"
        )

    # =========================
    # SAVE COCO
    # =========================
    with open(coco_out, "w") as f:
        json.dump(coco, f, indent=2)

    print("\n✅ DONE (Phase-1)")
    print(f"📄 COCO saved : {coco_out}")
    print(f"🖼 Images     : {len(coco['images'])}")
    print(f"🧩 Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    main()
