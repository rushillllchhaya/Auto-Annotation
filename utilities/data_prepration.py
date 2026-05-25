# # # import os
# # # import json
# # # from PIL import Image
# # # from tqdm import tqdm

# # # # -------------------------
# # # # CONFIG
# # # # -------------------------
# # # ANN_DIR = "downloaded_annotations"
# # # IMG_DIR = "downloaded_images"
# # # OUT_DIR = "output_crops"

# # # os.makedirs(OUT_DIR, exist_ok=True)

# # # # -------------------------
# # # # HELPERS
# # # # -------------------------
# # # def safe_name(name):
# # #     return str(name).strip().replace(" ", "_").replace("/", "_").lower()

# # # def ensure_dir(path):
# # #     os.makedirs(path, exist_ok=True)

# # # # -------------------------
# # # # MAIN LOOP
# # # # -------------------------
# # # for ann_file in os.listdir(ANN_DIR):
# # #     if not ann_file.endswith(".json"):
# # #         continue

# # #     ann_path = os.path.join(ANN_DIR, ann_file)

# # #     with open(ann_path, "r") as f:
# # #         data = json.load(f)

# # #     image_name = os.path.basename(data["data"]["image"])
# # #     img_path = os.path.join(IMG_DIR, image_name)

# # #     if not os.path.exists(img_path):
# # #         print(f"❌ Missing image: {image_name}")
# # #         continue

# # #     image = Image.open(img_path).convert("RGB")
# # #     W, H = image.size

# # #     annotations = data.get("annotations", [])

# # #     for ann in annotations:
# # #         results = ann.get("result", [])

# # #         for idx, res in enumerate(results):
# # #             if res.get("type") != "rectanglelabels":
# # #                 continue

# # #             value = res["value"]

# # #             # Convert % → pixel
# # #             x = int(value["x"] / 100 * W)
# # #             y = int(value["y"] / 100 * H)
# # #             w = int(value["width"] / 100 * W)
# # #             h = int(value["height"] / 100 * H)

# # #             crop = image.crop((x, y, x + w, y + h))

# # #             # Category
# # #             category = safe_name(value["rectanglelabels"][0])

# # #             # Attributes (Material, Colour, Damage, etc.)
# # #             attributes = res.get("attributes", {})

# # #             crop_name = f"{os.path.splitext(image_name)[0]}_{idx}.jpg"

# # #             # -------------------------
# # #             # SAVE BY CATEGORY
# # #             # -------------------------
# # #             cat_dir = os.path.join(OUT_DIR, "by_category", category)
# # #             ensure_dir(cat_dir)
# # #             crop.save(os.path.join(cat_dir, crop_name))

# # #             # -------------------------
# # #             # SAVE BY EACH ATTRIBUTE
# # #             # -------------------------
# # #             for attr_key, attr_val in attributes.items():
# # #                 attr_key_safe = safe_name(attr_key)
# # #                 attr_val_safe = safe_name(attr_val)

# # #                 out_dir = os.path.join(
# # #                     OUT_DIR,
# # #                     f"by_{attr_key_safe}",
# # #                     attr_val_safe
# # #                 )
# # #                 ensure_dir(out_dir)
# # #                 crop.save(os.path.join(out_dir, crop_name))

# # # print("✅ All crops exported successfully.")
# # #!/usr/bin/env python3
# # """
# # Robust data_prepration.py
# # Crops annotated rectangles from a variety of Label-Studio / custom JSON shapes.

# # Place this script next to:
# # - downloaded_annotations/   (containing .json files; can be single object or list)
# # - downloaded_images/        (images)
# # Output -> output_crops/
# # """
# # import os
# # import json
# # from PIL import Image
# # from tqdm import tqdm
# # from urllib.parse import urlparse

# # # --- CONFIG ---
# # ANN_DIR = "downloaded_annotations"
# # IMG_DIR = "downloaded_images"
# # OUT_DIR = "output_crops"

# # os.makedirs(OUT_DIR, exist_ok=True)

# # # --- HELPERS ---
# # def safe_name(s):
# #     if s is None:
# #         return "unknown"
# #     return str(s).strip().replace(" ", "_").replace("/", "_").replace("\\", "_")

# # def ensure_dir(d):
# #     if not os.path.exists(d):
# #         os.makedirs(d, exist_ok=True)

