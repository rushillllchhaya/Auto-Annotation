# import json
# import re
# import os
# from pathlib import Path

# INPUT_COCO = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/coco_with_official_categories.json"
# OUTPUT_COCO = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/output_coco_material_updated.json"


# # def extract_date_time(filename):
# #     """
# #     Extract YYYYMMDD and HHMMSS from filename
# #     """
# #     match = re.search(r"(202601\d{2})_(\d{6})", filename)
# #     if match:
# #         return match.group(1), int(match.group(2))
# #     return None, None


# # def infer_colour_from_filename(filename):
# #     """
# #     Infer colour from filename keywords
# #     """
# #     name = filename.lower()

# #     if "red" in name:
# #         return "Red"
# #     if "pink" in name:
# #         return "Pink"
# #     if "yellow" in name:
# #         return "Yellow"
# #     if "purple" in name:
# #         return "Purple"

# #     return None


# # def get_material_and_colour(filename):
# #     date, time = extract_date_time(filename)

# #     if date is None:
# #         return None

# #     # ---------- 20260123 ----------
# #     if date == "20260123" and 163748 <= time <= 174032:
# #         return "PP", "Clear"

# #     # ---------- 20260124 ----------
# #     if date == "20260124":

# #         if 112937 <= time <= 190728:
# #             return "PP", "Clear"

# #         if 190731 <= time <= 191543:
# #             return "HDPE", "White"

# #         if 212120 <= time <= 212509:
# #             return "PP", "Clear"

# #     # ---------- 20260125 ----------
# #     if "20260125" in filename:
# #         return "PP", "Clear"

# #     # ---------- 20260127 ----------
# #     if date == "20260127":

# #         if 101956 <= time <= 102338:
# #             return "PP", "Clear"

# #         if 102556 <= time <= 110559:
# #             return "HDPE", "White"

# #         if 114538 <= time <= 131409:
# #             return "HDPE", "Blue"

# #         if 133115 <= time <= 140742:
# #             return "HDPE", "Blue"

# #         if 141730 <= time <= 143145:
# #             return "PP", "Blue"

# #         # Multi-colour PP (from filename)
# #         if 145948 <= time <= 151536:
# #             colour = infer_colour_from_filename(filename)
# #             return "PP", colour

# #         if 160009 <= time <= 161547:
# #             return "PP", "Colour"

# #         if 162120 <= time <= 162827:
# #             return "PP", "White"

# #     return None


# # def main():
# #     with open(INPUT_COCO, "r") as f:
# #         coco = json.load(f)

# #     image_map = {img["id"]: img["file_name"] for img in coco["images"]}

# #     updated = 0
# #     colour_not_found = 0

# #     for ann in coco["annotations"]:
# #         filename = image_map.get(ann["image_id"], "")
# #         result = get_material_and_colour(filename)

# #         if result:
# #             material, colour = result

# #             ann.setdefault("attributes", {})
# #             ann["attributes"]["Material"] = material

# #             if colour:
# #                 ann["attributes"]["Colour"] = colour
# #             else:
# #                 colour_not_found += 1

# #             updated += 1

# #     with open(OUTPUT_COCO, "w") as f:
# #         json.dump(coco, f, indent=2)

# #     print("✅ COCO annotation update complete")
# #     print(f"   Updated annotations : {updated}")
# #     print(f"   Colour not detected : {colour_not_found}")
# #     print(f"   Output file         : {OUTPUT_COCO}")


# # if __name__ == "__main__":
# #     main()


# def extract_date_time(filename):
#     """
#     Extract YYYYMMDD and HHMMSS from filename
#     """
#     match = re.search(r"(202601\d{2})_(\d{6})", filename)
#     if match:
#         return match.group(1), int(match.group(2))
#     return None, None


# def infer_colour_from_filename(filename):
#     """
#     Detect mixed colours from filename
#     Red / Pink / Yellow / Purple → Mixed
#     """
#     name = filename.lower()

#     for key in ["red", "pink", "yellow", "purple"]:
#         if key in name:
#             return "mixed"

#     return None


# # def normalize_colour(raw_colour):
# #     """
# #     Convert rule colour → CVAT enum value
# #     """
# #     if raw_colour is None:
# #         return None

