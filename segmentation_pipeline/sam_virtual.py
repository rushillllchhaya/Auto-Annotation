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
# MODEL_NAME = "sam2.1_l.pt"

# # =========================
# # UTILS
# # =========================
# def is_headless():
#     return os.environ.get("DISPLAY", "") == ""

# # =========================
# # ROI HANDLING
# # =========================
# def manual_roi(image_path):
#     img = cv2.imread(image_path)
#     h, w = img.shape[:2]

#     print("\n⚠ GUI not available (headless mode)")
#     print(f"Image size: width={w}, height={h}")
#     print("Enter ROI coordinates manually:")

#     x = int(input("x (left): "))
#     y = int(input("y (top): "))
#     rw = int(input("width: "))
#     rh = int(input("height: "))

#     roi = {"x": x, "y": y, "w": rw, "h": rh}

#     with open(ROI_JSON, "w") as f:
#         json.dump(roi, f, indent=2)

#     print("✅ ROI saved:", roi)

# def gui_roi(image_path):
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

#     print("🟢 Draw ROI → press 'c' to confirm")
#     while True:
#         cv2.imshow("Draw ROI", clone)
#         if cv2.waitKey(1) & 0xFF == ord("c") and roi:
#             with open(ROI_JSON, "w") as f:
#                 json.dump(roi, f, indent=2)
#             break

#     cv2.destroyAllWindows()
#     print("✅ ROI saved:", roi)

# # =========================
# # MASK → POLYGONS
# # =========================
# def mask_to_polygons(binary_mask):
#     binary_mask = (binary_mask.astype(np.uint8) * 255)
#     contours, _ = cv2.findContours(
#         binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
#     )

#     polygons = []
#     for cnt in contours:
#         if len(cnt) < 3:
#             continue
#         poly = cnt.squeeze(1).flatten().tolist()
#         if len(poly) >= 6:
#             polygons.append(poly)
#     return polygons

# # =========================
# # MAIN PIPELINE
# # =========================
# def main():
#     if not os.path.isdir(IMAGE_DIR):
#         raise RuntimeError(f"IMAGE_DIR does not exist: {IMAGE_DIR}")

#     images = sorted(
#         f for f in os.listdir(IMAGE_DIR)
#         if f.lower().endswith((".jpg", ".jpeg", ".png"))
#     )

#     if not images:
#         raise RuntimeError(f"No images found in {IMAGE_DIR}")

#     # ---------- ROI ----------
#     if not os.path.exists(ROI_JSON):
#         first_image = os.path.join(IMAGE_DIR, images[0])
#         if is_headless():
#             manual_roi(first_image)
#         else:
#             gui_roi(first_image)

#     roi = json.load(open(ROI_JSON))
#     rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

#     # ---------- SAM ----------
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
#             roi_mask = np.zeros((h, w), dtype=np.uint8)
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

#     print(f"\n✅ COCO saved → {COCO_OUT}")
#     print(f"Images: {len(coco['images'])}")
#     print(f"Annotations: {len(coco['annotations'])}")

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
INPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1"
MODEL_NAME = "sam2.1_l.pt"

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
def detect_vision_box(path):
    path = path.lower()
    if "umbergaum_1" in path:
        return "Umbergaum_1"
    if "umbergaum_2" in path:
        return "Umbergaum_2"
    raise RuntimeError(
        "Cannot detect vision box from path.\n"
        "Expected 'Umbergaum_1' or 'Umbergaum_2' in path."
    )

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
    if not os.path.isdir(INPUT_DIR):
        raise RuntimeError(f"Input directory not found: {INPUT_DIR}")

    images = sorted(
        f for f in os.listdir(INPUT_DIR)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    )

    if not images:
        raise RuntimeError(f"No images found in {INPUT_DIR}")

    # --------- Detect vision box ----------
    vision_box = detect_vision_box(INPUT_DIR)
    roi = ROI_CONFIGS[vision_box]
    rx, ry, rw, rh = roi["x"], roi["y"], roi["w"], roi["h"]

    print(f"✅ Detected vision box: {vision_box}")
    print(f"✅ Using ROI: {roi}")

    # --------- Load SAM ----------
    model = SAM(MODEL_NAME)
    results = model(source=INPUT_DIR, stream=True)

    coco_out = f"coco_{vision_box}.json"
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

    with open(coco_out, "w") as f:
        json.dump(coco, f, indent=2)

    print(f"\n✅ COCO saved → {coco_out}")
    print(f"Images: {len(coco['images'])}")
    print(f"Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY POINT
# =========================
if __name__ == "__main__":
    main()
