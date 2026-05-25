# # # # # # import os
# # # # # # import json
# # # # # # import re
# # # # # # from collections import defaultdict

# # # # # # # =========================================================
# # # # # # # PATHS
# # # # # # # =========================================================
# # # # # # COCO_IN = "auto_annotation_pipeline/output_v2/coco.json"
# # # # # # PORTFOLIO_DIR = "auto_annotation_pipeline/portfolio_output_6"
# # # # # # COCO_OUT = "auto_annotation_pipeline/output_v2/coco_final_normalized.json"

# # # # # # # =========================================================
# # # # # # # OFFICIAL CATEGORIES
# # # # # # # =========================================================
# # # # # # OFFICIAL_CATEGORIES = [
# # # # # #     {"id":1,"name":"Unknown"},
# # # # # #     {"id":2,"name":"Bottle"},
# # # # # #     {"id":3,"name":"Tray"},
# # # # # #     {"id":4,"name":"Mixed"},
# # # # # #     {"id":5,"name":"Tray(merged with lid)"},
# # # # # #     {"id":6,"name":"Can"},
# # # # # #     {"id":7,"name":"Film"},
# # # # # #     {"id":15,"name":"Wrapper"},
# # # # # #     {"id":49,"name":"Container"},
# # # # # #     {"id":50,"name":"Glass"},
# # # # # # ]

# # # # # # # =========================================================
# # # # # # # OFFICIAL ATTRIBUTE SCHEMA
# # # # # # # =========================================================
# # # # # # OFFICIAL_ATTRS = {
# # # # # #     "Material": {
# # # # # #         "default": "Unknown",
# # # # # #         "values": ["Unknown","PET","HDPE","PVC","LDPE","LLDPE","PP","PS","Glass"]
# # # # # #     },
# # # # # #     "Colour": {
# # # # # #         "default": "Unapplicable",
# # # # # #         "values": ["Unapplicable","Blue opaque","White opaque","Clear transparent","Mixed"]
# # # # # #     },
# # # # # #     "Application": {
# # # # # #         "default": "Unapplicable",
# # # # # #         "values": ["Unapplicable","Toilet cleaner","Hair Oil","Milk Packaging"]
# # # # # #     },
# # # # # #     "General Application Categories": {
# # # # # #         "default": "Unapplicable",
# # # # # #         "values": ["Unapplicable","Bathroom care","Hair care","Drinking"]
# # # # # #     },
# # # # # #     "Grade": {
# # # # # #         "default": "Unapplicable",
# # # # # #         "values": ["Unapplicable","Foodgrade","Non-foodgrade"]
# # # # # #     }
# # # # # # }

# # # # # # # =========================================================
# # # # # # # HELPERS
# # # # # # # =========================================================
# # # # # # def norm(s: str) -> str:
# # # # # #     s = s.lower().replace("_", " ")
# # # # # #     return re.sub(r"[^a-z0-9]", "", s)

# # # # # # def normalize_img(name):
# # # # # #     return os.path.splitext(name)[0].rstrip("_")

# # # # # # # =========================================================
# # # # # # # LOAD MASKING COCO
# # # # # # # =========================================================
# # # # # # coco = json.load(open(COCO_IN))
# # # # # # images = {img["id"]: normalize_img(img["file_name"]) for img in coco["images"]}

# # # # # # # =========================================================
# # # # # # # LOAD PORTFOLIO FILES
# # # # # # # =========================================================
# # # # # # portfolio_map = {}
# # # # # # for f in os.listdir(PORTFOLIO_DIR):
# # # # # #     if not f.endswith(".json"):
# # # # # #         continue
# # # # # #     data = json.load(open(os.path.join(PORTFOLIO_DIR, f)))
# # # # # #     base = os.path.splitext(data["query_image"])[0]
# # # # # #     if "__obj" not in base:
# # # # # #         continue
# # # # # #     img, obj = base.rsplit("__obj", 1)
# # # # # #     portfolio_map[(normalize_img(img), int(obj))] = data["portfolio"]

# # # # # # if not portfolio_map:
# # # # # #     raise RuntimeError("❌ No portfolio files loaded")

# # # # # # # =========================================================
# # # # # # # CATEGORY LOOKUP
# # # # # # # =========================================================
# # # # # # cat_lookup = {norm(c["name"]): c["id"] for c in OFFICIAL_CATEGORIES}