# # def basename_from_candidate(candidate):
# #     """Try to extract a local filename from a candidate that might be a url or path."""
# #     if candidate is None:
# #         return None
# #     # if it's like {"image": {"some": "structure"}}, bail
# #     if isinstance(candidate, dict):
# #         return None
# #     # If a URL, parse path
# #     try:
# #         parsed = urlparse(candidate)
# #         if parsed.path:
# #             name = os.path.basename(parsed.path)
# #             if name:
# #                 return name
# #     except Exception:
# #         pass
# #     # fallback to basename
# #     return os.path.basename(str(candidate))

# # def maybe_get_image_name(item):
# #     """Try many common places where an image reference might be stored."""
# #     # item may be a dict that contains 'data', or 'image', or top-level keys
# #     if not isinstance(item, dict):
# #         return None

# #     # Common Label Studio keys
# #     possible = []
# #     if "data" in item and isinstance(item["data"], dict):
# #         possible += [
# #             item["data"].get("image"),
# #             item["data"].get("image_url"),
# #             item["data"].get("file"),
# #             item["data"].get("imagePath"),
# #         ]
# #     possible += [
# #         item.get("image"),
# #         item.get("image_url"),
# #         item.get("file"),
# #         item.get("file_upload"),
# #         item.get("imagePath"),
# #         item.get("image_url"),
# #         item.get("imageName"),
# #     ]

# #     for cand in possible:
# #         name = basename_from_candidate(cand)
# #         if name:
# #             return name
# #     return None

# # def find_annotations_container(item):
# #     """Return a list of annotation objects (each likely contains 'result')."""
# #     if not isinstance(item, dict):
# #         return []
# #     # Common places
# #     if "annotations" in item and isinstance(item["annotations"], list):
# #         return item["annotations"]
# #     if "predictions" in item and isinstance(item["predictions"], list):
# #         return item["predictions"]
# #     # sometimes results directly at top
# #     if "result" in item and isinstance(item["result"], list):
# #         return [ {"result": item["result"]} ]
# #     if "results" in item and isinstance(item["results"], list):
# #         return [ {"result": item["results"]} ]
# #     # fallback empty
# #     return []

# # def to_pixels(value, total_size):
# #     """Convert a coordinate value to pixels. Accepts:
# #        - fraction (0..1)
# #        - percent (0..100)
# #        - pixels (>100)
# #     """
# #     try:
# #         v = float(value)
# #     except Exception:
# #         return 0
# #     if v <= 1.0:
# #         return int(v * total_size)
# #     if v <= 100.0:
# #         return int((v / 100.0) * total_size)
# #     return int(v)

# # def extract_results_list(ann_object):
# #     """Given an annotation object (which may be Label Studio style),
# #        return the 'result' list if present, otherwise try to find common alternatives.
# #     """
# #     if not isinstance(ann_object, dict):
# #         return []
# #     if "result" in ann_object and isinstance(ann_object["result"], list):
# #         return ann_object["result"]
# #     if "results" in ann_object and isinstance(ann_object["results"], list):
# #         return ann_object["results"]
# #     # older/custom shapes
# #     # maybe the annotation object itself is a single result entry
# #     candidate_keys = ["value", "type"]
# #     if any(k in ann_object for k in candidate_keys):
# #         return [ann_object]
# #     return []

# # # --- MAIN ---
# # print("Starting cropping...")

# # json_files = [f for f in os.listdir(ANN_DIR) if f.endswith(".json")]
# # if not json_files:
# #     print("No JSON files found in", ANN_DIR)

# # for jf in tqdm(json_files, desc="annotation files"):
# #     path = os.path.join(ANN_DIR, jf)
# #     try:
# #         with open(path, "r", encoding="utf-8") as fh:
# #             content = json.load(fh)
# #     except Exception as e:
# #         print(f"Failed to parse {jf}: {e}")
# #         continue

# #     # content may be a list of tasks, or a single dict
# #     items = content if isinstance(content, list) else [content]

# #     for item_idx, item in enumerate(items):
# #         img_name = maybe_get_image_name(item)
# #         if not img_name:
# #             # try to get from item['data'] if it's a nested json string
# #             # if no image name, skip but log
# #             print(f"Skipping item {jf}#{item_idx}: no image reference found.")
# #             continue

# #         img_path = os.path.join(IMG_DIR, img_name)
# #         if not os.path.exists(img_path):
# #             print(f"Missing image file for {img_name} (referenced in {jf} item {item_idx})")
# #             continue

