import json

INPUT_JSON = "Umbergaum_2/images/annotations/instances_default.json"
OUTPUT_JSON = "Umbergaum_2/images/annotations/instances_default_cleaned.json"
REMOVE_CLASS_NAME = "object"

with open(INPUT_JSON, "r") as f:
    data = json.load(f)

# 1️⃣ Find category IDs to remove
remove_ids = {
    c["id"] for c in data["categories"]
    if c["name"] == REMOVE_CLASS_NAME
}

# 2️⃣ Remove category entry
data["categories"] = [
    c for c in data["categories"]
    if c["id"] not in remove_ids
]

# 3️⃣ Remove all annotations using that category
data["annotations"] = [
    ann for ann in data["annotations"]
    if ann["category_id"] not in remove_ids
]

with open(OUTPUT_JSON, "w") as f:
    json.dump(data, f, indent=2)

print(f"Removed category '{REMOVE_CLASS_NAME}' and its annotations")
