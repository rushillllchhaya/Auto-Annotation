# import os
# import json
# from collections import defaultdict
# from PIL import Image

# class AnnotationMapper:
#     # =========================================================
#     # ATTRIBUTE MAP (NON-CLASS FIELDS)
#     # =========================================================
#     ATTR_MAP = {
#         "by_colour": "Colour",
#         "by_material": "Material",
#         "by_grade": "Grade",
#         "by_application": "Application",
#         "by_general_application_categories": "General Application Categories"
#     }

#     def __init__(self, base_dir="auto_annotation_pipeline", portfolio_dir="data/portfolio_output_3", image_dir=None):
#         self.base_dir = base_dir
#         self.coco_json = f"{base_dir}/output/coco.json"
#         self.portfolio_dir = portfolio_dir
#         self.image_dir = image_dir or f"{base_dir}/downloaded_images"
#         self.out_json = f"{base_dir}/output/default.json"
        
#         self.coco = None
#         self.images_by_id = {}
#         self.anns_by_image = defaultdict(list)
#         self.portfolio_map = {}
#         self.category_labels = set()

#     def load_coco(self):
#         """Load COCO JSON and build lookup dictionaries."""
#         self.coco = json.load(open(self.coco_json))
#         self.images_by_id = {img["id"]: img for img in self.coco["images"]}
        
#         for ann in self.coco["annotations"]:
#             self.anns_by_image[ann["image_id"]].append(ann)

#     def load_portfolio(self):
#         """Load portfolio data from JSON files."""
#         for f in os.listdir(self.portfolio_dir):
#             if f.endswith(".json") and f != "portfolio_summary.csv":
#                 p = json.load(open(os.path.join(self.portfolio_dir, f)))
#                 self.portfolio_map[p["query_image"]] = p["portfolio"]

#     def extract_category_labels(self):
#         """Dynamically collect all unique category labels."""
#         for p in self.portfolio_map.values():
#             label = p["by_category"]["label"]
#             if label != "UNKNOWN":
#                 self.category_labels.add(label)
#         self.category_labels = sorted(self.category_labels)

#     def build_items(self):
#         """Build annotation items from COCO and portfolio data."""
#         items = []
#         frame_idx = 0

#         for img_id, img in self.images_by_id.items():
#             img_path = os.path.join(self.image_dir, img["file_name"])
#             if not os.path.exists(img_path):
#                 continue

#             w, h = Image.open(img_path).size
#             base_name = os.path.splitext(img["file_name"])[0]

#             item = {
#                 "id": base_name,
#                 "annotations": [],
#                 "attr": {"frame": frame_idx},
#                 "image": {
#                     "path": img["file_name"],
#                     "size": [h, w]
#                 }
#             }

#             for idx, ann in enumerate(self.anns_by_image[img_id]):
#                 crop_name = f"{base_name}__obj{idx}.jpg"
#                 portfolio = self.portfolio_map.get(crop_name)

#                 if not portfolio:
#                     continue

#                 label = portfolio["by_category"]["label"]
#                 if label == "UNKNOWN":
#                     continue

#                 attributes = {}
#                 for p_key, attr_name in self.ATTR_MAP.items():
#                     val = portfolio[p_key]["label"]
#                     if val != "UNKNOWN":
#                         attributes[attr_name] = val

#                 item["annotations"].append({
#                     "type": "polygon",
#                     "label": label,
#                     "points": ann["segmentation"][0],
#                     "attributes": attributes
#                 })

#             items.append(item)
#             frame_idx += 1

#         return items

#     def build_dataset(self, items):
#         """Build the final CVAT dataset structure."""
#         return {
#             "info": {},
#             "categories": {
#                 "label": {
#                     "labels": [{"name": c} for c in self.category_labels],
#                     "attributes": list(self.ATTR_MAP.values())
#                 },
#                 "points": {"items": []}
#             },
#             "items": items
#         }

