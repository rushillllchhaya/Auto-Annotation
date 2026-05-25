import json
from collections import defaultdict
from copy import deepcopy

# ---------------- CONFIG ----------------
INPUT_COCO = "Umbergaum_2/images/annotations/coco.json"
OUTPUT_COCO = "Umbergaum_2/images/annotations/coco_no_largest.json"
# ----------------------------------------

# Load COCO
with open(INPUT_COCO, "r") as f:
    coco = json.load(f)

# Group annotations by image_id
anns_by_image = defaultdict(list)
for ann in coco["annotations"]:
    anns_by_image[ann["image_id"]].append(ann)

cleaned_annotations = []
removed = 0

# Process each image
for image_id, anns in anns_by_image.items():

    # If 0 or 1 annotation → keep as-is
    if len(anns) <= 1:
        cleaned_annotations.extend(anns)
        continue

    # Find largest-area annotation
    largest_ann = max(anns, key=lambda a: a["area"])

    for ann in anns:
        if ann["id"] != largest_ann["id"]:
            cleaned_annotations.append(ann)
        else:
            removed += 1

# Write cleaned COCO
cleaned_coco = deepcopy(coco)
cleaned_coco["annotations"] = cleaned_annotations

with open(OUTPUT_COCO, "w") as f:
    json.dump(cleaned_coco, f)

print(f"[DONE] Removed {removed} largest-area annotations")
print(f"[SAVED] {OUTPUT_COCO}")
