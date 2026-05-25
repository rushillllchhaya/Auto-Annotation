import json

# Paths
datumaro_json = "/home/wi/Desktop/annotations/instances_default.json"
coco_json = "/media/wi/ssd_hub/Avinash_work/output_v6/coco_with_portfolio.json"
output_json = "/home/wi/Desktop/annotations/instances_default_updated.json"

# Load files
with open(datumaro_json, "r") as f:
    datumaro = json.load(f)

with open(coco_json, "r") as f:
    coco = json.load(f)

# Build image filename → id map
image_name_to_id = {
    img["file_name"]: img["id"]
    for img in datumaro["images"]
}

# Get max image ID safely
if datumaro["images"]:
    max_image_id = max(img["id"] for img in datumaro["images"])
else:
    max_image_id = 0

# Get max annotation ID safely
if datumaro["annotations"]:
    max_ann_id = max(ann["id"] for ann in datumaro["annotations"])
else:
    max_ann_id = 0

# Merge images
for img in coco["images"]:
    if img["file_name"] not in image_name_to_id:
        max_image_id += 1
        new_img = img.copy()
        new_img["id"] = max_image_id
        datumaro["images"].append(new_img)
        image_name_to_id[img["file_name"]] = max_image_id

# Build coco image id → new id map
coco_imgid_to_new = {}
for img in coco["images"]:
    coco_imgid_to_new[img["id"]] = image_name_to_id[img["file_name"]]

# Merge annotations
for ann in coco["annotations"]:
    max_ann_id += 1
    new_ann = ann.copy()
    new_ann["id"] = max_ann_id
    new_ann["image_id"] = coco_imgid_to_new[ann["image_id"]]
    datumaro["annotations"].append(new_ann)

# Copy categories if datumaro has none
if not datumaro.get("categories") and coco.get("categories"):
    datumaro["categories"] = coco["categories"]

# Save updated file
with open(output_json, "w") as f:
    json.dump(datumaro, f)

print("Merged annotation saved to:", output_json)
