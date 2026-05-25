
import os
import json
import re
from collections import defaultdict

BASE_DIR = "auto_annotation_pipeline"
COCO_IN = f"{BASE_DIR}/output_v2/coco.json"
PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_6"
COCO_OUT = f"{BASE_DIR}/output_v2/coco_with_portfolio.json"

ATTR_MAP = {
    "by_colour": "Colour",
    "by_material": "Material",
    "by_grade": "Grade",
    "by_application": "Application",
    "by_general_application_categories": "General Application Categories",
}

def canonical_image_id(name: str) -> str:
    name = os.path.basename(name)
    name = os.path.splitext(name)[0]
    name = name.lower()
    name = re.sub(r"__obj\d+$", "", name)
    name = re.sub(r"_\d{8}_\d{6}.*$", "", name)
    return name.strip("_")

def normalize_label(val: str) -> str:
    return val.replace("_", " ").title()

# ---------------- LOAD COCO ----------------
with open(COCO_IN) as f:
    coco = json.load(f)

anns_by_image = defaultdict(list)
for ann in coco["annotations"]:
    anns_by_image[ann["image_id"]].append(ann)

imgid_to_key = {
    img["id"]: canonical_image_id(img["file_name"])
    for img in coco["images"]
}

print("🔍 COCO SAMPLE KEYS:", list(imgid_to_key.values())[:3])

# ---------------- LOAD PORTFOLIO ----------------
portfolio_map = {}

for fname in os.listdir(PORTFOLIO_DIR):
    if not fname.endswith(".json"):
        continue

    with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
        data = json.load(f)

    key = canonical_image_id(data["query_image"])
    portfolio_map[key] = data["portfolio"]

print(f"✔ Loaded {len(portfolio_map)} portfolio files")
print("🔍 PORTFOLIO SAMPLE KEYS:", list(portfolio_map.keys())[:3])

# ---------------- CATEGORIES ----------------
category_names = sorted({
    p["by_category"]["label"]
    for p in portfolio_map.values()
})

cat_name_to_id = {n: i + 1 for i, n in enumerate(category_names)}
coco["categories"] = [{"id": v, "name": k} for k, v in cat_name_to_id.items()]

# ---------------- MERGE ----------------
updated = 0
printed = False

for image_id, anns in anns_by_image.items():
    key = imgid_to_key[image_id]
    portfolio = portfolio_map.get(key)
    if not portfolio:
        continue

    # ---------- CATEGORY ----------
    cat_label = portfolio["by_category"]["label"]
    cat_id = cat_name_to_id.get(cat_label, 1)

    # ---------- ATTRIBUTES ----------
    attributes = {}
    for bank, attr in ATTR_MAP.items():
        val = portfolio.get(bank, {}).get("label")
        if val and val != "UNKNOWN":
            attributes[attr] = normalize_label(val)

    # ✅ APPLY TO *ALL* ANNOTATIONS OF THIS IMAGE
    for ann in anns:
        ann["category_id"] = cat_id
        ann["attributes"] = attributes
        updated += 1

    if not printed:
        print("✅ SUCCESS MAPPED IMAGE:", key)
        print("   CATEGORY:", cat_label)
        print("   ATTRIBUTES:", attributes)
        printed = True


print(f"✔ Updated {updated} annotations")

# ---------------- SAVE ----------------
with open(COCO_OUT, "w") as f:
    json.dump(coco, f, indent=2)

print(f"✅ Final COCO written: {COCO_OUT}")

# import os
# import json
# import re
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# BASE_DIR = "auto_annotation_pipeline"
# COCO_IN = f"{BASE_DIR}/output_v2/coco.json"
# PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_6"
# COCO_OUT = f"{BASE_DIR}/output_v2/coco_with_portfolio.json"

# # =========================================================
# # ATTRIBUTE MAP (OFFICIAL VIEW)
# # =========================================================
# ATTR_MAP = {
#     "by_colour": "Colour",
#     "by_material": "Material",
#     "by_grade": "Grade",
#     "by_application": "Application",
#     "by_general_application_categories": "General Application Categories",
# }

