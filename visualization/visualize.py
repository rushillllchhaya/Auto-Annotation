# # # import os
# # # import cv2
# # # import matplotlib.pyplot as plt
# # # from pycocotools.coco import COCO

# # # # ---------------- CONFIG ----------------
# # # ANNOTATION_FILE = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/annotations/coco.json"
# # # IMAGE_DIR = "home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/images"
# # # IMAGE_ID = None  # set specific image_id or keep None for first image
# # # # ----------------------------------------

# # # coco = COCO(ANNOTATION_FILE)

# # # # Pick image
# # # if IMAGE_ID is None:
# # #     IMAGE_ID = coco.getImgIds()[0]

# # # img_info = coco.loadImgs(IMAGE_ID)[0]
# # # img_path = os.path.join(IMAGE_DIR, img_info["file_name"])
# # # image = cv2.imread(img_path)
# # # image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# # # # Load annotations
# # # ann_ids = coco.getAnnIds(imgIds=IMAGE_ID)
# # # annotations = coco.loadAnns(ann_ids)

# # # # Draw annotations
# # # for ann in annotations:
# # #     # Bounding box
# # #     x, y, w, h = map(int, ann["bbox"])
# # #     cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

# # #     # Category name
# # #     cat = coco.loadCats(ann["category_id"])[0]["name"]
# # #     cv2.putText(image, cat, (x, y - 5),
# # #                 cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

# # #     # Segmentation (if exists)
# # #     if "segmentation" in ann and isinstance(ann["segmentation"], list):
# # #         for seg in ann["segmentation"]:
# # #             pts = [(int(seg[i]), int(seg[i+1])) for i in range(0, len(seg), 2)]
# # #             cv2.polylines(image, [np.array(pts)], True, (255, 255, 0), 2)

# # # # Show
# # # plt.figure(figsize=(10, 8))
# # # plt.imshow(image)
# # # plt.axis("off")
# # # plt.show()
# # import os
# # import cv2
# # import numpy as np
# # import matplotlib.pyplot as plt
# # from pycocotools.coco import COCO

# # # ---------------- CONFIG ----------------
# # ANNOTATION_FILE = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/annotations/coco.json"
# # IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/images"
# # OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_1/vis_output"

# # IMAGE_ID = None  # None → visualize first image
# # # ----------------------------------------

# # os.makedirs(OUTPUT_DIR, exist_ok=True)

# # coco = COCO(ANNOTATION_FILE)

# # # Pick image
# # if IMAGE_ID is None:
# #     IMAGE_ID = coco.getImgIds()[0]

# # img_info = coco.loadImgs(IMAGE_ID)[0]
# # img_path = os.path.join(IMAGE_DIR, img_info["file_name"])

# # print(f"[INFO] Loading image: {img_path}")

# # image = cv2.imread(img_path)
# # if image is None:
# #     raise FileNotFoundError(f"❌ Image not found or unreadable: {img_path}")

# # image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# # # Load annotations
# # ann_ids = coco.getAnnIds(imgIds=IMAGE_ID)
# # annotations = coco.loadAnns(ann_ids)


# # def bbox_from_segmentation(segmentation):
# #     pts = []
# #     for seg in segmentation:
# #         pts.extend([(seg[i], seg[i + 1]) for i in range(0, len(seg), 2)])
# #     pts = np.array(pts, dtype=np.int32)
# #     x, y, w, h = cv2.boundingRect(pts)
# #     return x, y, w, h

# # # Draw annotations
# # for ann in annotations:

# #     # ---------------- BBOX HANDLING ----------------
# #     if "bbox" in ann:
# #         x, y, w, h = map(int, ann["bbox"])

# #     elif "segmentation" in ann and isinstance(ann["segmentation"], list):
# #         x, y, w, h = bbox_from_segmentation(ann["segmentation"])

# #     else:
# #         print(f"[WARN] Annotation {ann['id']} has no bbox or segmentation. Skipping.")
# #         continue

# #     # Draw bounding box
# #     cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

# #     # Category name
# #     cat = coco.loadCats(ann["category_id"])[0]["name"]
# #     cv2.putText(
# #         image, cat, (x, max(y - 5, 15)),
# #         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2
# #     )

# #     # ---------------- SEGMENTATION ----------------
# #     if "segmentation" in ann and isinstance(ann["segmentation"], list):
# #         for seg in ann["segmentation"]:
# #             pts = np.array(
# #                 [(int(seg[i]), int(seg[i + 1])) for i in range(0, len(seg), 2)],
# #                 dtype=np.int32
# #             )
# #             cv2.polylines(image, [pts], True, (255, 255, 0), 2)

# # # for ann in annotations:
# # #     # Bounding box
# # #     x, y, w, h = map(int, ann["bbox"])
# # #     cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)

# # #     # Category name
# # #     cat = coco.loadCats(ann["category_id"])[0]["name"]
# # #     cv2.putText(
# # #         image, cat, (x, max(y - 5, 15)),
# # #         cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2
# # #     )

# # #     # Segmentation polygons
# # #     if "segmentation" in ann and isinstance(ann["segmentation"], list):
# # #         for seg in ann["segmentation"]:
# # #             pts = np.array(
# # #                 [(int(seg[i]), int(seg[i + 1])) for i in range(0, len(seg), 2)],
# # #                 dtype=np.int32
# # #             )
# # #             cv2.polylines(image, [pts], True, (255, 255, 0), 2)

