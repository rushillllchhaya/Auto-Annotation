# import json
# import ijson
# from pathlib import Path
# from collections import defaultdict

# # --------------------------------------------------
# # PATHS
# # --------------------------------------------------
# COCO_TASK_FILE = Path(
#     "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v4/coco_with_official_categories.json"
# )

# JOB_JSON_DIR = Path(
#     "/home/wi/Avinash_Works/waste-masknet/data/json_folder_1"
# )

# JOB_ID_START = 1662
# JOB_ID_END = 1753

# # --------------------------------------------------
# # STEP 1: BUILD IMAGE -> JOB FILE INDEX
# # --------------------------------------------------
# print("🔍 Building image → job index...")

# image_to_jobfile = {}

# job_files = [
#     JOB_JSON_DIR / f"job_{jid}_annotations.json"
#     for jid in range(JOB_ID_START, JOB_ID_END + 1)
#     if (JOB_JSON_DIR / f"job_{jid}_annotations.json").exists()
# ]

# for jf in job_files:
#     with open(jf, "r") as f:
#         job_data = json.load(f)

#     for item in job_data.get("items", []):
#         img_path = item.get("image", {}).get("path", "")
#         if img_path:
#             image_name = Path(img_path).name
#             image_to_jobfile[image_name] = jf

# print(f"✅ Indexed {len(image_to_jobfile)} images across {len(job_files)} jobs")

# # --------------------------------------------------
# # STEP 2: LOAD JOB JSONs (SMALL, SAFE)
# # --------------------------------------------------
# job_buffers = {}
# for jf in job_files:
#     with open(jf, "r") as f:
#         job_buffers[jf] = json.load(f)

# # build quick lookup: image_name -> item
# image_to_item = {}
# for jf, data in job_buffers.items():
#     for item in data.get("items", []):
#         img_name = Path(item["image"]["path"]).name
#         image_to_item[img_name] = item

# # --------------------------------------------------
# # STEP 3: STREAM COCO FILE
# # --------------------------------------------------
# print("🚀 Streaming COCO annotations and redistributing...")

# # COCO uses image_id → images[] mapping
# coco_image_id_to_name = {}

# with open(COCO_TASK_FILE, "rb") as f:
#     for img in ijson.items(f, "images.item"):
#         coco_image_id_to_name[img["id"]] = Path(img["file_name"]).name

# # Stream annotations
# matched = 0
# skipped = 0

# with open(COCO_TASK_FILE, "rb") as f:
#     for ann in ijson.items(f, "annotations.item"):
#         image_id = ann["image_id"]
#         image_name = coco_image_id_to_name.get(image_id)

#         if not image_name:
#             skipped += 1
#             continue

#         item = image_to_item.get(image_name)
#         if not item:
#             skipped += 1
#             continue

#         # Convert COCO annotation → Datumaro-style annotation
#         datumaro_ann = {
#             "label_id": ann["category_id"],
#             "attributes": ann.get("attributes", {}),
#         }

#         # geometry
#         if "segmentation" in ann and ann["segmentation"]:
#             datumaro_ann["points"] = ann["segmentation"][0]
#         elif "bbox" in ann:
#             x, y, w, h = ann["bbox"]
#             datumaro_ann["bbox"] = [x, y, w, h]
#         else:
#             skipped += 1
#             continue

#         item.setdefault("annotations", []).append(datumaro_ann)
#         matched += 1

# print(f"✅ Matched annotations: {matched}")
# print(f"⚠️ Skipped annotations: {skipped}")

# # --------------------------------------------------
# # STEP 4: WRITE BACK JOB FILES
# # --------------------------------------------------
# print("💾 Writing updated job annotation files...")

# for jf, data in job_buffers.items():
#     with open(jf, "w") as f:
#         json.dump(data, f, indent=2)

# print("🎉 REDISTRIBUTION COMPLETE (NO BIG FILE EVER LOADED)")




#!/usr/bin/env python3
import json
import ijson
from pathlib import Path
from collections import defaultdict
from decimal import Decimal

