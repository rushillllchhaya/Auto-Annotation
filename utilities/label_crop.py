import os
import cv2
import json
import numpy as np
from tqdm import tqdm
from pycocotools.coco import COCO



# ================= CONFIG =================
COCO_JSON = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/images/annotations/instances_default.json"
IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/images"
OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2/cropped_by_label"
USE_MASK = True   # True = segmentation mask, False = bbox crop
MIN_AREA = 100    # ignore tiny crops (pixels)
# =========================================

os.makedirs(OUTPUT_DIR, exist_ok=True)

coco = COCO(COCO_JSON)

# category_id -> category_name
cat_id_to_name = {cat["id"]: cat["name"] for cat in coco.loadCats(coco.getCatIds())}

img_ids = coco.getImgIds()

for img_id in tqdm(img_ids, desc="Processing images"):
    img_info = coco.loadImgs(img_id)[0]
    img_path = os.path.join(IMAGE_DIR, img_info["file_name"])

    image = cv2.imread(img_path)
    if image is None:
        continue

    anns = coco.loadAnns(coco.getAnnIds(imgIds=img_id))

    for idx, ann in enumerate(anns):
        cat_name = cat_id_to_name[ann["category_id"]]
        label_dir = os.path.join(OUTPUT_DIR, cat_name)
        os.makedirs(label_dir, exist_ok=True)

        if USE_MASK and "segmentation" in ann:
            mask = coco.annToMask(ann)
            if mask.sum() < MIN_AREA:
                continue

            masked = cv2.bitwise_and(image, image, mask=mask)

            ys, xs = np.where(mask > 0)
            x1, x2 = xs.min(), xs.max()
            y1, y2 = ys.min(), ys.max()

            crop = masked[y1:y2, x1:x2]

        else:
            x, y, w, h = map(int, ann["bbox"])
            if w * h < MIN_AREA:
                continue
            crop = image[y:y+h, x:x+w]

        if crop.size == 0:
            continue

        out_name = f"{os.path.splitext(img_info['file_name'])[0]}_{idx}.jpg"
        out_path = os.path.join(label_dir, out_name)
        cv2.imwrite(out_path, crop)

print("✅ Cropping completed successfully.")