# # =========================================================
# # NORMALIZATION (THIS WAS THE REAL BUG)
# # =========================================================
# def normalize_coco_name(name: str) -> str:
#     """
#     Normalize COCO image filename to canonical image id
#     """
#     name = os.path.basename(name)              # remove directories
#     name = os.path.splitext(name)[0]            # remove extension
#     name = re.sub(r"_[0-9]+$", "", name)        # remove _0, _1 (CVAT)
#     return name.lower().strip()

# def normalize_portfolio_name(name: str) -> str:
#     """
#     Normalize portfolio query_image to canonical image id
#     """
#     name = os.path.basename(name)
#     name = os.path.splitext(name)[0]
#     name = re.sub(r"__obj[0-9]+$", "", name)    # remove __obj0
#     return name.lower().strip()

# def normalize_label(val: str) -> str:
#     return val.replace("_", " ").title()

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_IN) as f:
#     coco = json.load(f)

# images = coco["images"]
# annotations = coco["annotations"]

# anns_by_image = defaultdict(list)
# for ann in annotations:
#     anns_by_image[ann["image_id"]].append(ann)

# imgid_to_name = {
#     img["id"]: normalize_coco_name(img["file_name"])
#     for img in images
# }

# print("🔍 COCO SAMPLE KEYS:", list(imgid_to_name.values())[:3])

# # =========================================================
# # LOAD PORTFOLIOS (IMAGE-LEVEL)
# # =========================================================
# portfolio_map = {}

# for fname in os.listdir(PORTFOLIO_DIR):
#     if not fname.endswith(".json"):
#         continue

#     with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
#         data = json.load(f)

#     key = normalize_portfolio_name(data["query_image"])
#     portfolio_map[key] = data["portfolio"]

# print(f"✔ Loaded {len(portfolio_map)} portfolio files")
# print("🔍 PORTFOLIO SAMPLE KEYS:", list(portfolio_map.keys())[:3])

# # =========================================================
# # BUILD CATEGORIES
# # =========================================================
# category_names = sorted({
#     p["by_category"]["label"]
#     for p in portfolio_map.values()
#     if p.get("by_category", {}).get("label") != "UNKNOWN"
# })

# cat_name_to_id = {name: i + 1 for i, name in enumerate(category_names)}

# coco["categories"] = [
#     {"id": cid, "name": name}
#     for name, cid in cat_name_to_id.items()
# ]

# # =========================================================
# # MERGE (PROVEN MATCH LOGIC)
# # =========================================================
# updated = 0
# printed_success = False

# for image_id, anns in anns_by_image.items():
#     base_name = imgid_to_name[image_id]

#     portfolio = portfolio_map.get(base_name)
#     if not portfolio:
#         continue

#     ann = anns[0]  # single object per image (confirmed)

#     # ---------- CATEGORY ----------
#     cat_label = portfolio["by_category"]["label"]
#     ann["category_id"] = cat_name_to_id.get(cat_label, 1)

#     # ---------- ATTRIBUTES ----------
#     attributes = {}
#     for bank, attr_name in ATTR_MAP.items():
#         info = portfolio.get(bank)
#         if not info:
#             continue

#         val = info.get("label")
#         if not val or val == "UNKNOWN":
#             continue

#         attributes[attr_name] = normalize_label(val)

#     ann["attributes"] = attributes
#     updated += 1

#     # 🔥 SUCCESS PRINT (ONCE)
#     if not printed_success:
#         print("✅ SUCCESSFULLY MAPPED IMAGE")
#         print("   IMAGE KEY :", base_name)
#         print("   CATEGORY  :", cat_label)
#         print("   ATTRS     :", attributes)
#         printed_success = True

# print(f"✔ Updated {updated} annotations")

# # =========================================================
# # SAVE
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# print(f"✅ Final COCO written: {COCO_OUT}")
# print(f"🖼 Images      : {len(coco['images'])}")
# print(f"🧩 Annotations : {len(coco['annotations'])}")
# print(f"🏷 Categories  : {len(coco['categories'])}")


# import os
# import json
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# BASE_DIR = "auto_annotation_pipeline"