# # # ---------------- SAVE OUTPUT ----------------
# # output_path = os.path.join(OUTPUT_DIR, img_info["file_name"])
# # cv2.imwrite(output_path, cv2.cvtColor(image, cv2.COLOR_RGB2BGR))

# # print(f"[SUCCESS] Saved annotated image to: {output_path}")

# # # ---------------- DISPLAY ----------------
# # plt.figure(figsize=(10, 8))
# # plt.imshow(image)
# # plt.axis("off")
# # plt.show()
# import os
# import json
# import cv2
# import matplotlib.pyplot as plt

# # ---------------- CONFIG ----------------
# IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/portfolio_output_6/query_images"
# ANNOTATION_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/portfolio_output_6"
# OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/portfolio_visualizations"

# MAX_COLS = 4
# DPI = 150
# # ----------------------------------------


# def load_image(path, size=None):
#     img = cv2.imread(path)
#     if img is None:
#         return None
#     img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     if size:
#         img = cv2.resize(img, size)
#     return img


# def visualize_and_save(json_path):
#     with open(json_path, "r") as f:
#         data = json.load(f)

#     query_img_name = data["query_image"]
#     query_img_path = os.path.join(IMAGE_DIR, query_img_name)

#     query_img = load_image(query_img_path)
#     if query_img is None:
#         print(f"❌ Query image not found: {query_img_path}")
#         return

#     portfolio = data.get("portfolio", {})
#     items = list(portfolio.items())

#     total_plots = 1 + len(items)
#     rows = (total_plots + MAX_COLS - 1) // MAX_COLS

#     plt.figure(figsize=(4 * MAX_COLS, 4 * rows))

#     # ---- Query Image ----
#     plt.subplot(rows, MAX_COLS, 1)
#     plt.imshow(query_img)
#     plt.title("QUERY IMAGE")
#     plt.axis("off")

#     idx = 2
#     for key, value in items:
#         ref_img_path = value.get("image_path", "")
#         label = value.get("label", "N/A")
#         sim = value.get("similarity", 0.0)

#         ref_img = load_image(ref_img_path, size=(256, 256))

#         plt.subplot(rows, MAX_COLS, idx)
#         if ref_img is not None:
#             plt.imshow(ref_img)
#         else:
#             plt.text(0.5, 0.5, "Missing Image", ha="center", va="center")
#         plt.title(f"{key}\n{label} | sim={sim:.3f}", fontsize=9)
#         plt.axis("off")

#         idx += 1

#     plt.tight_layout()

#     os.makedirs(OUTPUT_DIR, exist_ok=True)
#     out_name = os.path.splitext(query_img_name)[0] + "_viz.jpg"
#     out_path = os.path.join(OUTPUT_DIR, out_name)

#     plt.savefig(out_path, dpi=DPI)
#     plt.close()

#     print(f"✅ Saved: {out_path}")


# def main():
#     json_files = [f for f in os.listdir(ANNOTATION_DIR) if f.endswith(".json")]

#     for jf in json_files:
#         visualize_and_save(os.path.join(ANNOTATION_DIR, jf))


# if __name__ == "__main__":
#     main()




import json
import os
import cv2
import numpy as np
from collections import defaultdict

# ---------------- PATHS ----------------
COCO_JSON_PATH = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v4/coco_with_official_categories.json"
IMAGES_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/downloaded_images_v4"
OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/visualized_annotations"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------- LOAD COCO ----------------
with open(COCO_JSON_PATH, "r") as f:
    coco = json.load(f)

images = coco["images"]
annotations = coco["annotations"]
categories = coco["categories"]

cat_id_to_name = {c["id"]: c["name"] for c in categories}

img_id_to_anns = defaultdict(list)
for ann in annotations:
    img_id_to_anns[ann["image_id"]].append(ann)

print(f"Loaded {len(images)} images")
print(f"Loaded {len(annotations)} annotations")
print(f"Loaded {len(categories)} categories")

# ---------------- VISUALIZATION ----------------
saved_count = 0

for img_info in images:
    img_id = img_info["id"]
    file_name = img_info["file_name"]
    img_path = os.path.join(IMAGES_DIR, file_name)

    if not os.path.exists(img_path):
        print(f"[WARNING] Missing image: {file_name}")
        continue

    img = cv2.imread(img_path)
    if img is None:
        continue

    overlay = img.copy()
    anns = img_id_to_anns.get(img_id, [])

    for ann in anns:
        cat_name = cat_id_to_name.get(ann["category_id"], "unknown")

        if "segmentation" not in ann:
            continue

        for seg in ann["segmentation"]:
            if len(seg) < 6:
                continue  # invalid polygon

            pts = np.array(seg, dtype=np.int32).reshape(-1, 2)

            # Draw polygon outline
            cv2.polylines(
                img,
                [pts],
                isClosed=True,
                color=(0, 255, 0),
                thickness=2
            )

            # Transparent fill
            cv2.fillPoly(
                overlay,
                [pts],
                color=(0, 255, 0)
            )

            # Label at centroid
            cx, cy = np.mean(pts, axis=0).astype(int)
            cv2.putText(
                img,
                cat_name,
                (cx, cy),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2
            )

    # Blend overlay
    img = cv2.addWeighted(overlay, 0.25, img, 0.75, 0)

    out_path = os.path.join(OUTPUT_DIR, file_name)
    cv2.imwrite(out_path, img)
    saved_count += 1

    if saved_count % 100 == 0:
        print(f"Saved {saved_count} images...")

print(f"\n✅ Done! Saved {saved_count} annotated images to:")
print(OUTPUT_DIR)