# # # # # # # =========================================================
# # # # # # # ATTRIBUTE LOOKUPS
# # # # # # # =========================================================
# # # # # # ATTR_LOOKUP = {
# # # # # #     k: {norm(v): v for v in cfg["values"]}
# # # # # #     for k, cfg in OFFICIAL_ATTRS.items()
# # # # # # }

# # # # # # # =========================================================
# # # # # # # MERGE + NORMALIZE (SINGLE PASS)
# # # # # # # =========================================================
# # # # # # mapped_attrs = 0
# # # # # # fallback_attrs = 0
# # # # # # mapped_cats = 0

# # # # # # for ann in coco["annotations"]:
# # # # # #     img_name = images[ann["image_id"]]
# # # # # #     obj_index = ann.get("obj_index")

# # # # # #     portfolio = portfolio_map.get((img_name, obj_index))
# # # # # #     if not portfolio:
# # # # # #         ann["category_id"] = 1
# # # # # #         ann["attributes"] = {}
# # # # # #         continue

# # # # # #     # ---------------- CATEGORY ----------------
# # # # # #     raw_cat = portfolio["by_category"]["label"]
# # # # # #     ann["category_id"] = cat_lookup.get(norm(raw_cat), 1)
# # # # # #     mapped_cats += 1

# # # # # #     # ---------------- ATTRIBUTES ----------------
# # # # # #     final_attrs = {}

# # # # # #     for attr_name in OFFICIAL_ATTRS:
# # # # # #         bank_key = "by_" + attr_name.lower().replace(" ", "_")
# # # # # #         info = portfolio.get(bank_key)
# # # # # #         if not info:
# # # # # #             continue

# # # # # #         key = norm(info["label"])
# # # # # #         lookup = ATTR_LOOKUP[attr_name]

# # # # # #         if key in lookup:
# # # # # #             final_attrs[attr_name] = lookup[key]
# # # # # #             mapped_attrs += 1
# # # # # #         else:
# # # # # #             final_attrs[attr_name] = OFFICIAL_ATTRS[attr_name]["default"]
# # # # # #             fallback_attrs += 1

# # # # # #     ann["attributes"] = final_attrs

# # # # # # # =========================================================
# # # # # # # FINALIZE COCO
# # # # # # # =========================================================
# # # # # # coco["categories"] = OFFICIAL_CATEGORIES

# # # # # # if mapped_attrs == 0:
# # # # # #     raise RuntimeError("❌ No attributes mapped — pipeline misconfigured")

# # # # # # json.dump(coco, open(COCO_OUT, "w"), indent=2)

# # # # # # print("✅ FINAL OFFICIAL COCO GENERATED")
# # # # # # print(f"✔ Categories mapped  : {mapped_cats}")
# # # # # # print(f"✔ Attributes mapped  : {mapped_attrs}")
# # # # # # print(f"⚠ Defaults applied   : {fallback_attrs}")
# # # # # # print(f"📄 Output             : {COCO_OUT}")
# # # # # import os
# # # # # import json

# # # # # # =========================================================
# # # # # # PATHS
# # # # # # =========================================================
# # # # # BASE = "auto_annotation_pipeline"

# # # # # COCO_IN = f"{BASE}/output_v2/coco.json"
# # # # # PORTFOLIO_DIR = f"{BASE}/portfolio_output_6"
# # # # # COCO_OUT = f"{BASE}/output_v2/coco_merged_final.json"

# # # # # # =========================================================
# # # # # # PORTFOLIO → COCO ATTRIBUTE MAP
# # # # # # =========================================================
# # # # # ATTR_MAP = {
# # # # #     "by_colour": "Colour",
# # # # #     "by_material": "Material",
# # # # #     "by_grade": "Grade",
# # # # #     "by_application": "Application",
# # # # #     "by_general_application_categories": "General Application Categories",
# # # # #     "by_cap_material": "Cap Material",
# # # # #     "by_feature": "Feature",
# # # # #     "by_generic_material_type": "Generic Material Type",
# # # # #     "by_damage": "Damaged",
# # # # # }

# # # # # # =========================================================
# # # # # # HELPERS
# # # # # # =========================================================
# # # # # def normalize_label(s: str) -> str:
# # # # #     """
# # # # #     clear_transparent -> Clear transparent
# # # # #     foodgrade -> Foodgrade
# # # # #     """
# # # # #     return s.replace("_", " ").strip().title()

# # # # # # =========================================================
# # # # # # LOAD COCO
# # # # # # =========================================================
# # # # # with open(COCO_IN, "r") as f:
# # # # #     coco = json.load(f)

