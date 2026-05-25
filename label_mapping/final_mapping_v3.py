import json
import re

# =========================================================
# PATHS
# =========================================================
COCO_IN = "auto_annotation_pipeline/output_v2/coco_with_official_categories.json"
COCO_OUT = "auto_annotation_pipeline/output_v2/coco_final_normalized.json"

# =========================================================
# OFFICIAL ATTRIBUTE SCHEMA
# =========================================================
OFFICIAL_ATTRS = {
    "Material": {
        "default": "Unknown",
        "values": [
            "Unknown","PET","HDPE","PVC","LLDPE","LDPE","HM - LD",
            "PP_Blow_moulded","PP_Injection moulded","PP","PS","PC",
            "HIPS","MLP-Aluminized","MLP","Raffia","Newspaper",
            "Magazine Paper","Paper","Print","Greyboard","Cardboard",
            "Steel","Aluminum","Textile","WEEE","Moulded-pulp",
            "Mixed-plastic","Glass","Organic"
        ]
    },
    "Application": {
        "default": "Unapplicable",
        "values": [
            "Unapplicable","Air tight","Engine Oil","Edible Oil","Shampoo",
            "Bubble wrap","E-commerce packaging","Clothing Packaging",
            "Industrial Packaging","Milk Packaging",
            "Milk Product Packaging","Beverage","Drinking Water",
            "Toilet cleaner","Chemicals","Biscuit Packaging",
            "Chips Packaging","Facewash","Cream","General carry bag",
            "High volume carry bag","Alcohol","Pharmaceutical","Pizza",
            "Food package","General Spray","Hand wash","Sanitizer",
            "Phenyl","Mugs","Powder","Basin","Industrial wrapper",
            "ClothWash","BodyWash","Hair Oil","Ketchup packaging",
            "Body powder","General cooked food delivery",
            "Frozen food","Pesticides container",
            "Chemical container","mosquitto_spray"
        ]
    },
    "General Application Categories": {
        "default": "Unapplicable",
        "values": [
            "Unapplicable","Hair care","Skin care","Fabric care",
            "Bathroom care","Floor cleaner","Home care","Drinking",
            "Medical","Electronic","Kitchen Essential",
            "Bathroom Essential","Microwavable","Single use","Food"
        ]
    },
    "Colour": {
        "default": "Unapplicable",
        "values": [
            "Unapplicable","Mixed","Clear transparent","White transparent",
            "Blue transparent","Green transparent","Brown transparent",
            "Red transparent","Coloured transparent","White opaque",
            "Blue opaque","Green opaque","Brown opaque","Yellow opaque",
            "Black opaque","Coloured opaque","Grey opaque",
            "Red Opaque","Silver opaque"
        ]
    },
    "Grade": {
        "default": "Unapplicable",
        "values": ["Unapplicable","Mixed","Foodgrade","Non-foodgrade"]
    }
}

# =========================================================
# NORMALIZATION
# =========================================================
def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())

# build lookup tables
ATTR_LOOKUP = {}
for attr, cfg in OFFICIAL_ATTRS.items():
    ATTR_LOOKUP[attr] = {
        norm(v): v for v in cfg["values"]
    }

# =========================================================
# LOAD COCO
# =========================================================
with open(COCO_IN, "r") as f:
    coco = json.load(f)

# =========================================================
# MAP ATTRIBUTES
# =========================================================
updated = 0
fallback = 0

for ann in coco["annotations"]:
    attrs = ann.get("attributes", {})
    if not attrs:
        continue

    new_attrs = {}

    for attr_name, value in attrs.items():
        if attr_name not in OFFICIAL_ATTRS:
            continue

        n = norm(value)
        lookup = ATTR_LOOKUP[attr_name]

        if n in lookup:
            new_attrs[attr_name] = lookup[n]
            updated += 1
        else:
            new_attrs[attr_name] = OFFICIAL_ATTRS[attr_name]["default"]
            fallback += 1

    ann["attributes"] = new_attrs

# =========================================================
# SAVE
# =========================================================
with open(COCO_OUT, "w") as f:
    json.dump(coco, f, indent=2)

print("✅ Attribute normalization completed")
print(f"✔ Mapped attributes   : {updated}")
print(f"⚠ Defaulted values   : {fallback}")
print(f"📄 Output file        : {COCO_OUT}")
# import json
# import re

# # =========================================================
# # PATHS
# # =========================================================
# COCO_IN = "auto_annotation_pipeline/output_v2/coco_with_official_categories.json"
# COCO_OUT = "auto_annotation_pipeline/output_v2/coco_final_cvat.json"

