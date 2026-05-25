import os
import cv2
import json
import numpy as np
import torch
import multiprocessing as mp
from ultralytics import SAM

# =========================
# USER CONFIG
# =========================
INPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2"
MODEL_NAME = "sam2.1_l.pt"
NUM_WORKERS = 1  # ⚠️ Keep low (1–2) for single GPU

# =========================
# ROI CONFIGS (AUTHORITATIVE)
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
# AUTO-DETECT VISION BOX
# =========================
def detect_vision_box(path: str) -> str:
    path = path.lower()
    if "umbergaum_1" in path:
        return "Umbergaum_1"
    if "umbergaum_2" in path:
        return "Umbergaum_2"
    raise RuntimeError(
        "Cannot detect vision box from path.\n"
        "Expected 'Umbergaum_1' or 'Umbergaum_2' in INPUT_DIR."
    )

# =========================
# MASK → POLYGONS (COCO)
# =========================
def mask_to_polygons(binary_mask: np.ndarray):
    binary_mask = (binary_mask.astype(np.uint8) * 255)
    contours, _ = cv2.findContours(
        binary_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    polygons = []
    for cnt in contours:
        if len(cnt) < 3:
            continue
        poly = cnt.squeeze(1).flatten().tolist()
        if len(poly) >= 6:
            polygons.append(poly)
    return polygons

# =========================
# WORKER PROCESS
# =========================
def sam_worker(
    gpu_id: int,
    task_queue: mp.Queue,
    result_queue: mp.Queue,
    roi: dict
):
    torch.cuda.set_device(gpu_id)

    model = SAM(MODEL_NAME)

    while True:
        task = task_queue.get()
        if task is None:
            break

        img_id, img_path = task

        img = cv2.imread(img_path)
        if img is None:
            result_queue.put((img_id, img_path, []))
            continue

        h, w = img.shape[:2]
        rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

        results = model(img, verbose=False)

        annotations = []

        if results[0].masks is not None:
            masks = results[0].masks.data.cpu().numpy()

            for m in masks:
                roi_mask = np.zeros((h, w), dtype=np.uint8)
                roi_mask[ry:ry+rh, rx:rx+rw] = m[ry:ry+rh, rx:rx+rw]

                if roi_mask.sum() == 0:
                    continue

                polygons = mask_to_polygons(roi_mask)
                if polygons:
                    annotations.append({
                        "segmentation": polygons,
                        "area": int(np.sum(roi_mask))
                    })

        result_queue.put((img_id, img_path, annotations))

# =========================
# MAIN PIPELINE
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

    print(f"✅ Vision box detected: {vision_box}")
    print(f"✅ Using ROI: {roi}")
    print(f"✅ Images found: {len(images)}")

    # ---------- Output path ----------
    annotation_dir = os.path.join(INPUT_DIR, "annotations")
    os.makedirs(annotation_dir, exist_ok=True)
    coco_out = os.path.join(annotation_dir, "coco.json")

    # ---------- Multiprocessing setup ----------
    ctx = mp.get_context("spawn")
    task_queue = ctx.Queue()
    result_queue = ctx.Queue()

    workers = []
    for i in range(NUM_WORKERS):
        p = ctx.Process(
            target=sam_worker,
            args=(0, task_queue, result_queue, roi)  # GPU 0
        )
        p.start()
        workers.append(p)

    for img_id, fname in enumerate(images):
        task_queue.put((img_id, os.path.join(INPUT_DIR, fname)))

    for _ in workers:
        task_queue.put(None)

    # ---------- COCO structure ----------
    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    ann_id = 1

    # ---------- Collect results ----------
    for _ in images:
        img_id, img_path, anns = result_queue.get()
        img = cv2.imread(img_path)
        h, w = img.shape[:2]

        coco["images"].append({
            "id": img_id,
            "file_name": os.path.basename(img_path),
            "width": w,
            "height": h
        })

        for ann in anns:
            coco["annotations"].append({
                "id": ann_id,
                "image_id": img_id,
                "category_id": 1,
                "segmentation": ann["segmentation"],
                "area": ann["area"],
                "iscrowd": 0
            })
            ann_id += 1

    for p in workers:
        p.join()

    # ---------- Save COCO ----------
    with open(coco_out, "w") as f:
        json.dump(coco, f, indent=2)

    print("\n✅ COCO saved successfully")
    print(f"📄 Path: {coco_out}")
    print(f"🖼 Images: {len(coco['images'])}")
    print(f"🧩 Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY POINT
# =========================
if __name__ == "__main__":
    main()
