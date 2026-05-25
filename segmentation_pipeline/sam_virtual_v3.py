import os
import cv2
import json
import time
import numpy as np
from ultralytics import SAM

# =========================
# CONFIG
# =========================
INPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2"
MODEL_NAME = "sam2.1_l.pt"

# =========================
# ROI CONFIGS
# =========================
ROI_CONFIGS = {
    "Umbergaum_1": {
        "x": 194,
        "y": 10,
        "w": 1472,
        "h": 993
    },
    "Umbergaum_2": {
        "x": 384,
        "y": 17,
        "w": 1355,
        "h": 986
    }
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

    # ---------- Detect vision box ----------
    vision_box = detect_vision_box(INPUT_DIR)
    roi = ROI_CONFIGS[vision_box]
    rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

    print(f"✅ Vision box: {vision_box}")
    print(f"✅ ROI: {roi}")
    print(f"✅ Images found: {len(images)}")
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
    start_time = time.time()

    print("🚀 Starting inference...")

    for idx, fname in enumerate(images):
        img_path = os.path.join(INPUT_DIR, fname)
        img = cv2.imread(img_path)

        if img is None:
            continue

        h, w = img.shape[:2]

        results = model(img, verbose=False)

        coco["images"].append({
            "id": idx,
            "file_name": fname,
            "width": w,
            "height": h
        })

        if results[0].masks is not None:
            masks = results[0].masks.data.cpu().numpy()

            for m in masks:
                roi_mask = np.zeros((h, w), dtype=np.uint8)
                roi_mask[ry:ry+rh, rx:rx+rw] = m[ry:ry+rh, rx:rx+rw]

                if roi_mask.sum() == 0:
                    continue

                polygons = mask_to_polygons(roi_mask)
                if polygons:
                    coco["annotations"].append({
                        "id": ann_id,
                        "image_id": idx,
                        "category_id": 1,
                        "segmentation": polygons,
                        "area": int(np.sum(roi_mask)),
                        "iscrowd": 0
                    })
                    ann_id += 1

        # ---------- Progress ----------
        if (idx + 1) % 10 == 0 or (idx + 1) == len(images):
            elapsed = time.time() - start_time
            avg = elapsed / (idx + 1)
            eta = avg * (len(images) - idx - 1)

            print(
                f"⏳ {idx+1}/{len(images)} | "
                f"{avg:.2f}s/img | "
                f"ETA {eta/60:.1f} min"
            )

    with open(coco_out, "w") as f:
        json.dump(coco, f, indent=2)

    print("\n✅ DONE")
    print(f"📄 COCO saved at: {coco_out}")
    print(f"🖼 Images: {len(coco['images'])}")
    print(f"🧩 Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    main()