# # =========================================================
# # OFFICIAL ATTRIBUTE SCHEMA
# # =========================================================
# OFFICIAL_ATTRS = {
#     "Material": {
#         "default": "Unknown",
#         "values": [
#             "Unknown","PET","HDPE","PVC","LLDPE","LDPE","HM - LD",
#             "PP_Blow_moulded","PP_Injection moulded","PP","PS","PC",
#             "HIPS","MLP-Aluminized","MLP","Raffia","Newspaper",
#             "Magazine Paper","Paper","Print","Greyboard","Cardboard",
#             "Steel","Aluminum","Textile","WEEE","Moulded-pulp",
#             "Mixed-plastic","Glass","Organic"
#         ]
#     },
#     "Application": {
#         "default": "Unapplicable",
#         "values": [
#             "Unapplicable","Air tight","Engine Oil","Edible Oil","Shampoo",
#             "Bubble wrap","E-commerce packaging","Clothing Packaging",
#             "Industrial Packaging","Milk Packaging",
#             "Milk Product Packaging","Beverage","Drinking Water",
#             "Toilet cleaner","Chemicals","Biscuit Packaging",
#             "Chips Packaging","Facewash","Cream","General carry bag",
#             "High volume carry bag","Alcohol","Pharmaceutical","Pizza",
#             "Food package","General Spray","Hand wash","Sanitizer",
#             "Phenyl","Mugs","Powder","Basin","Industrial wrapper",
#             "ClothWash","BodyWash","Hair Oil","Ketchup packaging",
#             "Body powder","General cooked food delivery",
#             "Frozen food","Pesticides container",
#             "Chemical container","mosquitto_spray"
#         ]
#     },
#     "General Application Categories": {
#         "default": "Unapplicable",
#         "values": [
#             "Unapplicable","Hair care","Skin care","Fabric care",
#             "Bathroom care","Floor cleaner","Home care","Drinking",
#             "Medical","Electronic","Kitchen Essential",
#             "Bathroom Essential","Microwavable","Single use","Food"
#         ]
#     },
#     "Colour": {
#         "default": "Unapplicable",
#         "values": [
#             "Unapplicable","Mixed","Clear transparent","White transparent",
#             "Blue transparent","Green transparent","Brown transparent",
#             "Red transparent","Coloured transparent","White opaque",
#             "Blue opaque","Green opaque","Brown opaque","Yellow opaque",
#             "Black opaque","Coloured opaque","Grey opaque",
#             "Red Opaque","Silver opaque"
#         ]
#     },
#     "Grade": {
#         "default": "Unapplicable",
#         "values": ["Unapplicable","Mixed","Foodgrade","Non-foodgrade"]
#     }
# }

# # =========================================================
# # NORMALIZATION (CRITICAL)
# # =========================================================
# def norm(s: str) -> str:
#     s = s.lower()
#     s = s.replace("_", " ")   # 🔑 critical for portfolio → official
#     return re.sub(r"[^a-z0-9]", "", s)

# # build lookup tables
# ATTR_LOOKUP = {
#     attr: {norm(v): v for v in cfg["values"]}
#     for attr, cfg in OFFICIAL_ATTRS.items()
# }

# # =========================================================
# # LOAD COCO
# # =========================================================
# with open(COCO_IN, "r") as f:
#     coco = json.load(f)

# # =========================================================
# # MAP ATTRIBUTES → OFFICIAL VIEW
# # =========================================================
# updated = 0
# fallback = 0

# for ann in coco.get("annotations", []):
#     attrs = ann.get("attributes")
#     if not isinstance(attrs, dict) or not attrs:
#         continue

#     new_attrs = {}

#     for attr_name, value in attrs.items():
#         if attr_name not in OFFICIAL_ATTRS or not isinstance(value, str):
#             continue

#         key = norm(value)
#         lookup = ATTR_LOOKUP[attr_name]

#         if key in lookup:
#             new_attrs[attr_name] = lookup[key]
#             updated += 1
#         else:
#             new_attrs[attr_name] = OFFICIAL_ATTRS[attr_name]["default"]
#             fallback += 1

#     if new_attrs:
#         ann["attributes"] = new_attrs

# # =========================================================
# # SAVE
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# print("✅ Attribute normalization completed (OFFICIAL VIEW)")
# print(f"✔ Mapped attributes   : {updated}")
# print(f"⚠ Defaulted values   : {fallback}")
# print(f"📄 Output file        : {COCO_OUT}")
