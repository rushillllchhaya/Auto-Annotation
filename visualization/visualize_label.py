# # import os
# # import json
# # import cv2
# # import numpy as np
# # from collections import defaultdict
# # from tqdm import tqdm

# # # =========================================================
# # # PATHS
# # # =========================================================
# # BASE_DIR = "auto_annotation_pipeline"

# # IMAGE_DIR = f"{BASE_DIR}/downloaded_images_v2"
# # COCO_JSON = f"{BASE_DIR}/output_v2/coco_with_portfolio.json"
# # OUT_DIR = f"{BASE_DIR}/output_v2/vis_with_labels"

# # os.makedirs(OUT_DIR, exist_ok=True)

# # # =========================================================
# # # VIS CONFIG
# # # =========================================================
# # FONT = cv2.FONT_HERSHEY_SIMPLEX
# # FONT_SCALE = 0.5
# # FONT_THICKNESS = 1
# # POLY_THICKNESS = 2

# # # deterministic colors per category
# # def color_from_name(name):
# #     np.random.seed(abs(hash(name)) % (2**32))
# #     return tuple(int(x) for x in np.random.randint(50, 255, size=3))

# # # =========================================================
# # # LOAD COCO
# # # =========================================================
# # with open(COCO_JSON) as f:
# #     coco = json.load(f)

# # images = coco["images"]
# # annotations = coco["annotations"]
# # categories = {c["id"]: c["name"] for c in coco["categories"]}

# # # group annotations by image_id
# # anns_by_image = defaultdict(list)
# # for ann in annotations:
# #     anns_by_image[ann["image_id"]].append(ann)

# # # =========================================================
# # # VISUALIZE
# # # =========================================================
# # print("🎨 Visualizing annotations...")

# # for img in tqdm(images):

# #     img_path = os.path.join(IMAGE_DIR, img["file_name"])
# #     image = cv2.imread(img_path)

# #     if image is None:
# #         continue

# #     overlay = image.copy()

# #     anns = anns_by_image.get(img["id"], [])

# #     for ann in anns:
# #         cat_name = categories.get(ann["category_id"], "UNKNOWN")
# #         color = color_from_name(cat_name)

# #         # -------- Polygon --------
# #         for seg in ann["segmentation"]:
# #             pts = np.array(seg, dtype=np.int32).reshape(-1, 2)
# #             cv2.polylines(
# #                 overlay,
# #                 [pts],
# #                 isClosed=True,
# #                 color=color,
# #                 thickness=POLY_THICKNESS
# #             )

# #             # label anchor
# #             x, y = pts[0]

# #         # -------- Label text --------
# #         label = cat_name

# #         if "attributes" in ann and ann["attributes"]:
# #             attr_text = ", ".join(
# #                 f"{k}:{v}" for k, v in ann["attributes"].items()
# #             )
# #             label = f"{label} | {attr_text}"

# #         cv2.putText(
# #             overlay,
# #             label,
# #             (max(5, x), max(20, y)),
# #             FONT,
# #             FONT_SCALE,
# #             color,
# #             FONT_THICKNESS,
# #             cv2.LINE_AA
# #         )

# #     # blend overlay
# #     vis = cv2.addWeighted(overlay, 0.8, image, 0.2, 0)

# #     out_path = os.path.join(OUT_DIR, img["file_name"])
# #     cv2.imwrite(out_path, vis)

# # print(f"\n✅ Visualization completed")
# # print(f"📁 Output folder: {OUT_DIR}")
# import os
# import json
# import cv2
# import numpy as np
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# BASE = "auto_annotation_pipeline"

# COCO_PATH = f"{BASE}/output_v2/coco_with_official_categories.json"
# IMG_DIR   = f"{BASE}/downloaded_images_v2"
# OUT_DIR   = f"{BASE}/visualized_output"

# os.makedirs(OUT_DIR, exist_ok=True)

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_PATH, "r") as f:
#     coco = json.load(f)

# images = {img["id"]: img for img in coco["images"]}
# categories = {c["id"]: c["name"] for c in coco["categories"]}

# anns_by_image = defaultdict(list)
# for ann in coco["annotations"]:
#     anns_by_image[ann["image_id"]].append(ann)

# print(f"🖼 Images      : {len(images)}")
# print(f"🧩 Annotations : {len(coco['annotations'])}")

# # =========================================================
# # VISUALIZATION
# # =========================================================
# def random_color():
#     return tuple(int(x) for x in np.random.randint(0, 255, 3))

# count = 0

# for img_id, img_info in images.items():
#     img_name = os.path.basename(img_info["file_name"])
#     img_path = os.path.join(IMG_DIR, img_name)

#     if not os.path.exists(img_path):
#         continue

#     img = cv2.imread(img_path)
#     if img is None:
#         continue

#     anns = anns_by_image.get(img_id, [])
#     if not anns:
#         continue

#     for ann in anns:
#         color = random_color()
#         cat_name = categories.get(ann["category_id"], "Unknown")

#         # ---------- DRAW SEGMENTATION ----------
#         for seg in ann.get("segmentation", []):
#             pts = np.array(seg).reshape(-1, 2).astype(np.int32)
#             cv2.polylines(img, [pts], True, color, 2)

#             x, y = pts[0]

#         # ---------- LABEL TEXT ----------
#         attrs = ann.get("attributes", {})
#         label = cat_name

#         if attrs:
#             attr_str = ", ".join(f"{k}:{v}" for k, v in attrs.items())
#             label = f"{cat_name} | {attr_str}"