# # # # # images = {img["id"]: img for img in coco["images"]}
# # # # # annotations = coco["annotations"]

# # # # # # ---------------------------------------------------------
# # # # # # BUILD LOOKUP: <image>__objX -> annotation
# # # # # # ---------------------------------------------------------
# # # # # ann_lookup = {}

# # # # # for ann in annotations:
# # # # #     if "obj_index" not in ann:
# # # # #         raise RuntimeError("❌ obj_index missing in coco.json — cannot merge safely")

# # # # #     img_name = os.path.splitext(images[ann["image_id"]]["file_name"])[0]
# # # # #     key = f"{img_name}__obj{ann['obj_index']}"
# # # # #     ann_lookup[key] = ann

# # # # # print(f"🔍 Indexed COCO objects: {len(ann_lookup)}")

# # # # # # ---------------------------------------------------------
# # # # # # CATEGORY REGISTRY (dynamic but stable)
# # # # # # ---------------------------------------------------------
# # # # # cat_name_to_id = {c["name"]: c["id"] for c in coco.get("categories", [])}
# # # # # next_cat_id = max(cat_name_to_id.values(), default=0) + 1

# # # # # # =========================================================
# # # # # # MERGE PORTFOLIOS
# # # # # # =========================================================
# # # # # mapped = 0
# # # # # unmatched = 0

# # # # # for fname in os.listdir(PORTFOLIO_DIR):
# # # # #     if not fname.endswith(".json"):
# # # # #         continue
# # # # #     if fname == "portfolio_summary.csv":
# # # # #         continue

# # # # #     with open(os.path.join(PORTFOLIO_DIR, fname), "r") as f:
# # # # #         data = json.load(f)

# # # # #     query_image = data.get("query_image")
# # # # #     if not query_image:
# # # # #         continue

# # # # #     key = os.path.splitext(query_image)[0]
# # # # #     ann = ann_lookup.get(key)

# # # # #     if not ann:
# # # # #         unmatched += 1
# # # # #         continue

# # # # #     portfolio = data["portfolio"]

# # # # #     # ---------------- CATEGORY ----------------
# # # # #     raw_cat = portfolio["by_category"]["label"]
# # # # #     cat_name = normalize_label(raw_cat)

# # # # #     if cat_name not in cat_name_to_id:
# # # # #         cat_name_to_id[cat_name] = next_cat_id
# # # # #         coco.setdefault("categories", []).append({
# # # # #             "id": next_cat_id,
# # # # #             "name": cat_name
# # # # #         })
# # # # #         next_cat_id += 1

# # # # #     ann["category_id"] = cat_name_to_id[cat_name]

# # # # #     # ---------------- ATTRIBUTES ----------------
# # # # #     attributes = {}

# # # # #     for p_key, out_key in ATTR_MAP.items():
# # # # #         info = portfolio.get(p_key)
# # # # #         if not info:
# # # # #             continue

# # # # #         val = info.get("label")
# # # # #         if not val or val.lower() == "unknown":
# # # # #             continue

# # # # #         attributes[out_key] = normalize_label(val)

# # # # #     if attributes:
# # # # #         ann["attributes"] = attributes

# # # # #     mapped += 1

# # # # # # =========================================================
# # # # # # SAVE
# # # # # # =========================================================
# # # # # with open(COCO_OUT, "w") as f:
# # # # #     json.dump(coco, f, indent=2)

# # # # # print("\n✅ MERGE COMPLETE")
# # # # # print(f"✔ Mapped objects : {mapped}")
# # # # # print(f"⚠ Unmatched     : {unmatched}")
# # # # # print(f"📄 Output       : {COCO_OUT}")
# # # # import os
# # # # import json
# # # # from collections import defaultdict

# # # # # =========================================================
# # # # # PATHS
# # # # # =========================================================
# # # # BASE = "auto_annotation_pipeline"

# # # # COCO_IN = f"{BASE}/output_v2/coco.json"
# # # # PORTFOLIO_DIR = f"{BASE}/portfolio_output_6"
# # # # COCO_OUT = f"{BASE}/output_v2/coco_merged_fallback.json"

# # # # # =========================================================
# # # # # ATTRIBUTE MAP (portfolio → COCO)
# # # # # =========================================================
# # # # ATTR_MAP = {
# # # #     "by_colour": "Colour",
# # # #     "by_material": "Material",
# # # #     "by_grade": "Grade",
# # # #     "by_application": "Application",
# # # #     "by_general_application_categories": "General Application Categories",
# # # #     "by_cap_material": "Cap Material",
# # # #     "by_feature": "Feature",
# # # #     "by_generic_material_type": "Generic Material Type",
# # # #     "by_damage": "Damaged",
# # # # }

