# import cv2

# # Load image
# image = cv2.imread("/home/wi/work/py_ws/Auto_Annotation/Umbergaum_2/IN-UMBERGAUM-LP-24-09-2025-VU0002_20251222_111030_.jpeg")
# assert image is not None, "Image not found"

# # Select ROI
# roi = cv2.selectROI(
#     windowName="Draw ROI",
#     img=image,
#     showCrosshair=True,
#     fromCenter=False
# )

# # roi = (x, y, w, h)
# x, y, w, h = roi

# if w > 0 and h > 0:
#     cropped = image[y:y+h, x:x+w]
#     cv2.imshow("Cropped ROI", cropped)
#     cv2.imwrite("roi_crop.jpg", cropped)

# cv2.waitKey(0)
# cv2.destroyAllWindows()
import cv2
import os
import json

# =========================
# CONFIG
# =========================
IMAGE_PATH = "/home/wi/work/py_ws/Auto_Annotation/Umbergaum_2/IN-UMBERGAUM-LP-24-09-2025-VU0002_20251222_111030_.jpeg"
OUTPUT_DIR = "roi_output"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================
# LOAD IMAGE
# =========================
image = cv2.imread(IMAGE_PATH)
assert image is not None, "Image not found"

image_name = os.path.splitext(os.path.basename(IMAGE_PATH))[0]

# =========================
# SELECT ROI
# =========================
roi = cv2.selectROI(
    windowName="Draw ROI",
    img=image,
    showCrosshair=True,
    fromCenter=False
)

x, y, w, h = roi

if w > 0 and h > 0:
    # -------------------------
    # CROP IMAGE
    # -------------------------
    cropped = image[y:y+h, x:x+w]

    # -------------------------
    # SAVE CROPPED IMAGE
    # -------------------------
    roi_image_path = os.path.join(
        OUTPUT_DIR,
        f"{image_name}_roi.jpg"
    )
    cv2.imwrite(roi_image_path, cropped)

    # -------------------------
    # SAVE COORDINATES (JSON)
    # -------------------------
    roi_data = {
        "image": image_name,
        "roi_format": "x, y, width, height",
        "x": int(x),
        "y": int(y),
        "width": int(w),
        "height": int(h),
        "x2": int(x + w),
        "y2": int(y + h)
    }

    roi_json_path = os.path.join(
        OUTPUT_DIR,
        f"{image_name}_roi.json"
    )

    with open(roi_json_path, "w") as f:
        json.dump(roi_data, f, indent=4)

    print(f"✅ ROI image saved: {roi_image_path}")
    print(f"✅ ROI coordinates saved: {roi_json_path}")

else:
    print("❌ No ROI selected")

cv2.waitKey(0)
cv2.destroyAllWindows()