# #     raw = raw_colour.lower()

# #     if raw == "clear":
# #         return "Clear transparent"

# #     if raw == "white":
# #         return "White opaque"

# #     if raw == "blue":
# #         return "Blue opaque"

# #     if raw == "colour":
# #         return "Coloured opaque"

# #     if raw == "mixed":
# #         return "Mixed"

# #     return None


# # def get_material_and_colour(filename):
# #     date, time = extract_date_time(filename)

# #     if date is None:
# #         return None

# #     # ---------- 20260123 ----------
# #     if date == "20260123" and 163748 <= time <= 174032:
# #         return "PP", "clear"

# #     # ---------- 20260124 ----------
# #     if date == "20260124":

# #         if 112937 <= time <= 190728:
# #             return "PP", "clear"

# #         if 190731 <= time <= 191543:
# #             return "HDPE", "white"

# #         if 212120 <= time <= 212509:
# #             return "PP", "clear"

# #     # ---------- 20260125 ----------
# #     if "20260125" in filename:
# #         return "PP", "clear"

# #     # ---------- 20260127 ----------
# #     if date == "20260127":

# #         if 101956 <= time <= 102338:
# #             return "PP", "clear"

# #         if 102556 <= time <= 110559:
# #             return "HDPE", "white"

# #         if 114538 <= time <= 131409:
# #             return "HDPE", "blue"

# #         if 133115 <= time <= 140742:
# #             return "HDPE", "blue"

# #         if 141730 <= time <= 143145:
# #             return "PP", "blue"

# #         if 145948 <= time <= 151536:
# #             colour = infer_colour_from_filename(filename)
# #             return "PP", colour

# #         if 160009 <= time <= 161547:
# #             return "PP", "colour"

# #         if 162120 <= time <= 162827:
# #             return "PP", "white"

# #     return None

# def normalize_colour(raw_colour):
#     if raw_colour is None:
#         return None

#     raw = raw_colour.lower()

#     if raw == "clear":
#         return "Clear transparent"

#     if raw == "white":
#         return "White opaque"

#     if raw == "blue":
#         return "Blue opaque"

#     if raw == "red":
#         return "Red opaque"

#     if raw == "yellow":
#         return "Yellow opaque"

#     if raw in {"pink", "purple", "colour"}:
#         return "Coloured opaque"

#     if raw == "mixed":
#         return "Mixed"

#     return None


# def main():
#     with open(INPUT_COCO, "r") as f:
#         coco = json.load(f)

#     image_map = {img["id"]: img["file_name"] for img in coco["images"]}

#     updated = 0
#     colour_skipped = 0

#     for ann in coco["annotations"]:
#         filename = image_map.get(ann["image_id"], "")
#         result = get_material_and_colour(filename)

#         if not result:
#             continue

#         material, raw_colour = result

#         ann.setdefault("attributes", {})
#         ann["attributes"]["Material"] = material

#         final_colour = normalize_colour(raw_colour)
#         if final_colour:
#             ann["attributes"]["Colour"] = final_colour
#         else:
#             colour_skipped += 1

#         updated += 1

#     # Ensure output directory exists
#     os.makedirs(os.path.dirname(OUTPUT_COCO), exist_ok=True)

#     with open(OUTPUT_COCO, "w") as f:
#         json.dump(coco, f, indent=2)

#     print("✅ COCO annotation update completed")
#     print(f"   Updated annotations : {updated}")
#     print(f"   Colour skipped      : {colour_skipped}")
#     print(f"   Output file         : {OUTPUT_COCO}")


# if __name__ == "__main__":
#     main()



import json
import re
import os

# =========================================================
# PATHS
# =========================================================
INPUT_COCO = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/coco_with_official_categories.json"
OUTPUT_COCO = "/home/wi/Avinash_Works/Auto_Annotation/auto_annotation_pipeline/output_v5/output_coco_material_updated.json"


# =========================================================
# DATE + TIME EXTRACTION
# =========================================================
def extract_date_time(filename):
    """
    Extract YYYYMMDD and HHMMSS from filename
    """
    match = re.search(r"(202601\d{2})_(\d{6})", filename)
    if match:
        return match.group(1), int(match.group(2))
    return None, None