# COCO_IN = f"{BASE_DIR}/output_v2/coco.json"
# PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_6"
# COCO_OUT = f"{BASE_DIR}/output_v2/coco_with_portfolio.json"

# # =========================================================
# # ATTRIBUTE NAME MAPPING (FIXED)
# # =========================================================
# ATTR_MAP = {
#     "by_colour": "Colour",
#     "by_material": "Material",
#     "by_grade": "Grade",
#     "by_application": "Application",
#     "by_general_application_categories": "General Application Categories",
#     "by_cap_material": "Cap Material",
#     "by_feature": "Feature",
#     "by_damage": "Damaged",  # ✅ FIXED
#     "by_generic_material_type": "Generic Material Type",
#     "by_category": "Category"
# }

# # =========================================================
# # HELPERS
# # =========================================================
# def normalize_name(name: str) -> str:
#     """Remove extension and trailing underscores"""
#     name = os.path.splitext(name)[0]
#     return name.rstrip("_")

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_IN, "r") as f:
#     coco = json.load(f)

# images = coco["images"]
# annotations = coco["annotations"]

# # group annotations by image_id
# anns_by_image = defaultdict(list)
# for ann in annotations:
#     anns_by_image[ann["image_id"]].append(ann)

# # image_id → normalized image name
# imgid_to_name = {
#     img["id"]: normalize_name(img["file_name"])
#     for img in images
# }

# # =========================================================
# # LOAD PORTFOLIO FILES
# # =========================================================
# portfolio_map = {}

# for fname in os.listdir(PORTFOLIO_DIR):
#     if not fname.endswith(".json"):
#         continue
#     if fname == "portfolio_summary.csv":
#         continue

#     with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
#         data = json.load(f)

#     base = os.path.splitext(data["query_image"])[0]
#     if "__obj" not in base:
#         continue

#     img_name, obj_str = base.rsplit("__obj", 1)
#     img_name = normalize_name(img_name)
#     obj_index = int(obj_str)

#     portfolio_map[(img_name, obj_index)] = data["portfolio"]

# print(f"✔ Loaded {len(portfolio_map)} portfolio files")

# # =========================================================
# # BUILD CATEGORY LIST FROM by_category
# # =========================================================
# category_names = sorted({
#     p["by_category"]["label"]
#     for p in portfolio_map.values()
#     if p.get("by_category", {}).get("label") != "UNKNOWN"
# })

# cat_name_to_id = {
#     name: idx + 1
#     for idx, name in enumerate(category_names)
# }

# coco["categories"] = [
#     {"id": cid, "name": name}
#     for name, cid in cat_name_to_id.items()
# ]

# # =========================================================
# # MERGE PORTFOLIO → COCO ANNOTATIONS
# # =========================================================
# updated = 0

# for image_id, anns in anns_by_image.items():
#     base_name = imgid_to_name[image_id]

#     for ann in anns:
#         obj_index = ann.get("obj_index")
#         if obj_index is None:
#             continue

#         portfolio = portfolio_map.get((base_name, obj_index))
#         if not portfolio:
#             continue

#         # ---------- CATEGORY ----------
#         cat_info = portfolio.get("by_category")
#         if not cat_info:
#             continue

#         cat_label = cat_info.get("label", "UNKNOWN")
#         if cat_label == "UNKNOWN":
#             continue

#         ann["category_id"] = cat_name_to_id[cat_label]

#         # ---------- ATTRIBUTES ----------
#         attributes = {}
#         for p_key, attr_name in ATTR_MAP.items():
#             info = portfolio.get(p_key)
#             if not info:
#                 continue

#             val = info.get("label", "UNKNOWN")
#             if val != "UNKNOWN":
#                 attributes[attr_name] = val

#         if attributes:
#             ann["attributes"] = attributes

#         updated += 1

# print(f"✔ Updated {updated} annotations")

# # =========================================================
# # SAVE FINAL COCO
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# # validate
# with open(COCO_OUT) as f:
#     json.load(f)

# print(f"✅ Final COCO written: {COCO_OUT}")
# print(f"🖼 Images      : {len(coco['images'])}")
# print(f"🧩 Annotations : {len(coco['annotations'])}")
# print(f"🏷 Categories  : {len(coco['categories'])}")