# # # # # =========================================================
# # # # # HELPERS
# # # # # =========================================================
# # # # def normalize_label(s: str) -> str:
# # # #     return s.replace("_", " ").strip().title()

# # # # # =========================================================
# # # # # LOAD COCO
# # # # # =========================================================
# # # # with open(COCO_IN, "r") as f:
# # # #     coco = json.load(f)

# # # # images = {img["id"]: img for img in coco["images"]}
# # # # annotations = coco["annotations"]

# # # # # group annotations by image_id
# # # # anns_by_image = defaultdict(list)
# # # # for ann in annotations:
# # # #     anns_by_image[ann["image_id"]].append(ann)

# # # # # =========================================================
# # # # # LOAD PORTFOLIOS (IMAGE-LEVEL)
# # # # # =========================================================
# # # # portfolio_by_image = {}

# # # # for fname in os.listdir(PORTFOLIO_DIR):
# # # #     if not fname.endswith(".json"):
# # # #         continue
# # # #     if fname == "portfolio_summary.csv":
# # # #         continue

# # # #     with open(os.path.join(PORTFOLIO_DIR, fname), "r") as f:
# # # #         data = json.load(f)

# # # #     q = data.get("query_image")
# # # #     if not q:
# # # #         continue

# # # #     # REMOVE __objX AND EXTENSION
# # # #     base = os.path.splitext(q)[0]
# # # #     if "__obj" in base:
# # # #         base = base.split("__obj")[0]

# # # #     portfolio_by_image[base] = data["portfolio"]

# # # # print(f"🔍 Loaded portfolios for {len(portfolio_by_image)} images")

# # # # # =========================================================
# # # # # CATEGORY REGISTRY
# # # # # =========================================================
# # # # cat_name_to_id = {c["name"]: c["id"] for c in coco.get("categories", [])}
# # # # next_cat_id = max(cat_name_to_id.values(), default=0) + 1

# # # # # =========================================================
# # # # # MERGE (IMAGE-LEVEL)
# # # # # =========================================================
# # # # mapped_images = 0
# # # # mapped_annotations = 0

# # # # for img_id, img in images.items():
# # # #     base_name = os.path.splitext(img["file_name"])[0]
# # # #     portfolio = portfolio_by_image.get(base_name)

# # # #     if not portfolio:
# # # #         continue

# # # #     # ---------- CATEGORY ----------
# # # #     raw_cat = portfolio["by_category"]["label"]
# # # #     cat_name = normalize_label(raw_cat)

# # # #     if cat_name not in cat_name_to_id:
# # # #         cat_name_to_id[cat_name] = next_cat_id
# # # #         coco.setdefault("categories", []).append({
# # # #             "id": next_cat_id,
# # # #             "name": cat_name
# # # #         })
# # # #         next_cat_id += 1

# # # #     cat_id = cat_name_to_id[cat_name]

# # # #     # ---------- ATTRIBUTES ----------
# # # #     attributes = {}

# # # #     for p_key, out_key in ATTR_MAP.items():
# # # #         val = portfolio.get(p_key, {}).get("label")
# # # #         if val and val.lower() != "unknown":
# # # #             attributes[out_key] = normalize_label(val)

# # # #     # APPLY TO ALL ANNOTATIONS OF THIS IMAGE
# # # #     for ann in anns_by_image.get(img_id, []):
# # # #         ann["category_id"] = cat_id
# # # #         if attributes:
# # # #             ann["attributes"] = attributes
# # # #         mapped_annotations += 1

# # # #     mapped_images += 1

# # # # # =========================================================
# # # # # SAVE
# # # # # =========================================================
# # # # with open(COCO_OUT, "w") as f:
# # # #     json.dump(coco, f, indent=2)

# # # # print("\n✅ FALLBACK MERGE COMPLETE")
# # # # print(f"🖼 Images mapped      : {mapped_images}")
# # # # print(f"🧩 Annotations mapped: {mapped_annotations}")
# # # # print(f"📄 Output             : {COCO_OUT}")
# # # import os
# # # import json
# # # from collections import defaultdict

# # # BASE = "auto_annotation_pipeline"

# # # COCO_IN = f"{BASE}/output_v2/coco.json"
# # # PORTFOLIO_DIR = f"{BASE}/portfolio_output_6"
# # # COCO_OUT = f"{BASE}/output_v2/coco_with_portfolio.json"

