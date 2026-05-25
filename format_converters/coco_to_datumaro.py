import json
import os
from collections import defaultdict
from pathlib import Path

# =========================================================
# PATHS
# =========================================================
INPUT_COCO = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/output_coco_material_updated.json"
OUTPUT_DATUMARO = "/home/wi/Avinash_Works/Auto_Annotation/data/json_folder/coco_converted_datumaro.json"

# =========================================================
# OPTIONAL: CATEGORY REMAP (ONLY IF NEEDED)
# =========================================================
# If your label IDs differ from COCO category IDs, define mapping here
# Example:
# COCO_CAT_TO_LABEL = {1: 0, 2: 1}
COCO_CAT_TO_LABEL = None  # set to dict if needed


# =========================================================
# COCO → DATUMARO
# =========================================================
def coco_to_datumaro():
    with open(INPUT_COCO, "r") as f:
        coco = json.load(f)

    images = {img["id"]: img for img in coco["images"]}
    anns_by_image = defaultdict(list)

    for ann in coco["annotations"]:
        anns_by_image[ann["image_id"]].append(ann)

    datumaro = {"items": []}
    converted = 0

    for img_id, img in images.items():
        file_name = img["file_name"]

        item = {
            "id": file_name,   # ✅ SAFE UNIQUE ID
            "annotations": []
        }

        for ann in anns_by_image.get(img_id, []):
            segmentation = ann.get("segmentation", [])
            if not segmentation:
                continue

            # COCO polygon → Datumaro points
            points = segmentation[0]

            label_id = ann["category_id"]
            if COCO_CAT_TO_LABEL is not None:
                label_id = COCO_CAT_TO_LABEL.get(label_id)
                if label_id is None:
                    continue

            item["annotations"].append({
                "label_id": int(label_id),
                "attributes": ann.get("attributes", {}),
                "points": points
            })

            converted += 1

        if item["annotations"]:
            datumaro["items"].append(item)

    os.makedirs(os.path.dirname(OUTPUT_DATUMARO), exist_ok=True)
    with open(OUTPUT_DATUMARO, "w") as f:
        json.dump(datumaro, f, indent=2)

    print("✅ COCO → Datumaro conversion complete")
    print(f"   Images converted     : {len(datumaro['items'])}")
    print(f"   Annotations converted: {converted}")
    print(f"   Output file           : {OUTPUT_DATUMARO}")


if __name__ == "__main__":
    coco_to_datumaro()
