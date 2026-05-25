# # import os
# # import json
# # import time
# # import numpy as np
# # from ultralytics import YOLO

# # # =========================
# # # CONFIG
# # # =========================
# # BASE_DIR = "Umbergaum_1/images"
# # VISION_BOXES = ["Umbergaum_1", "Umbergaum_2"]
# # MODEL_PATH = "best.pt"   # 🔴 CHANGE THIS
# # BATCH_SIZE = 2
# # CONF = 0.25

# # # =========================
# # # ROI CONFIGS (HORIZONTAL)
# # # =========================
# # ROI_CONFIGS = {
# #     "Umbergaum_1": {"x": 194, "w": 1472},
# #     "Umbergaum_2": {"x": 384, "w": 1355},
# # }

# # # =========================
# # # PROCESS ONE VISION BOX
# # # =========================
# # def process_box(box_name, model):
# #     images_dir = os.path.join(BASE_DIR, box_name, "images")
# #     if not os.path.isdir(images_dir):
# #         print(f"⚠️ {box_name}: images folder not found")
# #         return

# #     images = sorted([
# #         f for f in os.listdir(images_dir)
# #         if f.lower().endswith((".jpg", ".jpeg", ".png"))
# #     ])

# #     if not images:
# #         print(f"⚠️ {box_name}: no images")
# #         return

# #     roi = ROI_CONFIGS[box_name]
# #     rx, rw = roi["x"], roi["w"]

# #     ann_dir = os.path.join(BASE_DIR, box_name, "annotations")
# #     os.makedirs(ann_dir, exist_ok=True)
# #     coco_path = os.path.join(ann_dir, "coco.json")

# #     coco = {
# #         "images": [],
# #         "annotations": [],
# #         "categories": [{"id": 1, "name": "object"}]
# #     }

# #     ann_id = 1
# #     img_id = 0
# #     start = time.time()

# #     print(f"\n📦 {box_name} | Images: {len(images)}")

# #     for i in range(0, len(images), BATCH_SIZE):
# #         batch_files = images[i:i+BATCH_SIZE]
# #         batch_paths = [os.path.join(images_dir, f) for f in batch_files]

# #         results = model(
# #             batch_paths,
# #             conf=CONF,
# #             stream=False,
# #             verbose=False
# #         )

# #         for r, fname in zip(results, batch_files):
# #             h, w = r.orig_shape

# #             coco["images"].append({
# #                 "id": img_id,
# #                 "file_name": fname,
# #                 "width": w,
# #                 "height": h
# #             })

# #             if r.masks is not None:
# #                 for poly in r.masks.xy:
# #                     poly = np.array(poly)

# #                     # 🔑 Horizontal ROI filter
# #                     if poly[:, 0].max() < rx or poly[:, 0].min() > rx + rw:
# #                         continue

# #                     coco["annotations"].append({
# #                         "id": ann_id,
# #                         "image_id": img_id,
# #                         "category_id": 1,
# #                         "segmentation": [poly.flatten().tolist()],
# #                         "area": float(r.masks.area[ann_id-1]),
# #                         "iscrowd": 0
# #                     })
# #                     ann_id += 1

# #             img_id += 1

# #         done = min(i + BATCH_SIZE, len(images))
# #         avg = (time.time() - start) / done
# #         print(f"⏳ {done}/{len(images)} | {avg:.2f}s/img")

# #     with open(coco_path, "w") as f:
# #         json.dump(coco, f, indent=2)

# #     print(f"✅ {box_name} DONE → {coco_path}")

# # # =========================
# # # ENTRY
# # # =========================
# # def main():
# #     print("🚀 Loading YOLOv8-Seg model...")
# #     model = YOLO(MODEL_PATH)

# #     for box in VISION_BOXES:
# #         process_box(box, model)

# #     print("\n🎉 Phase-1 completed with YOLOv8-Seg")