# # # ATTR_MAP = {
# # #     "by_colour": "Colour",
# # #     "by_material": "Material",
# # #     "by_grade": "Grade",
# # #     "by_application": "Application",
# # #     "by_general_application_categories": "General Application Categories",
# # #     "by_cap_material": "Cap Material",
# # #     "by_feature": "Feature",
# # #     "by_generic_material_type": "Generic Material Type",
# # #     "by_damage": "Damaged",
# # # }

# # # def normalize_key(name: str) -> str:
# # #     """
# # #     Extract stable base:
# # #     IN-UMBERGAUM-LP-24-09-2025-VU0001
# # #     """
# # #     name = os.path.splitext(name)[0]
# # #     if "__obj" in name:
# # #         name = name.split("__obj")[0]
# # #     if "_20" in name:
# # #         name = name.split("_20")[0]
# # #     return name.lower()

# # # def pretty(v: str) -> str:
# # #     return v.replace("_", " ").title()

# # # # ================= LOAD COCO =================
# # # with open(COCO_IN) as f:
# # #     coco = json.load(f)

# # # images = coco["images"]
# # # annotations = coco["annotations"]

# # # anns_by_image = defaultdict(list)
# # # for ann in annotations:
# # #     anns_by_image[ann["image_id"]].append(ann)

# # # # image_id -> normalized base key
# # # image_key = {
# # #     img["id"]: normalize_key(img["file_name"])
# # #     for img in images
# # # }

# # # print("🔍 COCO SAMPLE KEYS:", list(image_key.values())[:3])

# # # # ================= LOAD PORTFOLIOS =================
# # # portfolio_map = {}

# # # for fname in os.listdir(PORTFOLIO_DIR):
# # #     if not fname.endswith(".json"):
# # #         continue
# # #     if fname == "portfolio_summary.csv":
# # #         continue

# # #     with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
# # #         data = json.load(f)

# # #     key = normalize_key(data["query_image"])
# # #     portfolio_map[key] = data["portfolio"]

# # # print("🔍 PORTFOLIO SAMPLE KEYS:", list(portfolio_map.keys())[:3])

# # # # ================= CATEGORY REGISTRY =================
# # # cat_name_to_id = {c["name"]: c["id"] for c in coco.get("categories", [])}
# # # next_cat_id = max(cat_name_to_id.values(), default=0) + 1

# # # mapped_images = 0
# # # mapped_annotations = 0

# # # # ================= MERGE =================
# # # for img in images:
# # #     img_id = img["id"]
# # #     key = image_key[img_id]

# # #     portfolio = portfolio_map.get(key)
# # #     if not portfolio:
# # #         continue

# # #     # ---------- CATEGORY ----------
# # #     raw_cat = portfolio["by_category"]["label"]
# # #     cat_name = pretty(raw_cat)

# # #     if cat_name not in cat_name_to_id:
# # #         cat_name_to_id[cat_name] = next_cat_id
# # #         coco.setdefault("categories", []).append({
# # #             "id": next_cat_id,
# # #             "name": cat_name
# # #         })
# # #         next_cat_id += 1

# # #     cat_id = cat_name_to_id[cat_name]

# # #     # ---------- ATTRIBUTES ----------
# # #     attrs = {}
# # #     for p_key, out_name in ATTR_MAP.items():
# # #         val = portfolio.get(p_key, {}).get("label")
# # #         if val and val.lower() != "unknown":
# # #             attrs[out_name] = pretty(val)

# # #     print(f"✅ SUCCESS MAPPED: {img['file_name']}")
# # #     print(f"   CATEGORY : {cat_name}")
# # #     print(f"   ATTRS    : {attrs}")

# # #     for ann in anns_by_image[img_id]:
# # #         ann["category_id"] = cat_id
# # #         ann["attributes"] = attrs
# # #         mapped_annotations += 1

# # #     mapped_images += 1

# # # # ================= SAVE =================
# # # with open(COCO_OUT, "w") as f:
# # #     json.dump(coco, f, indent=2)

# # # print("\n✅ FINAL MERGE COMPLETE")
# # # print(f"🖼 Images mapped      : {mapped_images}")
# # # print(f"🧩 Annotations mapped: {mapped_annotations}")
# # # print(f"📄 Output             : {COCO_OUT}")
# # import os
# # import json
# # from collections import defaultdict

# # # =========================================================
# # # PATHS
# # # =========================================================
# # BASE_DIR = "auto_annotation_pipeline"