# # import os
# # import json
# # from collections import defaultdict

# # # =========================================================
# # # PATHS
# # # =========================================================
# # BASE_DIR = "auto_annotation_pipeline"

# # COCO_IN = f"{BASE_DIR}/output_v3/coco.json"
# # PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_7"
# # COCO_OUT = f"{BASE_DIR}/output_v3/coco_with_portfolio.json"

# # # =========================================================
# # # ATTRIBUTE NAME MAPPING
# # # =========================================================

# # #   "by_application",
# # #     "by_general_application_categories",
# # #     "by_colour",
# # #     "by_material",
# # #     "by_category",
# # #     "by_grade",
# # #     "by_cap_material",
# # #     "by_feature",
# # #     "by_generic_material_type",
# # #     "by_damage"

# # ATTR_MAP = {
# #     "by_colour": "Colour",
# #     "by_material": "Material",
# #     "by_grade": "Grade",
# #     "by_application": "Application",
# #     "by_general_application_categories": "General Application Categories",
# #     "by_cap_material": "Cap Material",
# #     "by_feature": "Feature",
# #     "by_damaged": "Damaged",
# #     "by_generic_material_type": "Generic Material Type",
# #     "by_category": "Category"

   
   
# # }

# # # =========================================================
# # # HELPERS
# # # =========================================================
# # def normalize_name(name: str) -> str:
# #     """Remove extension and trailing underscores"""
# #     name = os.path.splitext(name)[0]
# #     return name.rstrip("_")

# # # =========================================================
# # # LOAD COCO
# # # =========================================================
# # with open(COCO_IN, "r") as f:
# #     coco = json.load(f)

# # images = coco["images"]
# # annotations = coco["annotations"]

# # # group annotations by image_id
# # anns_by_image = defaultdict(list)
# # for ann in annotations:
# #     anns_by_image[ann["image_id"]].append(ann)

# # # image_id → normalized image name
# # imgid_to_name = {
# #     img["id"]: normalize_name(img["file_name"])
# #     for img in images
# # }

# # # =========================================================
# # # LOAD PORTFOLIO FILES
# # # =========================================================
# # portfolio_map = {}

# # for fname in os.listdir(PORTFOLIO_DIR):
# #     if not fname.endswith(".json"):
# #         continue
# #     if fname == "portfolio_summary.csv":
# #         continue

# #     with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
# #         data = json.load(f)

# #     # example: IMGNAME__obj6.json
# #     base = os.path.splitext(data["query_image"])[0]
# #     if "__obj" not in base:
# #         continue

# #     img_name, obj_str = base.rsplit("__obj", 1)
# #     img_name = normalize_name(img_name)
# #     obj_index = int(obj_str)

# #     portfolio_map[(img_name, obj_index)] = data["portfolio"]

# # print(f"✔ Loaded {len(portfolio_map)} portfolio files")

# # # =========================================================
# # # BUILD CATEGORY LIST FROM by_category
# # # =========================================================
# # category_names = sorted({
# #     p["by_category"]["label"]
# #     for p in portfolio_map.values()
# #     if p["by_category"]["label"] != "UNKNOWN"
# # })

# # cat_name_to_id = {
# #     name: idx + 1
# #     for idx, name in enumerate(category_names)
# # }

# # coco["categories"] = [
# #     {"id": cid, "name": name}
# #     for name, cid in cat_name_to_id.items()
# # ]

# # # =========================================================
# # # MERGE PORTFOLIO → COCO ANNOTATIONS
# # # =========================================================
# # updated = 0

# # for image_id, anns in anns_by_image.items():
# #     base_name = imgid_to_name[image_id]

# #     for ann in anns:
# #         obj_index = ann.get("obj_index")
# #         if obj_index is None:
# #             continue

# #         portfolio = portfolio_map.get((base_name, obj_index))
# #         if not portfolio:
# #             continue

# #         # ---------- CATEGORY ----------
# #         cat_label = portfolio["by_category"]["label"]
# #         if cat_label == "UNKNOWN":
# #             continue

# #         ann["category_id"] = cat_name_to_id[cat_label]

