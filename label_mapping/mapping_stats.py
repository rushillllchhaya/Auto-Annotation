# # import os
# # import json
# # from collections import Counter

# # # =========================================================
# # # PATH
# # # =========================================================
# # PORTFOLIO_DIR = "auto_annotation_pipeline/portfolio_output_6"

# # # =========================================================
# # # COLLECT STATS
# # # =========================================================
# # counter = Counter()
# # total = 0
# # missing = 0

# # for fname in os.listdir(PORTFOLIO_DIR):
# #     if not fname.endswith(".json"):
# #         continue
# #     if fname == "portfolio_summary.csv":
# #         continue

# #     path = os.path.join(PORTFOLIO_DIR, fname)

# #     try:
# #         with open(path) as f:
# #             data = json.load(f)
# #     except Exception as e:
# #         print(f"❌ Failed to read {fname}: {e}")
# #         continue

# #     portfolio = data.get("portfolio", {})
# #     gac = portfolio.get("by_general_application_categories")

# #     if not gac:
# #         missing += 1
# #         continue

# #     label = gac.get("label", "UNKNOWN").lower()
# #     counter[label] += 1
# #     total += 1

# # # =========================================================
# # # PRINT STATS
# # # =========================================================
# # print("\n📊 General Application Categories Statistics")
# # print("=" * 50)

# # for label, count in counter.most_common():
# #     pct = (count / total) * 100 if total else 0
# #     print(f"{label:30s} : {count:6d}  ({pct:5.2f}%)")

# # print("\n================ SUMMARY =================")
# # print(f"📁 Portfolio files read : {total + missing}")
# # print(f"✔ With category         : {total}")
# # print(f"⚠ Missing category      : {missing}")
# # print(f"🏷 Unique categories     : {len(counter)}")
# import os
# import json
# from collections import Counter, defaultdict

# # =========================================================
# # PATH
# # =========================================================
# PORTFOLIO_DIR = "auto_annotation_pipeline/portfolio_output_6"

# # =========================================================
# # ATTRIBUTE BANKS (REFERENCE FROM PORTFOLIO)
# # =========================================================
# ATTRIBUTE_BANKS = [
#     "by_application",
#     "by_general_application_categories",
#     "by_colour",
#     "by_material",
#     "by_category",
#     "by_grade",
#     "by_cap_material",
#     "by_feature",
#     "by_generic_material_type",
#     "by_damage",
# ]

# # =========================================================
# # STORAGE
# # =========================================================
# stats = {bank: Counter() for bank in ATTRIBUTE_BANKS}
# missing = defaultdict(int)
# total_files = 0

# # =========================================================
# # READ PORTFOLIOS
# # =========================================================
# for fname in os.listdir(PORTFOLIO_DIR):
#     if not fname.endswith(".json"):
#         continue
#     if fname == "portfolio_summary.csv":
#         continue

#     path = os.path.join(PORTFOLIO_DIR, fname)

#     try:
#         with open(path) as f:
#             data = json.load(f)
#     except Exception as e:
#         print(f"❌ Failed to read {fname}: {e}")
#         continue

#     portfolio = data.get("portfolio", {})
#     total_files += 1

#     for bank in ATTRIBUTE_BANKS:
#         entry = portfolio.get(bank)
#         if not entry:
#             missing[bank] += 1
#             continue

#         label = entry.get("label", "UNKNOWN").lower()
#         stats[bank][label] += 1

# # =========================================================
# # PRINT REPORT
# # =========================================================
# print("\n📊 PORTFOLIO ATTRIBUTE STATISTICS")
# print("=" * 70)
# print(f"📁 Total portfolio files : {total_files}")
# print("=" * 70)

# for bank in ATTRIBUTE_BANKS:
#     print(f"\n🔹 {bank}")
#     print("-" * 70)

#     counter = stats[bank]
#     bank_total = sum(counter.values())

#     if bank_total == 0:
#         print("⚠ No data found")
#         continue

#     for label, count in counter.most_common():
#         pct = (count / bank_total) * 100
#         print(f"{label:30s} : {count:6d}  ({pct:5.2f}%)")

#     print("-" * 70)
#     print(f"✔ Present : {bank_total}")
#     print(f"⚠ Missing : {missing[bank]}")
#     print(f"🏷 Unique : {len(counter)}")

# print("\n✅ Statistics complete")
import json
from collections import Counter, defaultdict

# =========================================================
# PATH
# =========================================================
COCO_PATH = "auto_annotation_pipeline/output_v2/coco_with_official_categories.json"

# =========================================================
# OFFICIAL ATTRIBUTE NAMES (AS STORED IN COCO)
# =========================================================
ATTRIBUTES = [
    "Application",
    "General Application Categories",
    "Colour",
    "Material",
    "Category",   # optional, if you stored it as attribute
    "Grade",
    "Cap Material",
    "Feature",
    "Generic Material Type",
    "Damaged",
]

# =========================================================
# LOAD COCO
# =========================================================
with open(COCO_PATH, "r") as f:
    coco = json.load(f)

annotations = coco.get("annotations", [])

# =========================================================
# STORAGE
# =========================================================
stats = {attr: Counter() for attr in ATTRIBUTES}
missing = defaultdict(int)
total_annotations = 0

# =========================================================
# COLLECT STATS
# =========================================================
for ann in annotations:
    total_annotations += 1
    attrs = ann.get("attributes")

    if not attrs:
        for attr in ATTRIBUTES:
            missing[attr] += 1
        continue

    for attr in ATTRIBUTES:
        val = attrs.get(attr)
        if val is None:
            missing[attr] += 1
        else:
            stats[attr][val.lower()] += 1

# =========================================================
# PRINT REPORT
# =========================================================
print("\n📊 COCO ATTRIBUTE STATISTICS")
print("=" * 80)
print(f"🧩 Total annotations : {total_annotations}")
print("=" * 80)

for attr in ATTRIBUTES:
    print(f"\n🔹 {attr}")
    print("-" * 80)

    counter = stats[attr]
    present = sum(counter.values())

    if present == 0:
        print("⚠ No values present")
        continue

    for label, count in counter.most_common():
        pct = (count / present) * 100
        print(f"{label:35s} : {count:6d}  ({pct:5.2f}%)")

    print("-" * 80)
    print(f"✔ Present : {present}")
    print(f"⚠ Missing : {missing[attr]}")
    print(f"🏷 Unique : {len(counter)}")

print("\n✅ COCO statistics complete")
