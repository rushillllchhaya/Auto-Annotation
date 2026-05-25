# import os
# import json
# import cv2

# # =========================================================
# # PATHS
# # =========================================================
# BASE = "auto_annotation_pipeline/portfolio_output_6"

# PORTFOLIO_DIR = BASE
# QUERY_IMG_DIR = os.path.join(BASE, "query_images")
# OUT_DIR = os.path.join(BASE, "visualized_portfolio")

# os.makedirs(OUT_DIR, exist_ok=True)

# # =========================================================
# # CONFIG
# # =========================================================
# IGNORE_FILES = {"portfolio_summary.csv"}

# # order of labels to display
# DISPLAY_ORDER = [
#     "by_category",
#     "by_colour",
#     "by_material",
#     "by_grade",
#     "by_application",
#     "by_general_application_categories",
#     "by_cap_material",
#     "by_feature",
#     "by_generic_material_type",
#     "by_damage",
# ]

# # =========================================================
# # VISUALIZE
# # =========================================================
# count = 0

# for fname in os.listdir(PORTFOLIO_DIR):
#     if not fname.endswith(".json"):
#         continue
#     if fname in IGNORE_FILES:
#         continue

#     json_path = os.path.join(PORTFOLIO_DIR, fname)

#     with open(json_path, "r") as f:
#         data = json.load(f)

#     query_image = data.get("query_image")
#     if not query_image:
#         continue

#     img_path = os.path.join(QUERY_IMG_DIR, query_image)
#     if not os.path.exists(img_path):
#         print("⚠ Missing image:", query_image)
#         continue

#     img = cv2.imread(img_path)
#     if img is None:
#         continue

#     # ---------- BUILD LABEL TEXT ----------
#     y = 25
#     dy = 22

#     cv2.rectangle(img, (0, 0), (img.shape[1], 300), (0, 0, 0), -1)

#     cv2.putText(
#         img,
#         f"FILE: {query_image}",
#         (10, y),
#         cv2.FONT_HERSHEY_SIMPLEX,
#         0.6,
#         (0, 255, 255),
#         2
#     )

#     y += dy

#     portfolio = data.get("portfolio", {})

#     for key in DISPLAY_ORDER:
#         info = portfolio.get(key)
#         if not info:
#             continue

#         label = info.get("label", "UNKNOWN")
#         sim = info.get("similarity", None)

#         text = f"{key.replace('by_', '')}: {label}"
#         if sim is not None:
#             text += f" ({sim:.2f})"

#         cv2.putText(
#             img,
#             text,
#             (10, y),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.5,
#             (255, 255, 255),
#             1
#         )
#         y += dy

#     out_path = os.path.join(OUT_DIR, query_image)
#     cv2.imwrite(out_path, img)

#     count += 1

#     if count % 500 == 0:
#         print(f"✔ Visualized {count} portfolios")

# print(f"\n✅ DONE")
# print(f"📂 Output folder : {OUT_DIR}")
# print(f"🧠 Total images  : {count}")
import os
import json
import cv2
import numpy as np

# =========================================================
# PATHS
# =========================================================
BASE = "auto_annotation_pipeline/portfolio_output_6"

PORTFOLIO_DIR = BASE
QUERY_IMG_DIR = os.path.join(BASE, "query_images")
OUT_DIR = os.path.join(BASE, "visualized_portfolio_fixed")

os.makedirs(OUT_DIR, exist_ok=True)

# =========================================================
# DISPLAY CONFIG
# =========================================================
DISPLAY_ORDER = [
    "by_category",
    "by_colour",
    "by_material",
    "by_grade",
    "by_application",
    "by_general_application_categories",
    "by_cap_material",
    "by_feature",
    "by_generic_material_type",
    "by_damage",
]

FONT = cv2.FONT_HERSHEY_SIMPLEX
FONT_SCALE = 0.45
FONT_THICKNESS = 1
LINE_HEIGHT = 20
MARGIN = 8

# =========================================================
# VISUALIZE
# =========================================================
count = 0

for fname in os.listdir(PORTFOLIO_DIR):
    if not fname.endswith(".json"):
        continue
    if fname == "portfolio_summary.csv":
        continue

    json_path = os.path.join(PORTFOLIO_DIR, fname)

    with open(json_path, "r") as f:
        data = json.load(f)

    query_image = data.get("query_image")
    if not query_image:
        continue

    img_path = os.path.join(QUERY_IMG_DIR, query_image)
    if not os.path.exists(img_path):
        print("⚠ Missing image:", query_image)
        continue

    img = cv2.imread(img_path)
    if img is None:
        continue

    portfolio = data.get("portfolio", {})

    # -------- BUILD TEXT LINES --------
    lines = [f"FILE: {query_image}"]

    for key in DISPLAY_ORDER:
        info = portfolio.get(key)
        if not info:
            continue

        label = info.get("label", "UNKNOWN")
        sim = info.get("similarity", None)

        text = f"{key.replace('by_', '')}: {label}"
        if sim is not None:
            text += f" ({sim:.2f})"

        lines.append(text)

    # -------- CALCULATE TEXT BOX SIZE --------
    box_height = MARGIN * 2 + len(lines) * LINE_HEIGHT
    box_width = img.shape[1]

    # -------- CREATE NEW CANVAS (TEXT ABOVE IMAGE) --------
    canvas = np.zeros(
        (box_height + img.shape[0], img.shape[1], 3),
        dtype=np.uint8
    )

    # black background for text
    canvas[:box_height, :] = (0, 0, 0)

    # place image below
    canvas[box_height:, :] = img

    # -------- DRAW TEXT --------
    y = MARGIN + LINE_HEIGHT

    for i, line in enumerate(lines):
        color = (0, 255, 255) if i == 0 else (255, 255, 255)

        cv2.putText(
            canvas,
            line,
            (MARGIN, y),
            FONT,
            FONT_SCALE,
            color,
            FONT_THICKNESS,
            cv2.LINE_AA
        )
        y += LINE_HEIGHT

    # -------- SAVE --------
    out_path = os.path.join(OUT_DIR, query_image)
    cv2.imwrite(out_path, canvas)

    count += 1
    if count % 500 == 0:
        print(f"✔ Visualized {count} portfolios")

print("\n✅ DONE")
print(f"📂 Output folder : {OUT_DIR}")
print(f"🧠 Total images  : {count}")