# #         # ---------- ATTRIBUTES ----------
# #         attributes = {}
# #         for p_key, attr_name in ATTR_MAP.items():
# #             val = portfolio[p_key]["label"]
# #             if val != "UNKNOWN":
# #                 attributes[attr_name] = val

# #         if attributes:
# #             ann["attributes"] = attributes

# #         updated += 1

# # print(f"✔ Updated {updated} annotations")

# # # =========================================================
# # # SAVE FINAL COCO
# # # =========================================================
# # with open(COCO_OUT, "w") as f:
# #     json.dump(coco, f, indent=2)

# # # validate
# # with open(COCO_OUT) as f:
# #     json.load(f)

# # print(f"✅ Final COCO written: {COCO_OUT}")
# # print(f"🖼 Images      : {len(coco['images'])}")
# # print(f"🧩 Annotations : {len(coco['annotations'])}")
# # print(f"🏷 Categories  : {len(coco['categories'])}")


# import os
# import json
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# BASE_DIR = "auto_annotation_pipeline"
# COCO_IN = f"auto_annotation_pipeline/output/coco_polygon.json"
# PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_3"
# COCO_OUT = f"{BASE_DIR}/output/coco_with_portfolio.json"

# # =========================================================
# # ATTRIBUTE MAP
# # =========================================================
# ATTR_MAP = {
#     "by_colour": "Colour",
#     "by_material": "Material",
#     "by_grade": "Grade",
#     "by_application": "Application",
#     "by_general_application_categories": "General Application Categories"
# }

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_IN, "r") as f:
#     coco = json.load(f)

# images = coco["images"]
# annotations = coco["annotations"]

# # group annotations by image_id (order preserved)
# anns_by_image = defaultdict(list)
# for ann in annotations:
#     anns_by_image[ann["image_id"]].append(ann)

# imgid_to_name = {
#     img["id"]: img["file_name"]
#     for img in images
# }

# # =========================================================
# # LOAD PORTFOLIO FILES
# # =========================================================
# portfolio_map = {}

# for f in os.listdir(PORTFOLIO_DIR):
#     if f.endswith(".json") and f != "portfolio_summary.csv":
#         with open(os.path.join(PORTFOLIO_DIR, f)) as jf:
#             data = json.load(jf)
#             portfolio_map[data["query_image"]] = data["portfolio"]

# print(f"✔ Loaded {len(portfolio_map)} portfolio files")

# # =========================================================
# # BUILD CATEGORY LIST (DYNAMIC)
# # =========================================================
# category_names = sorted({
#     p["by_category"]["label"]
#     for p in portfolio_map.values()
#     if p["by_category"]["label"] != "UNKNOWN"
# })

# cat_name_to_id = {
#     name: idx + 1
#     for idx, name in enumerate(category_names)
# }

# # overwrite categories in COCO
# coco["categories"] = [
#     {"id": cid, "name": name}
#     for name, cid in cat_name_to_id.items()
# ]

# # =========================================================
# # MERGE PORTFOLIO INTO COCO
# # =========================================================
# updated = 0

# for image_id, anns in anns_by_image.items():
#     base_name = os.path.splitext(imgid_to_name[image_id])[0]

#     for idx, ann in enumerate(anns):
#         crop_name = f"{base_name}__obj{idx}.jpg"
#         portfolio = portfolio_map.get(crop_name)

#         if not portfolio:
#             continue

#         # ---------- CLASS ----------
#         cat_label = portfolio["by_category"]["label"]
#         if cat_label == "UNKNOWN":
#             continue

#         ann["category_id"] = cat_name_to_id[cat_label]

#         # ---------- ATTRIBUTES ----------
#         attributes = {}
#         for p_key, attr_name in ATTR_MAP.items():
#             val = portfolio[p_key]["label"]
#             if val != "UNKNOWN":
#                 attributes[attr_name] = val

#         if attributes:
#             ann["attributes"] = attributes

#         updated += 1

# print(f"✔ Updated {updated} annotations")

# # =========================================================
# # SAVE
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# print(f"✅ Final COCO written: {COCO_OUT}")
# # import os
# # import json
# # from collections import defaultdict

