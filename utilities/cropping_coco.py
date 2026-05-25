import os
import cv2
import numpy as np
from tqdm import tqdm
from pycocotools.coco import COCO

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
COCO_JSON = "data/output/coco.json"
IMAGE_ROOT = "data/downloaded_images"
OUTPUT_DIR = "data/cropped_by_label_polygon"

MIN_AREA = 200
PAD_RATIO = 0.05

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# LOAD COCO
# --------------------------------------------------
coco = COCO(COCO_JSON)

cat_id_to_name = {
    cat["id"]: cat["name"]
    for cat in coco.loadCats(coco.getCatIds())
}

img_ids = coco.getImgIds()

# --------------------------------------------------
# CROP USING POLYGON (NO MASKING)
# --------------------------------------------------
for img_id in tqdm(img_ids, desc="Polygon-tight cropping"):

    img_info = coco.loadImgs(img_id)[0]
    img_path = os.path.join(IMAGE_ROOT, img_info["file_name"])

    image = cv2.imread(img_path)
    if image is None:
        continue

    H, W = image.shape[:2]

    ann_ids = coco.getAnnIds(imgIds=img_id)
    anns = coco.loadAnns(ann_ids)

    for idx, ann in enumerate(anns):

        if "segmentation" not in ann:
            continue

        seg = ann["segmentation"]
        if not isinstance(seg, list) or len(seg) == 0:
            continue

        # Collect all polygon points
        xs, ys = [], []
        for poly in seg:
            xs.extend(poly[0::2])
            ys.extend(poly[1::2])

        if len(xs) == 0 or len(ys) == 0:
            continue

        x1, x2 = int(min(xs)), int(max(xs))
        y1, y2 = int(min(ys)), int(max(ys))

        if (x2 - x1) * (y2 - y1) < MIN_AREA:
            continue

        # Padding
        pad_x = int((x2 - x1) * PAD_RATIO)
        pad_y = int((y2 - y1) * PAD_RATIO)

        x1 = max(0, x1 - pad_x)
        y1 = max(0, y1 - pad_y)
        x2 = min(W, x2 + pad_x)
        y2 = min(H, y2 + pad_y)

        crop = image[y1:y2, x1:x2]
        if crop.size == 0:
            continue

        label = cat_id_to_name.get(
            ann["category_id"], "unknown"
        )

        out_dir = os.path.join(OUTPUT_DIR, label)
        os.makedirs(out_dir, exist_ok=True)

        out_name = (
            f"{os.path.splitext(img_info['file_name'])[0]}"
            f"_obj{idx}.jpg"
        )
        cv2.imwrite(
            os.path.join(out_dir, out_name),
            crop
        )

print("\n✅ Polygon-tight cropping completed")
print(f"➡ Output: {OUTPUT_DIR}")
