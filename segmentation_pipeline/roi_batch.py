import cv2
import os
import json

# =========================
# CONFIG
# =========================
IMAGE_DIR = "/home/wi/work/py_ws/Auto_Annotation/Umbergaum_2"
OUTPUT_DIR = "roi_results_umbergaum_2"
SAVE_ROI_CONFIG = True
ROI_CONFIG_PATH = "roi_results_umbergaum_2_roi_config.json"

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# LOAD IMAGE LIST
# =========================
image_files = sorted([
    f for f in os.listdir(IMAGE_DIR)
    if f.lower().endswith(VALID_EXTENSIONS)
])

assert len(image_files) > 0, "No images found"

# =========================
# STEP 1 — DRAW ROI ON FIRST IMAGE
# =========================
first_image_path = os.path.join(IMAGE_DIR, image_files[0])
first_image = cv2.imread(first_image_path)
assert first_image is not None

roi = cv2.selectROI(
    "Draw ROI (applies to all images)",
    first_image,
    showCrosshair=True,
    fromCenter=False
)

cv2.destroyAllWindows()

x, y, w, h = roi
if w == 0 or h == 0:
    raise RuntimeError("ROI not selected")

print(f"ROI selected: x={x}, y={y}, w={w}, h={h}")

# =========================
# OPTIONAL — SAVE ROI CONFIG
# =========================
if SAVE_ROI_CONFIG:
    roi_config = {
        "roi_format": "x, y, width, height",
        "x": int(x),
        "y": int(y),
        "width": int(w),
        "height": int(h)
    }
    with open(ROI_CONFIG_PATH, "w") as f:
        json.dump(roi_config, f, indent=4)

# =========================
# STEP 2 — APPLY ROI TO ALL IMAGES
# =========================
for filename in image_files:
    image_path = os.path.join(IMAGE_DIR, filename)
    image = cv2.imread(image_path)

    if image is None:
        print(f"⚠️ Skipping {filename}")
        continue

    H, W = image.shape[:2]

    if x + w > W or y + h > H:
        print(f"❌ ROI out of bounds for {filename}")
        continue

    roi_crop = image[y:y+h, x:x+w]

    out_path = os.path.join(
        OUTPUT_DIR,
        os.path.splitext(filename)[0] + "_roi.jpg"
    )

    cv2.imwrite(out_path, roi_crop)

print("✅ ROI applied to entire folder")
