import json
import re

# =========================================================
# PATHS
# =========================================================
COCO_IN = "auto_annotation_pipeline/output_v2/coco_with_portfolio.json"
COCO_OUT = "auto_annotation_pipeline/output_v2/coco_with_official_categories.json"

# =========================================================
# OFFICIAL CATEGORY DEFINITIONS
# =========================================================
OFFICIAL_CATEGORIES = [
    {"id":1,"name":"Unknown","supercategory":""},
    {"id":2,"name":"Bottle","supercategory":""},
    {"id":3,"name":"Tray","supercategory":""},
    {"id":4,"name":"Mixed","supercategory":""},
    {"id":5,"name":"Tray(merged with lid)","supercategory":""},
    {"id":6,"name":"Can","supercategory":""},
    {"id":7,"name":"Film","supercategory":""},
    {"id":8,"name":"Aerosol","supercategory":""},
    {"id":9,"name":"Tetrapack","supercategory":""},
    {"id":10,"name":"Eggcarton","supercategory":""},
    {"id":11,"name":"Box","supercategory":""},
    {"id":12,"name":"Toothpaste","supercategory":""},
    {"id":13,"name":"Pot","supercategory":""},
    {"id":14,"name":"Shiny_Wrapper","supercategory":""},
    {"id":15,"name":"Wrapper","supercategory":""},
    {"id":16,"name":"food_delivery_container_lid","supercategory":""},
    {"id":17,"name":"Jerry can","supercategory":""},
    {"id":18,"name":"food_delivery_container","supercategory":""},
    {"id":19,"name":"reusable_container_lid","supercategory":""},
    {"id":20,"name":"reusable_container","supercategory":""},
    {"id":21,"name":"spoon","supercategory":""},
    {"id":22,"name":"straw(cylinder shape with small radius)","supercategory":""},
    {"id":23,"name":"Cup","supercategory":""},
    {"id":24,"name":"General Tube","supercategory":""},
    {"id":25,"name":"Jar","supercategory":""},
    {"id":26,"name":"Medical Waste","supercategory":""},
    {"id":27,"name":"Dish","supercategory":""},
    {"id":28,"name":"Toy","supercategory":""},
    {"id":29,"name":"Industrial Waste Category","supercategory":""},
    {"id":30,"name":"Ciggarette Butts","supercategory":""},
    {"id":31,"name":"Flexible Pipe(cylinder shape with greater radius)","supercategory":""},
    {"id":32,"name":"Rigid Pipe","supercategory":""},
    {"id":33,"name":"Broken item","supercategory":""},
    {"id":34,"name":"Brush(combs and toothbrush){anything with bristles}","supercategory":""},
    {"id":35,"name":"Hanger","supercategory":""},
    {"id":36,"name":"RO_filter","supercategory":""},
    {"id":37,"name":"Cap","supercategory":""},
    {"id":38,"name":"blister_pack","supercategory":""},
    {"id":39,"name":"foil","supercategory":""},
    {"id":40,"name":"paint_bucket","supercategory":""},
    {"id":41,"name":"bucket","supercategory":""},
    {"id":42,"name":"tumbler","supercategory":""},
    {"id":43,"name":"zip_lock_bag","supercategory":""},
    {"id":44,"name":"Cables","supercategory":""},
    {"id":45,"name":"Electrical_item","supercategory":""},
    {"id":46,"name":"Woven_sack","supercategory":""},
    {"id":47,"name":"Mobile_cover","supercategory":""},
    {"id":48,"name":"File","supercategory":""},
    {"id":49,"name":"Container","supercategory":""},
    {"id":50,"name":"Glass","supercategory":""},
    {"id":51,"name":"object","supercategory":""}
]

# =========================================================
# NORMALIZATION FUNCTION
# =========================================================
def normalize(name: str) -> str:
    """
    Normalize labels for matching:
    - lowercase
    - remove spaces, underscores, brackets, symbols
    """
    name = name.lower()
    name = re.sub(r"[^a-z0-9]", "", name)
    return name

# =========================================================
# LOAD COCO
# =========================================================
with open(COCO_IN, "r") as f:
    coco = json.load(f)

# existing category_id -> name
old_cat_id_to_name = {
    c["id"]: c["name"]
    for c in coco.get("categories", [])
}

# =========================================================
# BUILD OFFICIAL LOOKUP
# =========================================================
official_norm_to_cat = {
    normalize(c["name"]): c
    for c in OFFICIAL_CATEGORIES
}

UNKNOWN_ID = 1  # as per official list

# =========================================================
# REMAP ANNOTATIONS
# =========================================================
updated = 0
unknown = 0

for ann in coco["annotations"]:
    old_name = old_cat_id_to_name.get(ann["category_id"], "Unknown")
    norm_name = normalize(old_name)

    if norm_name in official_norm_to_cat:
        ann["category_id"] = official_norm_to_cat[norm_name]["id"]
        updated += 1
    else:
        ann["category_id"] = UNKNOWN_ID
        unknown += 1

# =========================================================
# REPLACE CATEGORIES
# =========================================================
coco["categories"] = OFFICIAL_CATEGORIES

# =========================================================
# SAVE
# =========================================================
with open(COCO_OUT, "w") as f:
    json.dump(coco, f, indent=2)

print("✅ Category mapping completed")
print(f"✔ Updated annotations : {updated}")
print(f"⚠ Mapped to Unknown   : {unknown}")
print(f"📄 Output file        : {COCO_OUT}")
# import json
# import re