# # COCO_IN = f"{BASE_DIR}/output_v5/coco.json"
# # PORTFOLIO_DIR = f"{BASE_DIR}/portfolio_output_9"
# # COCO_OUT = f"{BASE_DIR}/output_v5/coco_with_portfolio.json"

# # # =========================================================
# # # ATTRIBUTE MAP (OFFICIAL VIEW)
# # # =========================================================
# # ATTR_MAP = {
# #     "by_application": "Application",
# #     "by_general_application_categories": "General Application Categories",
# #     "by_colour": "Colour",
# #     "by_material": "Material",
# #     "by_grade": "Grade",
# #     "by_cap_material": "Cap Material",
# #     "by_feature": "Feature",
# #     "by_generic_material_type": "Generic Material Type",
# #     "by_damage": "Damaged"
# # }

# # # =========================================================
# # # HELPERS
# # # =========================================================
# # def normalize_image_name(fname: str) -> str:
# #     """
# #     COCO filenames:
# #     IN-XXX_2026xxxx_.jpg
# #     Portfolio filenames:
# #     IN-XXX_2026xxxx__obj0.jpg
# #     """
# #     name = os.path.splitext(fname)[0]
# #     return name.rstrip("_")

# # # =========================================================
# # # LOAD COCO
# # # =========================================================
# # with open(COCO_IN, "r") as f:
# #     coco = json.load(f)

# # images = coco["images"]
# # annotations = coco["annotations"]

# # # group annotations per image (ORDER PRESERVED!)
# # anns_by_image = defaultdict(list)
# # for ann in annotations:
# #     anns_by_image[ann["image_id"]].append(ann)

# # imgid_to_name = {
# #     img["id"]: normalize_image_name(img["file_name"])
# #     for img in images
# # }

# # print(f"🖼 Images: {len(images)}")
# # print(f"🧩 Annotations: {len(annotations)}")

# # # =========================================================
# # # LOAD PORTFOLIOS (object-level)
# # # =========================================================
# # portfolio_map = {}

# # for fname in os.listdir(PORTFOLIO_DIR):
# #     if not fname.endswith(".json"):
# #         continue
# #     if fname == "portfolio_summary.csv":
# #         continue

# #     with open(os.path.join(PORTFOLIO_DIR, fname)) as f:
# #         data = json.load(f)

# #     q = data.get("query_image")
# #     if not q or "__obj" not in q:
# #         continue

# #     base = os.path.splitext(q)[0]
# #     img_name, obj_str = base.rsplit("__obj", 1)
# #     portfolio_map[(img_name, int(obj_str))] = data["portfolio"]

# # print(f"📁 Loaded portfolios: {len(portfolio_map)}")

# # # =========================================================
# # # BUILD CATEGORY LIST (FROM PORTFOLIO by_category)
# # # =========================================================
# # category_names = sorted({
# #     p["by_category"]["label"]
# #     for p in portfolio_map.values()
# #     if p.get("by_category", {}).get("label", "UNKNOWN") != "UNKNOWN"
# # })

# # cat_name_to_id = {name: i + 1 for i, name in enumerate(category_names)}

# # coco["categories"] = [
# #     {"id": cid, "name": name}
# #     for name, cid in cat_name_to_id.items()
# # ]

# # # =========================================================
# # # MERGE (OBJECT-SAFE)
# # # =========================================================
# # updated = 0
# # missing = 0

# # for image_id, anns in anns_by_image.items():
# #     img_name = imgid_to_name[image_id]

# #     for obj_index, ann in enumerate(anns):
# #         ann["obj_index"] = obj_index  # ✅ INJECT

# #         key = (img_name, obj_index)
# #         portfolio = portfolio_map.get(key)

# #         if portfolio is None:
# #             missing += 1
# #             continue

# #         # ---------- CATEGORY ----------
# #         cat_label = portfolio["by_category"]["label"]
# #         if cat_label != "UNKNOWN":
# #             ann["category_id"] = cat_name_to_id[cat_label]

# #         # ---------- ATTRIBUTES ----------
# #         attrs = {}
# #         for p_key, out_key in ATTR_MAP.items():
# #             val = portfolio.get(p_key, {}).get("label", "UNKNOWN")
# #             if val != "UNKNOWN":
# #                 attrs[out_key] = val

# #         if attrs:
# #             ann["attributes"] = attrs
# #             updated += 1

# #         # ---------- DEBUG (first few only) ----------
# #         if updated <= 3:
# #             print(f"✅ SUCCESS: {img_name}__obj{obj_index}")
# #             print(f"   ATTRS: {attrs}")