# #         # open once per item
# #         try:
# #             img = Image.open(img_path).convert("RGB")
# #         except Exception as e:
# #             print(f"Failed opening image {img_path}: {e}")
# #             continue

# #         W, H = img.size

# #         ann_containers = find_annotations_container(item)
# #         if len(ann_containers) == 0:
# #             # possibly item itself is an annotation with 'result' directly
# #             ann_containers = find_annotations_container({"result": item.get("result", [])})

# #         if not ann_containers:
# #             # nothing to do for this item
# #             continue

# #         # iterate over annotation containers (each usually has 'result' list)
# #         for ann_i, ann_obj in enumerate(ann_containers):
# #             results = extract_results_list(ann_obj)

# #             for res_i, res in enumerate(results):
# #                 # each res should have a 'value' dict with bbox info or be itself that dict
# #                 value = res.get("value") if isinstance(res, dict) and "value" in res else res

# #                 # Try multiple keys to fetch bbox coords
# #                 x_keys = ["x", "left", "x_min", "xmin"]
# #                 y_keys = ["y", "top", "y_min", "ymin"]
# #                 w_keys = ["width", "w", "xmax_minus_xmin", "w_px"]
# #                 h_keys = ["height", "h", "ymax_minus_ymin", "h_px"]

# #                 def find_first(keys):
# #                     for k in keys:
# #                         if isinstance(value, dict) and k in value:
# #                             return value[k]
# #                     return None

# #                 x_v = find_first(x_keys)
# #                 y_v = find_first(y_keys)
# #                 w_v = find_first(w_keys)
# #                 h_v = find_first(h_keys)

# #                 # If bbox not present, skip (we only support rectangle crops here)
# #                 if x_v is None or y_v is None or w_v is None or h_v is None:
# #                     # Could be segmentation/mask/points - skip with a note
# #                     # but try: sometimes label-studio uses 'points' or 'coordinates' - skipping
# #                     # print once for debug
# #                     # print(f"Skipping res (no bbox) in {jf} item {item_idx} ann {ann_i} res {res_i}")
# #                     continue

# #                 x_px = to_pixels(x_v, W)
# #                 y_px = to_pixels(y_v, H)
# #                 w_px = to_pixels(w_v, W)
# #                 h_px = to_pixels(h_v, H)

# #                 # Keep within bounds
# #                 x1 = max(0, x_px)
# #                 y1 = max(0, y_px)
# #                 x2 = min(W, x_px + max(1, w_px))
# #                 y2 = min(H, y_px + max(1, h_px))

# #                 if x2 <= x1 or y2 <= y1:
# #                     # invalid box
# #                     continue

# #                 crop = img.crop((x1, y1, x2, y2))

# #                 # extract category/label from common fields
# #                 label = None
# #                 # label candidates inside value
# #                 label_fields = ["rectanglelabels", "labels", "label", "choice", "choices"]
# #                 for lf in label_fields:
# #                     if isinstance(value, dict) and lf in value:
# #                         v = value[lf]
# #                         if isinstance(v, list) and len(v) > 0:
# #                             label = v[0]
# #                             break
# #                         if isinstance(v, str):
# #                             label = v
# #                             break
# #                         if isinstance(v, dict) and "value" in v:
# #                             label = v["value"]
# #                             break

# #                 if not label:
# #                     # fallback to res.get('from_name') or metadata
# #                     label = res.get("from_name") or res.get("origin") or "unknown"

# #                 label_safe = safe_name(label)

# #                 # collect other attributes present in 'value' (excluding bbox keys & label keys)
# #                 # value might contain many keys — pick ones that are strings / simple values
# #                 attributes = {}
# #                 if isinstance(value, dict):
# #                     # keys to ignore
# #                     ignore_keys = set(x_keys + y_keys + w_keys + h_keys + label_fields + ["rotation", "type"])
# #                     for k, v in value.items():
# #                         if k in ignore_keys:
# #                             continue
# #                         # if simple scalar -> treat as attribute
# #                         if isinstance(v, (str, int, float)):
# #                             attributes[k] = v
# #                         elif isinstance(v, list) and len(v) > 0 and all(isinstance(i, (str, int, float)) for i in v):
# #                             attributes[k] = v[0]

# #                 # also check for an 'attributes' dict inside res
# #                 if isinstance(res, dict) and "attributes" in res and isinstance(res["attributes"], dict):
# #                     for k, v in res["attributes"].items():
# #                         attributes[k] = v