# =========================================================
# COLOUR DETECTION (RAW)
# =========================================================
COLOUR_KEYWORDS = {
    "red": "red",
    "yellow": "yellow",
    "blue": "blue",
    "white": "white",
    "clear": "clear",
    "pink": "pink",
    "purple": "purple",
}

MULTI_COLOUR_HINTS = [
    "mixed",
    "multi",
    "colour",
    "color"
]


def infer_colour_from_filename(filename):
    """
    Infer raw colour or mixed from filename
    """
    name = filename.lower()

    found = set()
    for key in COLOUR_KEYWORDS:
        if key in name:
            found.add(key)

    # More than one explicit colour → mixed
    if len(found) >= 2:
        return "mixed"

    # Exactly one colour
    if len(found) == 1:
        return list(found)[0]

    # Explicit multi-colour hints
    for hint in MULTI_COLOUR_HINTS:
        if hint in name:
            return "mixed"

    return None


# =========================================================
# NORMALIZE → CVAT ENUM (FINAL RULES)
# =========================================================
def normalize_colour(raw_colour):
    """
    Final CVAT colour mapping
    """
    if raw_colour is None:
        return None

    raw = raw_colour.lower()

    if raw == "clear":
        return "Clear transparent"

    if raw == "white":
        return "White opaque"

    if raw == "blue":
        return "Blue opaque"

    if raw == "red":
        return "Red opaque"

    if raw == "yellow":
        return "Yellow opaque"

    if raw in {"pink", "purple", "colour"}:
        return "Coloured opaque"

    if raw == "mixed":
        return "Mixed"

    return None


# =========================================================
# MATERIAL + COLOUR RULES (TIME-BASED)
# =========================================================
def get_material_and_colour(filename):
    date, time = extract_date_time(filename)
    if date is None:
        return None

    # ---------- 2026-01-23 ----------
    if date == "20260123" and 163748 <= time <= 174032:
        return "PP", "clear"

    # ---------- 2026-01-24 ----------
    if date == "20260124":
        if 112937 <= time <= 190728:
            return "PP", "clear"

        if 190731 <= time <= 191543:
            return "HDPE", "white"

        if 212120 <= time <= 212509:
            return "PP", "clear"

    # ---------- 2026-01-25 ----------
    if "20260125" in filename:
        return "PP", "clear"

    # ---------- 2026-01-27 ----------
    if date == "20260127":

        if 101956 <= time <= 102338:
            return "PP", "clear"

        if 102556 <= time <= 110559:
            return "HDPE", "white"

        if 114538 <= time <= 131409:
            return "HDPE", "blue"

        if 133115 <= time <= 140742:
            return "HDPE", "blue"

        if 141730 <= time <= 143145:
            return "PP", "blue"

        # ---- MULTI-COLOUR BATCH ----
        if 145948 <= time <= 151536:
            colour = infer_colour_from_filename(filename)
            return "PP", colour or "mixed"

        if 160009 <= time <= 161547:
            return "PP", "colour"

        if 162120 <= time <= 162827:
            return "PP", "white"

    return None


# =========================================================
# MAIN UPDATE LOGIC
# =========================================================
def main():
    with open(INPUT_COCO, "r") as f:
        coco = json.load(f)

    image_map = {img["id"]: img["file_name"] for img in coco["images"]}

    updated = 0
    colour_skipped = 0

    for ann in coco["annotations"]:
        filename = image_map.get(ann["image_id"], "")
        result = get_material_and_colour(filename)

        if not result:
            continue

        material, raw_colour = result

        ann.setdefault("attributes", {})
        ann["attributes"]["Material"] = material

        final_colour = normalize_colour(raw_colour)
        if final_colour:
            ann["attributes"]["Colour"] = final_colour
        else:
            colour_skipped += 1

        updated += 1

    os.makedirs(os.path.dirname(OUTPUT_COCO), exist_ok=True)

    with open(OUTPUT_COCO, "w") as f:
        json.dump(coco, f, indent=2)

    print("✅ COCO annotation update completed")
    print(f"   Updated annotations : {updated}")
    print(f"   Colour skipped      : {colour_skipped}")
    print(f"   Output file         : {OUTPUT_COCO}")


if __name__ == "__main__":
    main()
