# import os
# import cv2
# import json
# import numpy as np
# from ultralytics import SAM

# # =========================
# # CONFIG
# # =========================
# IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1"
# ROI_JSON = "roi_config.json"
# COCO_OUT = "coco_output.json"
# MODEL_NAME = "sam2.1_l.pt"   # auto-downloads

# # =========================
# # ROI DRAWING (ONCE)
# # =========================
# def draw_roi(image_path):
#     roi = {}
#     drawing, ix, iy = False, 0, 0

#     def mouse_cb(event, x, y, flags, img):
#         nonlocal drawing, ix, iy, roi
#         if event == cv2.EVENT_LBUTTONDOWN:
#             drawing, ix, iy = True, x, y
#         elif event == cv2.EVENT_MOUSEMOVE and drawing:
#             tmp = img.copy()
#             cv2.rectangle(tmp, (ix, iy), (x, y), (0,255,0), 2)
#             cv2.imshow("Draw ROI", tmp)
#         elif event == cv2.EVENT_LBUTTONUP:
#             drawing = False
#             roi = {"x": ix, "y": iy, "w": x-ix, "h": y-iy}
#             cv2.rectangle(img, (ix, iy), (x, y), (0,255,0), 2)

#     img = cv2.imread(image_path)
#     clone = img.copy()
#     cv2.namedWindow("Draw ROI")
#     cv2.setMouseCallback("Draw ROI", mouse_cb, clone)

#     print("Draw ROI → press 'c' to confirm")
#     while True:
#         cv2.imshow("Draw ROI", clone)
#         if cv2.waitKey(1) & 0xFF == ord("c") and roi:
#             with open(ROI_JSON, "w") as f:
#                 json.dump(roi, f, indent=2)
#             print("ROI saved:", roi)
#             break

#     cv2.destroyAllWindows()

# # =========================
# # MASK → POLYGONS
# # =========================
# def mask_to_polygons(binary_mask):
#     binary_mask = (binary_mask.astype(np.uint8) * 255)
#     contours, _ = cv2.findContours(
#         binary_mask,
#         cv2.RETR_EXTERNAL,
#         cv2.CHAIN_APPROX_SIMPLE
#     )

#     polygons = []
#     for cnt in contours:
#         if len(cnt) >= 3:
#             poly = cnt.squeeze(1).flatten().tolist()
#             if len(poly) >= 6:
#                 polygons.append(poly)
#     return polygons

# # =========================
# # MAIN PIPELINE
# # =========================
# def main():
#     assert os.path.exists(IMAGE_DIR), f"Missing image dir: {IMAGE_DIR}"

#     images = sorted(
#         f for f in os.listdir(IMAGE_DIR)
#         if f.lower().endswith((".jpg", ".png"))
#     )

#     if not os.path.exists(ROI_JSON):
#         draw_roi(os.path.join(IMAGE_DIR, images[0]))

#     roi = json.load(open(ROI_JSON))
#     rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

#     model = SAM(MODEL_NAME)

#     results = model(source=IMAGE_DIR, stream=True)

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id": 1, "name": "object"}]
#     }

#     ann_id = 1
#     img_id = 0

#     for result in results:
#         img = cv2.imread(result.path)
#         h, w = img.shape[:2]

#         coco["images"].append({
#             "id": img_id,
#             "file_name": os.path.basename(result.path),
#             "width": w,
#             "height": h
#         })

#         if result.masks is None:
#             img_id += 1
#             continue

#         masks = result.masks.data.cpu().numpy()

#         for m in masks:
#             # -------- Virtual ROI masking --------
#             roi_mask = np.zeros_like(m, dtype=np.uint8)
#             roi_mask[ry:ry+rh, rx:rx+rw] = m[ry:ry+rh, rx:rx+rw]

#             if roi_mask.sum() == 0:
#                 continue

#             polygons = mask_to_polygons(roi_mask)
#             if not polygons:
#                 continue