# #                 # create output filename (unique-ish)
# #                 base_noext = os.path.splitext(img_name)[0]
# #                 out_name = f"{base_noext}_item{item_idx}_ann{ann_i}_res{res_i}.jpg"

# #                 # Save by category
# #                 cat_dir = os.path.join(OUT_DIR, "by_category", label_safe)
# #                 ensure_dir(cat_dir)
# #                 crop.save(os.path.join(cat_dir, out_name))

# #                 # Save by each attribute
# #                 for a_k, a_v in attributes.items():
# #                     a_k_s = safe_name(a_k)
# #                     a_v_s = safe_name(a_v)
# #                     out_dir = os.path.join(OUT_DIR, f"by_{a_k_s}", a_v_s)
# #                     ensure_dir(out_dir)
# #                     crop.save(os.path.join(out_dir, out_name))

# # print("Done. Crops are in", OUT_DIR)
# #!/usr/bin/env python3
# """
# Robust crop-exporter tuned for JSONs that include keys like:
#   { "attr": {...}, "image": {"path": "20250108T160947_66.jpeg", "size":[1200,1920]}, ... }

# Saves crops into output_crops/
# """
# import os
# import json
# from PIL import Image
# from tqdm import tqdm
# from urllib.parse import urlparse

# # ---------------- CONFIG ----------------
# ANN_DIR = "downloaded_annotations"
# IMG_DIR = "downloaded_images"
# OUT_DIR = "output_crops"
# DEFAULT_EXTS = [".jpg", ".jpeg", ".png"]

# os.makedirs(OUT_DIR, exist_ok=True)

# # --------------- HELPERS ----------------
# def safe_name(s):
#     if s is None:
#         return "unknown"
#     return str(s).strip().replace(" ", "_").replace("/", "_").replace("\\", "_")

# def ensure_dir(d):
#     os.makedirs(d, exist_ok=True)

# def basename_from_candidate(candidate):
#     """Extract filename from url/path or return basename if string path-like."""
#     if candidate is None:
#         return None
#     if isinstance(candidate, dict):
#         return None
#     try:
#         parsed = urlparse(str(candidate))
#         if parsed.path:
#             name = os.path.basename(parsed.path)
#             if name:
#                 return name
#     except Exception:
#         pass
#     return os.path.basename(str(candidate))

# def image_name_from_json(content, ann_filename):
#     """
#     Try multiple common places to find the image name.
#     Priorities:
#       1) top-level "image.path"
#       2) top-level "image" (string)
#       3) data.image, data.image_path...
#       4) first element if JSON is a list: element['image']['path']
#       5) fallback: derive from annotation filename (remove _annotations)
#     """
#     # direct top-level object
#     def try_obj(obj):
#         if not isinstance(obj, dict):
#             return None
#         # common keys
#         for key in ("image", "image_url", "file", "file_upload", "imagePath", "image_name", "imageName"):
#             v = obj.get(key)
#             if v:
#                 name = basename_from_candidate(v if isinstance(v, (str, dict)) else None)
#                 if name:
#                     return name
#         # nested dict under 'image' with 'path'
#         im = obj.get("image")
#         if isinstance(im, dict):
#             name = basename_from_candidate(im.get("path") or im.get("file") or im.get("name"))
#             if name:
#                 return name
#         # label-studio shape: data.image
#         if "data" in obj and isinstance(obj["data"], dict):
#             for k in ("image", "image_url", "file", "imagePath"):
#                 name = basename_from_candidate(obj["data"].get(k))
#                 if name:
#                     return name
#         return None

#     # If content is list, try first few elements
#     if isinstance(content, list) and len(content) > 0:
#         for el in content[:4]:
#             n = try_obj(el)
#             if n:
#                 return n
#     # If content is dict, try it directly
#     if isinstance(content, dict):
#         n = try_obj(content)
#         if n:
#             return n
#     # fallback derive from filename
#     base = os.path.splitext(os.path.basename(ann_filename))[0]
#     base = base.replace("_annotations", "").replace("-annotations", "")
#     # try to find a matching file in IMG_DIR with common extensions:
#     for ext in DEFAULT_EXTS:
#         cand = base + ext
#         if os.path.exists(os.path.join(IMG_DIR, cand)):
#             return cand
#     # If base itself exists (maybe already has extension)
#     if os.path.exists(os.path.join(IMG_DIR, base)):
#         return base
#     # else return base + default ext (.jpg) — might be wrong, but caller will check existence
#     return base + ".jpg"