#         cv2.putText(
#             img,
#             label,
#             (max(0, x), max(15, y)),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.4,
#             color,
#             1,
#             cv2.LINE_AA
#         )

#     out_path = os.path.join(OUT_DIR, img_name)
#     cv2.imwrite(out_path, img)
#     count += 1

# print(f"✅ Visualized {count} images")
# # print(f"📂 Output folder: {OUT_DIR}")
# import os
# import json
# import cv2
# import numpy as np

# # ---------------- CONFIG ----------------
# JOBWISE_ROOT = "/home/wi/Avinash_Works/waste-masknet/data/datumaro_jobwise"
# IMAGE_ROOT = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/downloaded_images_v4"
# OUTPUT_ROOT = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/visualized_jobwise"

# os.makedirs(OUTPUT_ROOT, exist_ok=True)

# # ---------------- BUILD IMAGE INDEX ----------------
# IMAGE_INDEX = {}
# for root, _, files in os.walk(IMAGE_ROOT):
#     for f in files:
#         IMAGE_INDEX[f] = os.path.join(root, f)

# print(f"🗂 Indexed {len(IMAGE_INDEX)} images")


# def visualize_job(job_json_path):
#     job_name = os.path.splitext(os.path.basename(job_json_path))[0]
#     print(f"\n🔍 Processing job: {job_name}")

#     with open(job_json_path, "r") as f:
#         data = json.load(f)

#     if "items" not in data:
#         print("  ❌ Not a Datumaro items file, skipping")
#         return

#     out_dir = os.path.join(OUTPUT_ROOT, job_name)
#     os.makedirs(out_dir, exist_ok=True)

#     saved = 0

#     for item in data["items"]:
#         img_name = os.path.basename(item["image"]["path"])
#         img_path = IMAGE_INDEX.get(img_name)

#         if img_path is None:
#             print(f"  ❌ Image not found: {img_name}")
#             continue

#         img = cv2.imread(img_path)
#         if img is None:
#             print(f"  ❌ Failed to read image: {img_name}")
#             continue

#         overlay = img.copy()

#         for ann in item.get("annotations", []):
#             pts = ann.get("points")
#             if not pts or len(pts) < 6:
#                 continue

#             pts = np.array(pts, dtype=np.int32).reshape(-1, 2)

#             cv2.polylines(img, [pts], True, (0, 255, 0), 2)
#             cv2.fillPoly(overlay, [pts], (0, 255, 0))

#         vis = cv2.addWeighted(overlay, 0.3, img, 0.7, 0)

#         out_path = os.path.join(out_dir, img_name)
#         cv2.imwrite(out_path, vis)
#         saved += 1

#     print(f"  ✔ saved: {saved}")


# # ---------------- RUN ALL JOB FILES ----------------
# for f in sorted(os.listdir(JOBWISE_ROOT)):
#     if f.endswith(".json"):
#         visualize_job(os.path.join(JOBWISE_ROOT, f))

# print("\n✅ Job-wise Datumaro visualization finished.")
# print("📁 Output:", OUTPUT_ROOT)

import os
import json
from collections import defaultdict

# ---------------- CONFIG ----------------
COCO_JSON = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/output_coco_material_updated.json"
JOB_IMAGE_LIST_DIR = "/home/wi/Avinash_Works/waste-masknet/data/job_image_lists"
OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v4/jobwise_coco_2"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------- LOAD COCO ----------------
print("🚀 Loading COCO annotations (943MB, this will take time)...")
with open(COCO_JSON, "r") as f:
    coco = json.load(f)
print("✅ COCO loaded")

images = coco["images"]
annotations = coco["annotations"]
categories = coco["categories"]

# ---------------- IMAGE NAME → IMAGE INFO ----------------
file_to_image = {}
for img in images:
    file_name = os.path.basename(img["file_name"])
    file_to_image[file_name] = img

print(f"🧠 Indexed {len(file_to_image)} images from COCO")

# ---------------- IMAGE ID → ANNOTATIONS ----------------
img_id_to_anns = defaultdict(list)
for ann in annotations:
    img_id_to_anns[ann["image_id"]].append(ann)

# ---------------- PROCESS EACH JOB ----------------
for job_file in sorted(os.listdir(JOB_IMAGE_LIST_DIR)):
    if not job_file.endswith(".txt"):
        continue

    job_name = os.path.splitext(job_file)[0]
    job_list_path = os.path.join(JOB_IMAGE_LIST_DIR, job_file)

    print(f"\n🔍 Processing {job_name}")

    with open(job_list_path, "r") as f:
        image_names = [line.strip() for line in f if line.strip()]

    job_images = []
    job_annotations = []

    for img_name in image_names:
        img_info = file_to_image.get(img_name)

        if img_info is None:
            print(f"  ❌ Image not in COCO: {img_name}")
            continue

        job_images.append(img_info)

        img_id = img_info["id"]
        job_annotations.extend(img_id_to_anns.get(img_id, []))

    if not job_images:
        print("  ⚠ No images found for this job, skipping")
        continue

    out_coco = {
        "info": coco.get("info", {}),
        "licenses": coco.get("licenses", []),
        "categories": categories,
        "images": job_images,
        "annotations": job_annotations
    }

    out_path = os.path.join(OUTPUT_DIR, f"{job_name}_coco.json")
    with open(out_path, "w") as f:
        json.dump(out_coco, f)

    print(
        f"  ✔ saved {len(job_images)} images | "
        f"{len(job_annotations)} annotations"
    )

print("\n✅ COCO successfully split job-wise")
print("📁 Output directory:", OUTPUT_DIR)