#             coco["annotations"].append({
#                 "id": ann_id,
#                 "image_id": img_id,
#                 "category_id": 1,
#                 "segmentation": polygons,
#                 "area": int(np.sum(roi_mask)),
#                 "iscrowd": 0
#             })
#             ann_id += 1

#         img_id += 1

#     with open(COCO_OUT, "w") as f:
#         json.dump(coco, f, indent=2)

#     print("✅ COCO (mask-only, ROI-based) saved:", COCO_OUT)

# if __name__ == "__main__":
#     main()
import os
import cv2
import json
import numpy as np
from ultralytics import SAM

# =========================
# CONFIG
# =========================
IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1"
ROI_JSON = "roi_config.json"
COCO_OUT = "coco_output.json"
MODEL_NAME = "sam2.1_l.pt"   # auto-downloads if missing

# =========================
# ROI DRAWING (ONCE)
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
    if img is None:
        raise RuntimeError(f"Failed to read image: {image_path}")

    clone = img.copy()
    cv2.namedWindow("Draw ROI")
    cv2.setMouseCallback("Draw ROI", mouse_cb, clone)

    print("🟢 Draw ROI → press 'c' to confirm, 'r' to reset")
    while True:
        cv2.imshow("Draw ROI", clone)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("r"):
            clone = img.copy()
        elif key == ord("c") and roi:
            with open(ROI_JSON, "w") as f:
                json.dump(roi, f, indent=2)
            print("✅ ROI saved:", roi)
            break

    cv2.destroyAllWindows()

# =========================
# MASK → POLYGONS
# =========================
def mask_to_polygons(binary_mask):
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
# MAIN PIPELINE
# =========================
def main():
    # ---------- Safety checks ----------
    if not os.path.isdir(IMAGE_DIR):
        raise RuntimeError(f"IMAGE_DIR does not exist: {IMAGE_DIR}")

    images = sorted(
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )

    if len(images) == 0:
        raise RuntimeError(
            f"No images found in {IMAGE_DIR}\n"
            f"Expected .jpg / .jpeg / .png files"
        )

    # ---------- ROI ----------
    if not os.path.exists(ROI_JSON):
        print("🖱 ROI not found. Opening ROI selection...")
        draw_roi(os.path.join(IMAGE_DIR, images[0]))

    roi = json.load(open(ROI_JSON))
    rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

    # ---------- Load SAM ----------
    model = SAM(MODEL_NAME)

    # ---------- Run inference ----------
    results = model(source=IMAGE_DIR, stream=True)

    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    ann_id = 1
    img_id = 0

    for result in results:
        img = cv2.imread(result.path)
        if img is None:
            img_id += 1
            continue

        h, w = img.shape[:2]

        coco["images"].append({
            "id": img_id,
            "file_name": os.path.basename(result.path),
            "width": w,
            "height": h
        })

        if result.masks is None:
            img_id += 1
            continue

        masks = result.masks.data.cpu().numpy()

        for m in masks:
            # ---------- Virtual ROI ----------
            roi_mask = np.zeros((h, w), dtype=np.uint8)
            roi_mask[ry:ry+rh, rx:rx+rw] = m[ry:ry+rh, rx:rx+rw]

            if roi_mask.sum() == 0:
                continue

            polygons = mask_to_polygons(roi_mask)
            if not polygons:
                continue

            coco["annotations"].append({
                "id": ann_id,
                "image_id": img_id,
                "category_id": 1,
                "segmentation": polygons,
                "area": int(np.sum(roi_mask)),
                "iscrowd": 0
            })
            ann_id += 1

        img_id += 1

    # ---------- Save COCO ----------
    with open(COCO_OUT, "w") as f:
        json.dump(coco, f, indent=2)

    print(f"\n✅ COCO saved successfully → {COCO_OUT}")
    print(f"Images: {len(coco['images'])}")
    print(f"Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY POINT
# =========================
if __name__ == "__main__":
    main()