# # # =========================================================
# # # SAVE
# # # =========================================================
# # with open(COCO_OUT, "w") as f:
# #     json.dump(coco, f, indent=2)

# # print("\n================ MERGE SUMMARY ================")
# # print(f"✔ Updated annotations : {updated}")
# # print(f"⚠ Missing portfolios  : {missing}")
# # print(f"📄 Output              : {COCO_OUT}")





# #________Single_Bank_Portfolio______________
# import os
# import json
# from collections import defaultdict

# # =========================================================
# # PATHS
# # =========================================================
# COCO_IN = "/media/wi/ssd_hub/Avinash_work/output_v6/coco.json"
# PORTFOLIO_DIR = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1"
# COCO_OUT = "/media/wi/ssd_hub/Avinash_work/output_v6/coco_with_portfolio.json"

# # =========================================================
# # CLASS MAP
# # =========================================================
# CLASS_MAP = {
#     "Blue_HD": 0,
#     "Red_HD": 1,
#     "White_HD": 2,
#     "Color_HD": 3,
#     "Unknown": 4,
#     "Film": 5,
#     "Oil_Pouch": 6,
#     "Milk_Packaging": 7,
#     "HMLD": 8,
#     "Clear_PP": 9,
#     "White_PP": 10,
#     "Black_PP": 11,
#     "Color_PP": 12,
#     "Red_PP": 13,
#     "HIPS": 14,
#     "MLP": 15,
#     "Newspaper": 16,
#     "Cardboard": 17,
#     "Paper": 18,
#     "Greyboard": 19,
#     "Aluminium_Cans": 20,
#     "Aluminium_Foil": 21,
#     "Steel": 22,
#     "PET": 23,
#     "Glass_PP": 24
# }

# # =========================================================
# # HELPERS
# # =========================================================
# def normalize_image_name(fname: str) -> str:
#     return os.path.splitext(fname)[0]

# # =========================================================
# # LOAD COCO
# # =========================================================
# print("Loading COCO...")

# with open(COCO_IN, "r") as f:
#     coco = json.load(f)

# images = coco["images"]
# annotations = coco["annotations"]

# anns_by_image = defaultdict(list)
# for ann in annotations:
#     anns_by_image[ann["image_id"]].append(ann)

# imgid_to_name = {
#     img["id"]: normalize_image_name(img["file_name"])
#     for img in images
# }

# print(f"🖼 Images: {len(images)}")
# print(f"🧩 Annotations: {len(annotations)}")

# # =========================================================
# # LOAD PORTFOLIOS (CORRECTED FORMAT)
# # =========================================================
# print("Loading portfolio JSONs...")

# portfolio_map = {}

# for fname in os.listdir(PORTFOLIO_DIR):
#     if not fname.endswith(".json"):
#         continue
#     if fname == "portfolio_summary.csv":
#         continue

#     fpath = os.path.join(PORTFOLIO_DIR, fname)

#     try:
#         with open(fpath) as f:
#             data = json.load(f)
#     except:
#         continue

#     q = data.get("query_image")
#     label = data.get("label")

#     if not q or label not in CLASS_MAP:
#         continue

#     base = os.path.splitext(q)[0]

#     # expected format:
#     # IMAGE_NAME__obj2
#     if "__obj" not in base:
#         continue

#     try:
#         img_name, obj_str = base.rsplit("__obj", 1)
#         obj_idx = int(obj_str)
#     except:
#         continue

#     portfolio_map[(img_name, obj_idx)] = CLASS_MAP[label]

# print(f"📁 Loaded portfolios: {len(portfolio_map)}")

# # =========================================================
# # BUILD COCO CATEGORY LIST
# # =========================================================
# coco["categories"] = [
#     {"id": cid, "name": name}
#     for name, cid in CLASS_MAP.items()
# ]

# # =========================================================
# # MERGE (OBJECT SAFE)
# # =========================================================
# print("Merging labels into COCO...")

# updated = 0
# missing = 0

# for image_id, anns in anns_by_image.items():
#     img_name = imgid_to_name[image_id]

#     for obj_index, ann in enumerate(anns):

#         key = (img_name, obj_index)
#         class_id = portfolio_map.get(key)

#         if class_id is None:
#             missing += 1
#             continue

#         ann["category_id"] = class_id
#         updated += 1

#         if updated <= 5:
#             print(f"✅ Updated: {img_name}__obj{obj_index} → class {class_id}")