# # # =========================================================
# # # CONFIG
# # # =========================================================
# # COCO_IN = "auto_annotation_pipeline/output/coco_polygon.json"
# # PORTFOLIO_DIR = "auto_annotation_pipeline/portfolio_output_3"
# # COCO_OUT = "auto_annotation_pipeline/output/coco_with_portfolio.json"

# # # =========================================================
# # # LOAD COCO
# # # =========================================================
# # with open(COCO_IN) as f:
# #     coco = json.load(f)

# # # =========================================================
# # # LOAD PORTFOLIOS (indexed by image + obj_index)
# # # =========================================================
# # portfolio_map = {}

# # for fname in os.listdir(PORTFOLIO_DIR):
# #     if not fname.endswith(".json"):
# #         continue

# #     path = os.path.join(PORTFOLIO_DIR, fname)
# #     with open(path) as f:
# #         data = json.load(f)

# #     # example: IMGNAME__obj3.json
# #     base = os.path.splitext(fname)[0]
# #     if "__obj" not in base:
# #         continue

# #     img_name, obj_str = base.rsplit("__obj", 1)
# #     obj_index = int(obj_str)

# #     portfolio_map[(img_name, obj_index)] = data["portfolio"]

# # # =========================================================
# # # BUILD CATEGORY MAP FROM by_category LABELS
# # # =========================================================
# # category_name_to_id = {}
# # categories = []
# # next_cat_id = 1

# # def get_category_id(name):
# #     global next_cat_id
# #     if name not in category_name_to_id:
# #         category_name_to_id[name] = next_cat_id
# #         categories.append({
# #             "id": next_cat_id,
# #             "name": name
# #         })
# #         next_cat_id += 1
# #     return category_name_to_id[name]

# # # =========================================================
# # # IMAGE ID → NAME MAP
# # # =========================================================
# # image_id_to_name = {
# #     img["id"]: os.path.splitext(img["file_name"])[0]
# #     for img in coco["images"]
# # }

# # # =========================================================
# # # MAP PORTFOLIO → ANNOTATIONS
# # # =========================================================
# # new_annotations = []

# # for ann in coco["annotations"]:

# #     img_name = image_id_to_name[ann["image_id"]]
# #     obj_index = ann.get("obj_index")

# #     portfolio = portfolio_map.get((img_name, obj_index))

# #     # If portfolio missing, skip annotation
# #     if portfolio is None:
# #         continue

# #     # -----------------------------
# #     # CATEGORY (by_category)
# #     # -----------------------------
# #     category_label = portfolio["by_category"]["label"]
# #     cat_id = get_category_id(category_label)

# #     # -----------------------------
# #     # ATTRIBUTES (everything else)
# #     # -----------------------------
# #     attributes = {}

# #     for bank, info in portfolio.items():
# #         if bank == "by_category":
# #             continue
# #         attributes[bank] = info["label"]

# #     # -----------------------------
# #     # BUILD NEW ANNOTATION
# #     # -----------------------------
# #     new_ann = {
# #         "id": ann["id"],
# #         "image_id": ann["image_id"],
# #         "category_id": cat_id,
# #         "segmentation": ann["segmentation"],
# #         "area": ann["area"],
# #         "iscrowd": ann.get("iscrowd", 0),
# #         "attributes": attributes
# #     }

# #     new_annotations.append(new_ann)

# # # =========================================================
# # # WRITE FINAL COCO
# # # =========================================================
# # final_coco = {
# #     "images": coco["images"],
# #     "annotations": new_annotations,
# #     "categories": categories
# # }

# # # Validate before write
# # json.dumps(final_coco)

# # with open(COCO_OUT, "w") as f:
# #     json.dump(final_coco, f, indent=2)

# # # Validate after write
# # with open(COCO_OUT) as f:
# #     json.load(f)

# # print("✅ Portfolio successfully mapped")
# # print(f"📄 Output COCO: {COCO_OUT}")
# # print(f"🖼 Images     : {len(final_coco['images'])}")
# # print(f"🧩 Annotations: {len(final_coco['annotations'])}")
# # print(f"🏷 Categories : {len(final_coco['categories'])}")