#     def save(self, dataset):
#         """Save dataset to JSON file."""
#         os.makedirs(os.path.dirname(self.out_json), exist_ok=True)
#         with open(self.out_json, "w") as f:
#             json.dump(dataset, f, indent=2)
#         print(f"✅ Final annotation written: {self.out_json}")

#     def run(self):
#         """Execute the complete pipeline."""
#         self.load_coco()
#         self.load_portfolio()
#         self.extract_category_labels()
#         items = self.build_items()
#         dataset = self.build_dataset(items)
#         self.save(dataset)

# if __name__ == "__main__":
#     mapper = AnnotationMapper()
#     mapper.run()
import json
import re

# =========================================================
# PATHS
# =========================================================
COCO_IN  = "auto_annotation_pipeline/output_v5/coco_with_portfolio.json"
COCO_OUT = "auto_annotation_pipeline/output_v5/coco_with_official_categories.json"

# =========================================================
# NORMALIZATION
# =========================================================
def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())

# =========================================================
# OFFICIAL CATEGORIES (CVAT)
# =========================================================
OFFICIAL_CATEGORIES = [
    {"id":1,"name":"Unknown"},
    {"id":2,"name":"Bottle"},
    {"id":3,"name":"Tray"},
    {"id":4,"name":"Mixed"},
    {"id":5,"name":"Tray(merged with lid)"},
    {"id":6,"name":"Can"},
    {"id":7,"name":"Film"},
    {"id":8,"name":"Aerosol"},
    {"id":9,"name":"Tetrapack"},
    {"id":10,"name":"Eggcarton"},
    {"id":11,"name":"Box"},
    {"id":12,"name":"Toothpaste"},
    {"id":13,"name":"Pot"},
    {"id":14,"name":"Shiny_Wrapper"},
    {"id":15,"name":"Wrapper"},
    {"id":16,"name":"food_delivery_container_lid"},
    {"id":17,"name":"Jerry can"},
    {"id":18,"name":"food_delivery_container"},
    {"id":19,"name":"reusable_container_lid"},
    {"id":20,"name":"reusable_container"},
    {"id":21,"name":"spoon"},
    {"id":22,"name":"straw(cylinder shape with small radius)"},
    {"id":23,"name":"Cup"},
    {"id":24,"name":"General Tube"},
    {"id":25,"name":"Jar"},
    {"id":26,"name":"Medical Waste"},
    {"id":27,"name":"Dish"},
    {"id":28,"name":"Toy"},
    {"id":29,"name":"Industrial Waste Category"},
    {"id":30,"name":"Ciggarette Butts"},
    {"id":31,"name":"Flexible Pipe(cylinder shape with greater radius)"},
    {"id":32,"name":"Rigid Pipe"},
    {"id":33,"name":"Broken item"},
    {"id":34,"name":"Brush(combs and toothbrush){anything with bristles}"},
    {"id":35,"name":"Hanger"},
    {"id":36,"name":"RO_filter"},
    {"id":37,"name":"Cap"},
    {"id":38,"name":"blister_pack"},
    {"id":39,"name":"foil"},
    {"id":40,"name":"paint_bucket"},
    {"id":41,"name":"bucket"},
    {"id":42,"name":"tumbler"},
    {"id":43,"name":"zip_lock_bag"},
    {"id":44,"name":"Cables"},
    {"id":45,"name":"Electrical_item"},
    {"id":46,"name":"Woven_sack"},
    {"id":47,"name":"Mobile_cover"},
    {"id":48,"name":"File"},
    {"id":49,"name":"Container"},
    {"id":50,"name":"Glass"},
    {"id":51,"name":"object"}
]

OFFICIAL_CAT_LOOKUP = {norm(c["name"]): c["id"] for c in OFFICIAL_CATEGORIES}
UNKNOWN_CAT_ID = 1

