import os
import json
import cv2
import numpy as np

# =========================
# CONFIG
# =========================
BASE_DIR = "Umbergaum_2"
IMAGE_DIR = os.path.join(BASE_DIR, "images")
COCO_JSON = os.path.join(BASE_DIR, "output", "coco.json")
OUT_DIR = os.path.join(BASE_DIR, "cropped_objects_yolo")

CLASS_NAME = "mask"  # 🔑 force single class

os.makedirs(OUT_DIR, exist_ok=True)

# =========================
# HELPERS
# =========================
def polygon_to_mask(poly, h, w):
    mask = np.zeros((h, w), dtype=np.uint8)
    pts = np.array(poly, dtype=np.int32).reshape(-1, 2)
    cv2.fillPoly(mask, [pts], 255)
    return mask

# =========================
# MAIN
# =========================
def main():
    print("📄 Loading COCO annotations...")
    with open(COCO_JSON, "r") as f:
        coco = json.load(f)

    images = {img["id"]: img for img in coco["images"]}
    annotations = coco["annotations"]

    print(f"🖼 Images     : {len(images)}")
    print(f"🧩 Masks      : {len(annotations)}")
    print(f"📦 Output dir : {OUT_DIR}")

    for ann in annotations:
        img_info = images[ann["image_id"]]
        img_path = os.path.join(IMAGE_DIR, img_info["file_name"])

        image = cv2.imread(img_path, cv2.IMREAD_COLOR)
        if image is None:
            continue

        h, w = image.shape[:2]

        # COCO polygon → mask
        poly = ann["segmentation"][0]
        mask = polygon_to_mask(poly, h, w)

        # Apply mask
        masked = cv2.bitwise_and(image, image, mask=mask)

        # Tight bounding box
        ys, xs = np.where(mask > 0)
        if len(xs) == 0 or len(ys) == 0:
            continue

        x1, x2 = xs.min(), xs.max()
        y1, y2 = ys.min(), ys.max()

        crop = masked[y1:y2+1, x1:x2+1]

        # Convert to RGBA (transparent bg)
        alpha = mask[y1:y2+1, x1:x2+1]
        rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
        rgba[:, :, 3] = alpha

        # Save
        base = os.path.splitext(img_info["file_name"])[0]
        out_name = f"{base}_{CLASS_NAME}_{ann['id']:05d}.png"
        out_path = os.path.join(OUT_DIR, out_name)

        cv2.imwrite(out_path, rgba)

    print("\n✅ DONE")
    print(f"📂 Cropped objects saved to: {OUT_DIR}")

# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    main()