# --------------------------------------------------
# PATHS
# --------------------------------------------------
COCO_FILE = Path(
    "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v4/coco_with_official_categories.json"
)

DATA_DIR = Path("/home/wi/Avinash_Works/waste-masknet/data")
JOB_IMAGE_LIST_DIR = DATA_DIR / "job_image_lists"
OUT_DIR = DATA_DIR / "datumaro_jobwise"
OUT_DIR.mkdir(parents=True, exist_ok=True)

JOB_ID_START = 1662
JOB_ID_END = 1753


# --------------------------------------------------
# HELPERS
# --------------------------------------------------
def clean_number(x):
    if isinstance(x, Decimal):
        return float(x)
    return x


def deep_clean(obj):
    if isinstance(obj, dict):
        return {k: deep_clean(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [deep_clean(v) for v in obj]
    return clean_number(obj)


# --------------------------------------------------
# STEP 1: image_name → job_id
# --------------------------------------------------
print("🔍 Building image → job mapping")

image_to_job = {}
job_to_images = defaultdict(list)

for job_id in range(JOB_ID_START, JOB_ID_END + 1):
    txt = JOB_IMAGE_LIST_DIR / f"job_{job_id}_images.txt"
    if not txt.exists():
        continue

    with open(txt) as f:
        for line in f:
            name = line.strip()
            if name:
                image_to_job[name] = job_id
                job_to_images[job_id].append(name)

print(f"✅ Mapped {len(image_to_job)} images")


# --------------------------------------------------
# STEP 2: Load COCO categories ONCE
# --------------------------------------------------
print("📦 Loading categories")

with open(COCO_FILE, "rb") as f:
    for cats in ijson.items(f, "categories"):
        categories = deep_clean(cats)
        break


# --------------------------------------------------
# STEP 3: Prepare empty Datumaro shells
# --------------------------------------------------
job_data = {}

for job_id, images in job_to_images.items():
    job_data[job_id] = {
        "info": {},
        "categories": {
            "label": {
                "labels": [],   # not required for CVAT import
                "attributes": []
            }
        },
        "items": []
    }

    for img_name in images:
        job_data[job_id]["items"].append({
            "id": Path(img_name).stem,
            "image": {"path": img_name},
            "annotations": []
        })


# --------------------------------------------------
# STEP 4: Build image lookup
# --------------------------------------------------
image_id_to_name = {}

print("🖼️ Indexing COCO images")

with open(COCO_FILE, "rb") as f:
    for img in ijson.items(f, "images.item"):
        image_id_to_name[img["id"]] = Path(img["file_name"]).name


# --------------------------------------------------
# STEP 5: Stream annotations WITH attributes
# --------------------------------------------------
print("✏️ Streaming annotations (attributes preserved)")

image_item_lookup = {}

for job_id, data in job_data.items():
    for item in data["items"]:
        image_item_lookup[(job_id, item["image"]["path"])] = item


with open(COCO_FILE, "rb") as f:
    for ann in ijson.items(f, "annotations.item"):
        img_id = ann["image_id"]
        image_name = image_id_to_name.get(img_id)

        if not image_name:
            continue

        job_id = image_to_job.get(image_name)
        if not job_id:
            continue

        item = image_item_lookup[(job_id, image_name)]

        # 🔥 THIS IS THE FIX 🔥
        datumaro_ann = {
            "label_id": ann["category_id"],
            "attributes": deep_clean(ann.get("attributes", {})),
            "points": deep_clean(ann["segmentation"][0])
        }

        item["annotations"].append(datumaro_ann)


# --------------------------------------------------
# STEP 6: Write Datumaro job files
# --------------------------------------------------
print("💾 Writing Datumaro job files")

for job_id, data in job_data.items():
    out = OUT_DIR / f"job_{job_id}_annotations.json"
    with open(out, "w") as f:
        json.dump(data, f, indent=2)

    ann_count = sum(len(i["annotations"]) for i in data["items"])
    print(f"✅ Job {job_id}: {ann_count} annotations written")

print("🎉 DONE — attributes preserved end-to-end")
