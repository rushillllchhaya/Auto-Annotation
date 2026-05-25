# import os, cv2, json, torch
# import numpy as np
# from multiprocessing import Process, Queue
# from sam2.build_sam import build_sam2
# from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator

# IMAGE_DIR = "images/20251222"
# ROI_FILE = "roi_config.json"
# CHECKPOINT = "checkpoints/sam2_hiera_large.pt"
# COCO_OUT = "coco_output.json"
# NUM_WORKERS = 2

# def sam_worker(task_q, result_q, roi):
#     model = build_sam2("sam2_hiera_l.yaml", CHECKPOINT, device="cuda")
#     generator = SAM2AutomaticMaskGenerator(model)

#     while True:
#         item = task_q.get()
#         if item is None:
#             break

#         img_id, img_path = item
#         img = cv2.imread(img_path)
#         rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

#         x,y,w,h = roi.values()
#         roi_img = rgb[y:y+h, x:x+w]

#         masks = generator.generate(roi_img)

#         result_q.put((img_id, img_path, masks))

# def main():
#     roi = json.load(open(ROI_FILE))
#     images = sorted([f for f in os.listdir(IMAGE_DIR) if f.endswith(".jpg")])

#     task_q, result_q = Queue(), Queue()
#     workers = []

#     for _ in range(NUM_WORKERS):
#         p = Process(target=sam_worker, args=(task_q, result_q, roi))
#         p.start()
#         workers.append(p)

#     for i, img in enumerate(images):
#         task_q.put((i, os.path.join(IMAGE_DIR, img)))

#     for _ in workers:
#         task_q.put(None)

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id":1,"name":"object"}]
#     }

#     ann_id = 1
#     for _ in images:
#         img_id, path, masks = result_q.get()
#         h,w,_ = cv2.imread(path).shape

#         coco["images"].append({
#             "id": img_id,
#             "file_name": os.path.basename(path),
#             "width": w,
#             "height": h
#         })

#         for m in masks:
#             seg = m["segmentation"]
#             coco["annotations"].append({
#                 "id": ann_id,
#                 "image_id": img_id,
#                 "category_id": 1,
#                 "segmentation": [],
#                 "area": int(m["area"]),
#                 "bbox": m["bbox"],
#                 "iscrowd": 0
#             })
#             ann_id += 1

#     json.dump(coco, open(COCO_OUT,"w"), indent=2)
#     print("COCO saved:", COCO_OUT)

#     for p in workers:
#         p.join()

# if __name__ == "__main__":
#     main()
import os
import cv2
import json
import torch
import numpy as np
from multiprocessing import Process, Queue
from sam2.build_sam import build_sam2
from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator

# =========================
# CONFIG
# =========================
IMAGE_DIR = "Auto_Annotation/Umbergaum_2/20251226"
ROI_JSON = "roi_config.json"
CHECKPOINT = "/home/wi/Avinash_Works/segment-anything-2/checkpoints/sam2.1_hiera_large.pt"
MODEL_CFG = "configs/sam2.1/sam2.1_hiera_l.yaml"
COCO_OUT = "coco_output.json"
NUM_WORKERS = 2

# =========================
# ROI DRAWING (RUN ONCE)
# =========================
def draw_roi(image_path):
    roi = {}
    drawing, ix, iy = False, 0, 0

    def mouse_cb(event, x, y, flags, img):
        nonlocal drawing, ix, iy, roi
        if event == cv2.EVENT_LBUTTONDOWN:
            drawing, ix, iy = True, x, y
        elif event == cv2.EVENT_MOUSEMOVE and drawing:
            tmp = img.copy()
            cv2.rectangle(tmp, (ix, iy), (x, y), (0, 255, 0), 2)
            cv2.imshow("Draw ROI", tmp)
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            roi = {"x": ix, "y": iy, "w": x - ix, "h": y - iy}
            cv2.rectangle(img, (ix, iy), (x, y), (0, 255, 0), 2)

    img = cv2.imread(image_path)
    clone = img.copy()
    cv2.namedWindow("Draw ROI")
    cv2.setMouseCallback("Draw ROI", mouse_cb, clone)

    print("Draw ROI → press 'c' to confirm, 'r' reset")
    while True:
        cv2.imshow("Draw ROI", clone)
        k = cv2.waitKey(1) & 0xFF
        if k == ord("r"):
            clone = img.copy()
        elif k == ord("c") and roi:
            with open(ROI_JSON, "w") as f:
                json.dump(roi, f, indent=2)
            print("ROI saved:", roi)
            break

    cv2.destroyAllWindows()

# =========================
# MASK → POLYGON
# =========================
def mask_to_polygons(binary_mask):
    binary_mask = binary_mask.astype(np.uint8) * 255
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
# SAM WORKER
# =========================
def sam_worker(task_q, result_q, roi):
    model = build_sam2(MODEL_CFG, CHECKPOINT, device="cuda")
    generator = SAM2AutomaticMaskGenerator(model)

    while True:
        task = task_q.get()
        if task is None:
            break

        img_id, img_path = task
        image = cv2.imread(img_path)
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]
        roi_img = rgb[y:y+h, x:x+w]

        masks = generator.generate(roi_img)
        result_q.put((img_id, img_path, masks))

# =========================
# MAIN PIPELINE
# =========================
def main():
    if not os.path.exists(ROI_JSON):
        sample = sorted(os.listdir(IMAGE_DIR))[0]
        draw_roi(os.path.join(IMAGE_DIR, sample))

    roi = json.load(open(ROI_JSON))
    images = sorted([f for f in os.listdir(IMAGE_DIR) if f.lower().endswith(".jpg")])

    task_q, result_q = Queue(), Queue()
    workers = []

    for _ in range(NUM_WORKERS):
        p = Process(target=sam_worker, args=(task_q, result_q, roi))
        p.start()
        workers.append(p)

    for i, img in enumerate(images):
        task_q.put((i, os.path.join(IMAGE_DIR, img)))

    for _ in workers:
        task_q.put(None)

    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    ann_id = 1
    for _ in images:
        img_id, path, masks = result_q.get()
        img = cv2.imread(path)
        h, w = img.shape[:2]

        coco["images"].append({
            "id": img_id,
            "file_name": os.path.basename(path),
            "width": w,
            "height": h
        })

        for m in masks:
            roi_mask = m["segmentation"]
            full_mask = np.zeros((h, w), dtype=np.uint8)
            rx, ry, rw, rh = roi.values()
            full_mask[ry:ry+rh, rx:rx+rw] = roi_mask

            polygons = mask_to_polygons(full_mask)
            if not polygons:
                continue

            coco["annotations"].append({
                "id": ann_id,
                "image_id": img_id,
                "category_id": 1,
                "segmentation": polygons,
                "area": int(m["area"]),
                "bbox": m["bbox"],
                "iscrowd": 0
            })
            ann_id += 1

    json.dump(coco, open(COCO_OUT, "w"), indent=2)
    print("COCO annotations saved:", COCO_OUT)

    for p in workers:
        p.join()

if __name__ == "__main__":
    main()