# =========================================================
# OFFICIAL ATTRIBUTES
# =========================================================
OFFICIAL_ATTRS = {
    "Material": {
        "default": "Unknown",
        "values": [
            "Unknown","PET","HDPE","PVC","LLDPE","LDPE","HM - LD",
            "PP Blow moulded","PP Injection moulded","PP","PS",
            "HIPS","MLP-Aluminized","MLP","Raffia","Paper","Greyboard",
            "Cardboard","Steel","Aluminum","Glass","Organic"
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
            "Alcohol","Pharmaceutical","Pizza","Food package",
            "General Spray","Hand wash","Sanitizer","Phenyl","Powder",
            "Basin","Industrial wrapper","ClothWash","BodyWash",
            "Hair Oil","Ketchup packaging","Body powder",
            "General cooked food delivery","Chemical container"
        ]
    },
    "General Application Categories": {
        "default": "Unapplicable",
        "values": [
            "Unapplicable","Hair care","Skin care","Fabric care",
            "Bathroom care","Bathroom Essential","Floor cleaner",
            "Home care","Drinking","Medical","Electronic",
            "Kitchen Essential","Single use","Food"
        ]
    },
    "Colour": {
        "default": "Unapplicable",
        "values": [
            "Unapplicable","Mixed","Clear transparent","White transparent",
            "Blue transparent","Green transparent","Brown transparent",
            "Red transparent","Coloured transparent","White opaque",
            "Blue opaque","Green opaque","Brown opaque","Yellow opaque",
            "Black opaque","Coloured opaque","Grey opaque","Silver opaque"
        ]
    },
    "Grade": {
        "default": "Unapplicable",
        "values": ["Unapplicable","Mixed","Foodgrade","Non-foodgrade"]
    },
    "Cap Material": {
        "default": "Unapplicable",
        "values": ["Unapplicable","Plastic","Metal"]
    },
    "Feature": {
        "default": "Unapplicable",
        "values": [
            "Cylinder","Circular","Rectangle","Irregular","Deep",
            "Square","Trapezoidal","Flat","Ring","No-feature"
        ]
    },
    "Generic Material Type": {
        "default": "Unapplicable",
        "values": ["Rigid","Flexible"]
    },
    "Damaged": {
        "default": "Unapplicable",
        "values": ["Undamaged","Broken","Unapplicable"]
    }
}

ATTR_LOOKUP = {
    attr: {norm(v): v for v in cfg["values"]}
    for attr, cfg in OFFICIAL_ATTRS.items()
}

# =========================================================
# LOAD COCO
# =========================================================
with open(COCO_IN) as f:
    coco = json.load(f)

old_cat_id_to_name = {
    c["id"]: c.get("name", "Unknown")
    for c in coco.get("categories", [])
}

# =========================================================
# MAIN MERGE LOOP
# =========================================================
cat_updated = 0
attr_updated = 0
attr_fallback = 0

for ann in coco["annotations"]:

    # ---------- CATEGORY ----------
    old_name = old_cat_id_to_name.get(ann["category_id"], "Unknown")
    key = norm(old_name)

    ann["category_id"] = OFFICIAL_CAT_LOOKUP.get(key, UNKNOWN_CAT_ID)
    cat_updated += 1

    # ---------- ATTRIBUTES ----------
    attrs = ann.get("attributes")
    if not attrs:
        continue

    new_attrs = {}

    for attr, cfg in OFFICIAL_ATTRS.items():
        raw = attrs.get(attr)
        if not raw:
            new_attrs[attr] = cfg["default"]
            attr_fallback += 1
            continue

        k = norm(raw)
        if k in ATTR_LOOKUP[attr]:
            new_attrs[attr] = ATTR_LOOKUP[attr][k]
            attr_updated += 1
        else:
            new_attrs[attr] = cfg["default"]
            attr_fallback += 1

    ann["attributes"] = new_attrs

# =========================================================
# FINALIZE
# =========================================================
coco["categories"] = OFFICIAL_CATEGORIES

with open(COCO_OUT, "w") as f:
    json.dump(coco, f, indent=2)

print("✅ FINAL OFFICIAL COCO GENERATED")
print(f"✔ Categories mapped : {cat_updated}")
print(f"✔ Attributes mapped : {attr_updated}")
print(f"⚠ Attribute fallback: {attr_fallback}")
print(f"📄 Output           : {COCO_OUT}")