# def load_json(path):
#     with open(path, "r", encoding="utf-8") as fh:
#         return json.load(fh)

# def find_annotation_containers(content):
#     """
#     Return a list of annotation containers where 'result' or 'objects' are likely stored.
#     """
#     containers = []
#     if isinstance(content, dict):
#         # direct keys
#         for k in ("annotations", "predictions", "results", "result", "objects", "shapes", "regions"):
#             if k in content and isinstance(content[k], list):
#                 # normalize: if 'result' is a list of items
#                 if k in ("results", "result"):
#                     containers.append({"result": content[k]})
#                 else:
#                     # wrap each as container with 'result'
#                     containers.append({"result": content[k]})
#         # some formats store tasks as list in top-level under e.g. "items"
#         if "items" in content and isinstance(content["items"], list):
#             for it in content["items"]:
#                 if isinstance(it, dict):
#                     if "result" in it and isinstance(it["result"], list):
#                         containers.append(it)
#                     elif "annotations" in it:
#                         containers.append({"result": it["annotations"]})
#     elif isinstance(content, list):
#         # each list element may be a task with 'result'
#         for el in content:
#             if isinstance(el, dict):
#                 if "result" in el and isinstance(el["result"], list):
#                     containers.append(el)
#                 elif "annotations" in el and isinstance(el["annotations"], list):
#                     containers.append({"result": el["annotations"]})
#                 elif "objects" in el and isinstance(el["objects"], list):
#                     containers.append({"result": el["objects"]})
#     return containers

# def extract_bbox_from_result_item(value):
#     """
#     Accept different rectangle formats:
#       - {x, y, width, height} where coordinates are percent (0..100) or fraction (0..1) or pixels
#       - {left, top, width, height}
#       - {"bbox": [x,y,w,h]} (COCO-like)
#       - {"points": ... } -> ignored
#     Returns (x_px, y_px, w_px, h_px, coords_are_relative_bool)
#     """
#     if not isinstance(value, dict):
#         return None
#     # direct keys
#     for keys in (("x","y","width","height"), ("left","top","width","height"), ("xmin","ymin","xmax","ymax")):
#         if all(k in value for k in keys):
#             if keys == ("xmin","ymin","xmax","ymax"):
#                 try:
#                     x = float(value["xmin"]); y = float(value["ymin"])
#                     x2 = float(value["xmax"]); y2 = float(value["ymax"])
#                     w = x2 - x; h = y2 - y
#                     return (x, y, w, h, True)  # True denotes might be relative or absolute; caller will decide
#                 except Exception:
#                     pass
#             else:
#                 try:
#                     x = float(value[keys[0]]); y = float(value[keys[1]])
#                     w = float(value[keys[2]]); h = float(value[keys[3]])
#                     return (x, y, w, h, True)
#                 except Exception:
#                     pass
#     # bbox array
#     if "bbox" in value and isinstance(value["bbox"], (list,tuple)) and len(value["bbox"]) >= 4:
#         try:
#             x,y,w,h = map(float, value["bbox"][:4])
#             return (x,y,w,h, True)
#         except Exception:
#             pass
#     # some exports put bbox under "value"
#     if "value" in value and isinstance(value["value"], dict):
#         return extract_bbox_from_result_item(value["value"])
#     return None

# def to_pixels(v, total):
#     """Convert fraction, percent, or pixel number to pixels."""
#     try:
#         f = float(v)
#     except Exception:
#         return 0
#     if f <= 1.0:
#         return int(round(f * total))
#     if f <= 100.0:
#         # likely percent
#         return int(round((f / 100.0) * total))
#     return int(round(f))  # already pixels

# # ---------------- MAIN PROCESS ----------------
# print("Starting: scanning", ANN_DIR)
# json_files = [f for f in os.listdir(ANN_DIR) if f.endswith(".json")]
# if not json_files:
#     print("No JSON files found in", ANN_DIR)
#     raise SystemExit(1)

# for jf in tqdm(json_files, desc="annotation files"):
#     jpath = os.path.join(ANN_DIR, jf)
#     try:
#         content = load_json(jpath)
#     except Exception as e:
#         print(f"Failed to parse {jf}: {e}")
#         continue