# # =========================================================
# # SAVE
# # =========================================================
# with open(COCO_OUT, "w") as f:
#     json.dump(coco, f, indent=2)

# print("\n================ MERGE SUMMARY ================")
# print(f"✔ Updated annotations : {updated}")
# print(f"⚠ Missing portfolios  : {missing}")
# print(f"📄 Output              : {COCO_OUT}")




import os
import json
from collections import defaultdict

# =========================================================
# PATHS
# =========================================================
COCO_IN = "/media/wi/ssd_hub/Avinash_work/output_v6/coco.json"
PORTFOLIO_DIR = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1"
COCO_OUT = "/media/wi/ssd_hub/Avinash_work/output_v6/coco_with_portfolio.json"

# =========================================================
# CLASS MAP
# =========================================================
CLASS_MAP = {
    "Blue_HD": 0,
    "Red_HD": 1,
    "White_HD": 2,
    "Color_HD": 3,
    "Unknown": 4,
    "Film": 5,
    "Oil_Pouch": 6,
    "Milk_Packaging": 7,
    "HMLD": 8,
    "Clear_PP": 9,
    "White_PP": 10,
    "Black_PP": 11,
    "Color_PP": 12,
    "Red_PP": 13,
    "HIPS": 14,
    "MLP": 15,
    "Newspaper": 16,
    "Cardboard": 17,
    "Paper": 18,
    "Greyboard": 19,
    "Aluminium_Cans": 20,
    "Aluminium_Foil": 21,
    "Steel": 22,
    "PET": 23,
    "Glass_PP": 24
}

# =========================================================
# HELPERS
# =========================================================
def normalize_image_name(fname: str) -> str:
    """
    Removes extension and trailing underscores.
    """
    name = os.path.splitext(fname)[0]
    return name.rstrip("_")

# =========================================================
# LOAD COCO
# =========================================================
print("Loading COCO...")

with open(COCO_IN, "r") as f:
    coco = json.load(f)

images = coco["images"]
annotations = coco["annotations"]

anns_by_image = defaultdict(list)
for ann in annotations:
    anns_by_image[ann["image_id"]].append(ann)

imgid_to_name = {
    img["id"]: normalize_image_name(img["file_name"])
    for img in images
}

print(f"🖼 Images: {len(images)}")
print(f"🧩 Annotations: {len(annotations)}")

# =========================================================
# LOAD PORTFOLIOS
# =========================================================
print("Loading portfolio JSONs...")

portfolio_map = {}

for fname in os.listdir(PORTFOLIO_DIR):
    if not fname.endswith(".json"):
        continue
    if fname == "portfolio_summary.csv":
        continue

    fpath = os.path.join(PORTFOLIO_DIR, fname)

    try:
        with open(fpath) as f:
            data = json.load(f)
    except:
        continue

    q = data.get("query_image")
    label = data.get("label")

    if not q or label not in CLASS_MAP:
        continue

    base = os.path.splitext(q)[0]

    # expected:
    # IMAGE__obj2
    if "__obj" not in base:
        continue

    try:
        img_name, obj_str = base.rsplit("__obj", 1)
        obj_idx = int(obj_str)
    except:
        continue

    img_name = img_name.rstrip("_")  # normalize

    portfolio_map[(img_name, obj_idx)] = CLASS_MAP[label]

print(f"📁 Loaded portfolios: {len(portfolio_map)}")

# =========================================================
# BUILD COCO CATEGORY LIST
# =========================================================
coco["categories"] = [
    {"id": cid, "name": name}
    for name, cid in CLASS_MAP.items()
]

# =========================================================
# MERGE
# =========================================================
print("Merging labels into COCO...")

updated = 0
missing = 0

for image_id, anns in anns_by_image.items():
    img_name = imgid_to_name[image_id]

    for obj_index, ann in enumerate(anns):

        key = (img_name, obj_index)
        class_id = portfolio_map.get(key)

        if class_id is None:
            missing += 1
            continue

        ann["category_id"] = class_id
        updated += 1

        if updated <= 5:
            print(f"✅ Updated: {img_name}__obj{obj_index} → class {class_id}")

# =========================================================
# SAVE
# =========================================================
with open(COCO_OUT, "w") as f:
    json.dump(coco, f, indent=2)

print("\n================ MERGE SUMMARY ================")
print(f"✔ Updated annotations : {updated}")
print(f"⚠ Missing portfolios  : {missing}")
print(f"📄 Output              : {COCO_OUT}")