# # if __name__ == "__main__":
# #     main()
# import os
# import json
# import time
# import numpy as np
# from ultralytics import YOLO

# # =========================
# # CONFIG
# # =========================
# IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/images"
# MODEL_PATH = "best.pt"   # 🔴 CHANGE THIS
# CONF = 0.25

# # =========================
# # MAIN
# # =========================
# def main():
#     if not os.path.isdir(IMAGE_DIR):
#         raise RuntimeError(f"Image dir not found: {IMAGE_DIR}")

#     images = sorted([
#         f for f in os.listdir(IMAGE_DIR)
#         if f.lower().endswith((".jpg", ".jpeg", ".png"))
#     ])

#     if not images:
#         raise RuntimeError("No images found")

#     print(f"✅ Images found: {len(images)}")
#     print("🚀 Loading YOLOv8 segmentation model...")

#     model = YOLO(MODEL_PATH)

#     ann_dir = os.path.join(os.path.dirname(IMAGE_DIR), "annotations")
#     os.makedirs(ann_dir, exist_ok=True)
#     coco_path = os.path.join(ann_dir, "coco.json")

#     coco = {
#         "images": [],
#         "annotations": [],
#         "categories": [{"id": 1, "name": "object"}]
#     }

#     ann_id = 1
#     img_id = 0
#     start_time = time.time()

#     print("🚀 Starting auto-masking...")

#     for fname in images:
#         img_path = os.path.join(IMAGE_DIR, fname)

#         results = model(
#             img_path,
#             conf=CONF,
#             stream=False,
#             verbose=False
#         )

#         r = results[0]
#         h, w = r.orig_shape

#         coco["images"].append({
#             "id": img_id,
#             "file_name": fname,
#             "width": w,
#             "height": h
#         })

#         if r.masks is not None:
#             for poly in r.masks.xy:
#                 poly = np.array(poly)
#                 if poly.shape[0] < 3:
#                     continue

#                 coco["annotations"].append({
#                     "id": ann_id,
#                     "image_id": img_id,
#                     "category_id": 1,
#                     "segmentation": [poly.flatten().tolist()],
#                     "area": float(abs(np.polyarea(poly[:, 0], poly[:, 1]))),
#                     "iscrowd": 0
#                 })
#                 ann_id += 1

#         img_id += 1

#         if img_id % 10 == 0:
#             avg = (time.time() - start_time) / img_id
#             print(f"⏳ {img_id}/{len(images)} | {avg:.2f}s/img")

#     with open(coco_path, "w") as f:
#         json.dump(coco, f, indent=2)

#     print("\n✅ DONE")
#     print(f"📄 COCO saved at: {coco_path}")
#     print(f"🖼 Images: {len(coco['images'])}")
#     print(f"🧩 Annotations: {len(coco['annotations'])}")

# # =========================
# # ENTRY
# # =========================
# if __name__ == "__main__":
#     main()
import os
import json
import time
import numpy as np
from ultralytics import YOLO

# =========================
# CONFIG
# =========================
IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/images"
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

    print(f"✅ Images found: {len(images)}")
    print("🚀 Loading YOLOv8 segmentation model...")

    model = YOLO(MODEL_PATH)

    ann_dir = os.path.join(os.path.dirname(IMAGE_DIR), "annotations")
    os.makedirs(ann_dir, exist_ok=True)
    coco_path = os.path.join(ann_dir, "coco.json")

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
        r = model(img_path, conf=CONF, verbose=False)[0]

        h, w = r.orig_shape

        coco["images"].append({
            "id": img_id,
            "file_name": fname,
            "width": w,
            "height": h
        })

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

    with open(coco_path, "w") as f:
        json.dump(coco, f, indent=2)

    print("\n✅ DONE")
    print(f"📄 COCO saved at: {coco_path}")
    print(f"🖼 Images: {len(coco['images'])}")
    print(f"🧩 Annotations: {len(coco['annotations'])}")

# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    main()