#     img_name = image_name_from_json(content, jf)
#     img_path = os.path.join(IMG_DIR, img_name)
#     if not os.path.exists(img_path):
#         # if JSON contained image.size but image.path used different case, try alternate discovery
#         alt = None
#         # search image.path inside first element if list
#         if isinstance(content, list) and len(content) > 0 and isinstance(content[0], dict):
#             alt = basename_from_candidate(content[0].get("image", {}).get("path") if isinstance(content[0].get("image"), dict) else content[0].get("image"))
#         if alt and os.path.exists(os.path.join(IMG_DIR, alt)):
#             img_name = alt
#             img_path = os.path.join(IMG_DIR, img_name)
#         else:
#             print(f"Skipping item {jf}: image not found -> tried '{img_name}'")
#             continue

#     # open image to get accurate W,H
#     try:
#         img = Image.open(img_path).convert("RGB")
#         W, H = img.size
#     except Exception as e:
#         print(f"Failed to open image {img_path}: {e}")
#         continue

#     # record image.size if available in JSON for reference
#     json_image_size = None
#     if isinstance(content, dict) and "image" in content and isinstance(content["image"], dict):
#         json_image_size = content["image"].get("size")  # e.g. [1200,1920]

#     # find annotation containers
#     containers = find_annotation_containers(content)
#     if not containers:
#         # maybe content itself is an annotation container with 'result'
#         if isinstance(content, dict) and "result" in content and isinstance(content["result"], list):
#             containers = [content]
#     if not containers:
#         # fallback: if content is list, each element could be result list
#         if isinstance(content, list):
#             for el in content:
#                 if isinstance(el, dict) and "result" in el:
#                     containers.append(el)

#     if not containers:
#         # nothing to crop
#         # print minimal log to reduce spam
#         # print(f"No annotation results found in {jf}")
#         continue

#     # iterate through containers and their result lists
#     for c_idx, cont in enumerate(containers):
#         results = cont.get("result") if isinstance(cont, dict) else []
#         for r_idx, res in enumerate(results):
#             # res may be dict with 'value' or the bbox keys directly
#             value = res.get("value") if isinstance(res, dict) and "value" in res else res

#             bbox = extract_bbox_from_result_item(value)
#             if bbox is None:
#                 # skip non-rectangle (masks/polygons/points)
#                 continue

#             x_raw, y_raw, w_raw, h_raw, _maybe_rel = bbox
#             # Convert to pixels. We assume x/y/w/h are relative (percent/fraction) if <=100 or <=1, else absolute pixels.
#             x_px = to_pixels(x_raw, W)
#             y_px = to_pixels(y_raw, H)
#             w_px = to_pixels(w_raw, W) if abs(w_raw) <= max(W, H)*2 else int(round(w_raw))
#             h_px = to_pixels(h_raw, H) if abs(h_raw) <= max(W, H)*2 else int(round(h_raw))

#             x1 = max(0, x_px)
#             y1 = max(0, y_px)
#             x2 = min(W, x_px + max(1, w_px))
#             y2 = min(H, y_px + max(1, h_px))
#             if x2 <= x1 or y2 <= y1:
#                 continue

#             crop = img.crop((x1, y1, x2, y2))

#             # get label/category
#             label = None
#             if isinstance(value, dict):
#                 for lf in ("rectanglelabels", "labels", "label", "choice", "choices", "class"):
#                     if lf in value:
#                         v = value[lf]
#                         if isinstance(v, list) and len(v) > 0:
#                             label = v[0]
#                             break
#                         if isinstance(v, str):
#                             label = v
#                             break
#             # fallback: check res keys
#             if not label:
#                 label = res.get("from_name") or res.get("label") or "unknown"
#             label_safe = safe_name(label)

#             # collect simple attributes
#             attributes = {}
#             if isinstance(value, dict):
#                 # exclude bbox keys
#                 exclude = set(["x","y","width","height","left","top","bbox","rectanglelabels","labels","label","choice","choices"])
#                 for k,v in value.items():
#                     if k in exclude: continue
#                     if isinstance(v, (str,int,float)):
#                         attributes[k] = v
#                     elif isinstance(v, list) and len(v)>0 and isinstance(v[0], (str,int,float)):
#                         attributes[k] = v[0]
#             # also check 'attributes' key on res
#             if isinstance(res, dict) and "attributes" in res and isinstance(res["attributes"], dict):
#                 for k,v in res["attributes"].items():
#                     attributes[k] = v

#             # prepare output name
#             base = os.path.splitext(img_name)[0]
#             out_name = f"{base}_cont{c_idx}_res{r_idx}.jpg"