# # =========================================================
# # PATHS
# # =========================================================
# COCO_IN = "auto_annotation_pipeline/output_v2/coco_with_portfolio.json"
# COCO_OUT = "auto_annotation_pipeline/output_v2/coco_with_official_categories.json"

# # =========================================================
# # OFFICIAL CATEGORY DEFINITIONS
# # =========================================================
# OFFICIAL_CATEGORIES = [
#     {"id":1,"name":"Unknown","supercategory":""},
#     {"id":2,"name":"Bottle","supercategory":""},
#     {"id":3,"name":"Tray","supercategory":""},
#     {"id":4,"name":"Mixed","supercategory":""},
#     {"id":5,"name":"Tray(merged with lid)","supercategory":""},
#     {"id":6,"name":"Can","supercategory":""},
#     {"id":7,"name":"Film","supercategory":""},
#     {"id":8,"name":"Aerosol","supercategory":""},
#     {"id":9,"name":"Tetrapack","supercategory":""},
#     {"id":10,"name":"Eggcarton","supercategory":""},
#     {"id":11,"name":"Box","supercategory":""},
#     {"id":12,"name":"Toothpaste","supercategory":""},
#     {"id":13,"name":"Pot","supercategory":""},
#     {"id":14,"name":"Shiny_Wrapper","supercategory":""},
#     {"id":15,"name":"Wrapper","supercategory":""},
#     {"id":16,"name":"food_delivery_container_lid","supercategory":""},
#     {"id":17,"name":"Jerry can","supercategory":""},
#     {"id":18,"name":"food_delivery_container","supercategory":""},
#     {"id":19,"name":"reusable_container_lid","supercategory":""},
#     {"id":20,"name":"reusable_container","supercategory":""},
#     {"id":21,"name":"spoon","supercategory":""},
#     {"id":22,"name":"straw(cylinder shape with small radius)","supercategory":""},
#     {"id":23,"name":"Cup","supercategory":""},
#     {"id":24,"name":"General Tube","supercategory":""},
#     {"id":25,"name":"Jar","supercategory":""},
#     {"id":26,"name":"Medical Waste","supercategory":""},
#     {"id":27,"name":"Dish","supercategory":""},
#     {"id":28,"name":"Toy","supercategory":""},
#     {"id":29,"name":"Industrial Waste Category","supercategory":""},
#     {"id":30,"name":"Ciggarette Butts","supercategory":""},
#     {"id":31,"name":"Flexible Pipe(cylinder shape with greater radius)","supercategory":""},
#     {"id":32,"name":"Rigid Pipe","supercategory":""},
#     {"id":33,"name":"Broken item","supercategory":""},
#     {"id":34,"name":"Brush(combs and toothbrush){anything with bristles}","supercategory":""},
#     {"id":35,"name":"Hanger","supercategory":""},
#     {"id":36,"name":"RO_filter","supercategory":""},
#     {"id":37,"name":"Cap","supercategory":""},
#     {"id":38,"name":"blister_pack","supercategory":""},
#     {"id":39,"name":"foil","supercategory":""},
#     {"id":40,"name":"paint_bucket","supercategory":""},
#     {"id":41,"name":"bucket","supercategory":""},
#     {"id":42,"name":"tumbler","supercategory":""},
#     {"id":43,"name":"zip_lock_bag","supercategory":""},
#     {"id":44,"name":"Cables","supercategory":""},
#     {"id":45,"name":"Electrical_item","supercategory":""},
#     {"id":46,"name":"Woven_sack","supercategory":""},
#     {"id":47,"name":"Mobile_cover","supercategory":""},
#     {"id":48,"name":"File","supercategory":""},
#     {"id":49,"name":"Container","supercategory":""},
#     {"id":50,"name":"Glass","supercategory":""},
#     {"id":51,"name":"object","supercategory":""}
# ]

# # =========================================================
# # NORMALIZATION FUNCTION
# # =========================================================
# def normalize(name: str) -> str:
#     """
#     Normalize labels for matching:
#     - lowercase
#     - remove spaces, underscores, brackets, symbols
#     """
#     name = name.lower()
#     return re.sub(r"[^a-z0-9]", "", name)

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_IN, "r") as f:
#     coco = json.load(f)

# # existing category_id -> name (SAFE)
# old_cat_id_to_name = {
#     c["id"]: c.get("name", "Unknown")
#     for c in coco.get("categories", [])
# }

# # =========================================================
# # BUILD OFFICIAL LOOKUP
# # =========================================================
# official_norm_to_cat = {
#     normalize(c["name"]): c
#     for c in OFFICIAL_CATEGORIES
# }

# UNKNOWN_ID = 1  # as per official list

# # =========================================================
# # REMAP ANNOTATIONS
# # =========================================================
# updated = 0
# unknown = 0

# for ann in coco.get("annotations", []):
#     old_cat_id = ann.get("category_id")
#     old_name = old_cat_id_to_name.get(old_cat_id, "Unknown")
#     norm_name = normalize(old_name)

#     if norm_name in official_norm_to_cat:
#         ann["category_id"] = official_norm_to_cat[norm_name]["id"]
#         updated += 1
#     else:
#         ann["category_id"] = UNKNOWN_ID
#         unknown += 1

# # =========================================================
# # REPLACE CATEGORIES
# # =========================================================
# coco["categories"] = OFFICIAL_CATEGORIES

# # =========================================================
# # SAVE
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# print("✅ Category mapping completed")
# print(f"✔ Updated annotations : {updated}")
# print(f"⚠ Mapped to Unknown   : {unknown}")
# print(f"📄 Output file        : {COCO_OUT}")