#             # save by category
#             cat_dir = os.path.join(OUT_DIR, "by_category", safe_name(label_safe))
#             ensure_dir(cat_dir)
#             crop.save(os.path.join(cat_dir, out_name))

#             # save by each attribute
#             for a_k, a_v in attributes.items():
#                 out_dir = os.path.join(OUT_DIR, f"by_{safe_name(a_k)}", safe_name(a_v))
#                 ensure_dir(out_dir)
#                 crop.save(os.path.join(out_dir, out_name))

# # done
# print("Done. Crops are in", OUT_DIR)
import os
import json
import cv2
import numpy as np
from tqdm import tqdm

# ---------------- CONFIG ----------------
ANNOTATION_DIR = "downloaded_annotations"
IMAGE_DIR = "downloaded_images"
OUTPUT_DIR = "output_crops"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------- HELPERS ----------------
def safe_name(s):
    return str(s).strip().replace(" ", "_").replace("/", "_").lower()

def ensure_dir(p):
    os.makedirs(p, exist_ok=True)

# ---------------- MAIN ----------------
json_files = [f for f in os.listdir(ANNOTATION_DIR) if f.endswith(".json")]

for jf in tqdm(json_files, desc="annotation files"):
    with open(os.path.join(ANNOTATION_DIR, jf), "r") as f:
        data = json.load(f)

    # ------------------------------------
    # Build label_id → category name map
    # ------------------------------------
    label_map = {}
    labels = data["categories"]["label"]["labels"]
    for idx, lbl in enumerate(labels):
        label_map[idx] = lbl["name"]

    # ------------------------------------
    # Iterate ITEMS (THIS WAS THE KEY BUG)
    # ------------------------------------
    for item_idx, item in enumerate(data["items"]):

        img_name = item["image"]["path"]
        img_path = os.path.join(IMAGE_DIR, img_name)

        if not os.path.exists(img_path):
            print(f"[MISS] Image not found: {img_name}")
            continue

        image = cv2.imread(img_path)
        if image is None:
            print(f"[CORRUPT] Cannot read image: {img_name}")
            continue

        H, W = image.shape[:2]
        frame_id = item.get("attr", {}).get("frame", "unknown")

        # --------------------------------
        # Iterate ANNOTATIONS
        # --------------------------------
        for ann_idx, ann in enumerate(item["annotations"]):

            if ann["type"] != "polygon":
                continue

            # -------- Category --------
            label_id = ann.get("label_id", -1)
            category = label_map.get(label_id, "Unknown")
            category_safe = safe_name(category)

            # -------- Polygon → bbox --------
            pts = np.array(ann["points"], dtype=np.float32).reshape(-1, 2)
            pts[:, 0] = np.clip(pts[:, 0], 0, W - 1)
            pts[:, 1] = np.clip(pts[:, 1], 0, H - 1)

            x, y, bw, bh = cv2.boundingRect(pts.astype(np.int32))
            if bw <= 0 or bh <= 0:
                continue

            crop = image[y:y+bh, x:x+bw]
            if crop.size == 0:
                continue

            # -------- Attributes --------
            attrs = ann.get("attributes", {})
            material = safe_name(attrs.get("Material", "Unknown"))

            # -------- Filename --------
            base = os.path.splitext(img_name)[0]
            out_name = f"{base}_frame{frame_id}_obj{ann_idx}.jpg"

            # ===============================
            # SAVE: by CATEGORY
            # ===============================
            cat_dir = os.path.join(OUTPUT_DIR, "by_category", category_safe)
            ensure_dir(cat_dir)
            cv2.imwrite(os.path.join(cat_dir, out_name), crop)

            # ===============================
            # SAVE: by MATERIAL
            # ===============================
            mat_dir = os.path.join(OUTPUT_DIR, "by_material", material)
            ensure_dir(mat_dir)
            cv2.imwrite(os.path.join(mat_dir, out_name), crop)

            # ===============================
            # SAVE: by EACH ATTRIBUTE
            # ===============================
            for k, v in attrs.items():
                attr_dir = os.path.join(
                    OUTPUT_DIR,
                    f"by_{safe_name(k)}",
                    safe_name(v)
                )
                ensure_dir(attr_dir)
                cv2.imwrite(os.path.join(attr_dir, out_name), crop)

print("✅ Cropping completed. Output in:", OUTPUT_DIR)
