# # import os
# # import sys
# # import subprocess
# # from datumaro.components.dataset import Dataset

# # # =========================
# # # CONFIG
# # # =========================
# # DATASET_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2"

# # IMAGES_DIR = os.path.join(DATASET_DIR, "images")
# # ANNOTATIONS_DIR = os.path.join(DATASET_DIR, "annotations")
# # COCO_JSON = os.path.join(ANNOTATIONS_DIR, "coco.json")

# # DATUMARO_OUT = DATASET_DIR + "_datumaro"
# # CVAT_MANIFEST = os.path.join(DATASET_DIR, "manifest.json")

# # # =========================
# # def die(msg):
# #     print(f"❌ {msg}")
# #     sys.exit(1)

# # # =========================
# # def main():
# #     print("✅ Phase-2 pipeline started")
# #     print(f"📂 Dataset dir : {DATASET_DIR}")
# #     print(f"🖼 Images dir  : {IMAGES_DIR}")
# #     print(f"📄 COCO file  : {COCO_JSON}")

# #     if not os.path.isdir(IMAGES_DIR):
# #         die("images/ folder not found (required by COCO format)")

# #     if not os.path.isfile(COCO_JSON):
# #         die("coco.json not found in annotations/")

# #     # -------------------------
# #     # COCO → Datumaro
# #     # -------------------------
# #     if not os.path.exists(DATUMARO_OUT):
# #         print("\n🔹 Importing COCO dataset via Datumaro API...")

# #         dataset = Dataset.import_from(
# #             DATASET_DIR,
# #             format="coco"
# #         )

# #         print(f"   ✔ Images loaded: {len(dataset)}")

# #         print("🔹 Exporting dataset to Datumaro format...")
# #         dataset.export(
# #             DATUMARO_OUT,
# #             format="datumaro",
# #             save_images=True
# #         )

# #         print(f"✅ Datumaro dataset created at: {DATUMARO_OUT}")
# #     else:
# #         print(f"⚠ Datumaro output already exists, skipping")

# #     # -------------------------
# #     # CVAT Manifest
# #     # -------------------------
# #     print("\n🔹 Generating CVAT manifest...")

# #     subprocess.run(
# #         [
# #             "cvat-manifest-builder",
# #             "--input_data_path", DATASET_DIR,
# #             "--output_manifest_file", CVAT_MANIFEST
# #         ],
# #         check=True
# #     )

# #     print("\n✅ Phase-2 completed successfully")
# #     print(f"📦 Datumaro dataset : {DATUMARO_OUT}")
# #     print(f"🧾 CVAT manifest   : {CVAT_MANIFEST}")

# # # =========================
# # if __name__ == "__main__":
# #     main()
# import os
# import sys
# import subprocess
# from datumaro.components.dataset import Dataset

# # =========================
# # CONFIG
# # =========================
# DATASET_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2"

# ANNOTATIONS_DIR = os.path.join(DATASET_DIR, "annotations")
# COCO_JSON = os.path.join(ANNOTATIONS_DIR, "coco.json")

# # images are in dataset root (your case)
# IMAGES_DIR = DATASET_DIR

# DATUMARO_OUT = DATASET_DIR + "_datumaro"
# CVAT_MANIFEST = os.path.join(DATASET_DIR, "manifest.json")

# # =========================
# def die(msg):
#     print(f"❌ {msg}")
#     sys.exit(1)

# # =========================
# def main():
#     print("✅ Phase-2 pipeline started")
#     print(f"📂 Dataset dir : {DATASET_DIR}")
#     print(f"🖼 Images dir  : {IMAGES_DIR}")
#     print(f"📄 COCO file  : {COCO_JSON}")

#     if not os.path.isfile(COCO_JSON):
#         die("coco.json not found")

#     # -------------------------
#     # COCO → Datumaro
#     # -------------------------
#     if not os.path.exists(DATUMARO_OUT):
#         print("\n🔹 Importing COCO dataset via Datumaro API (explicit paths)...")

#         dataset = Dataset.import_from(
#             ANNOTATIONS_DIR,
#             format="coco",
#             ann_file="coco.json",
#             images_dir=IMAGES_DIR
#         )

#         print(f"   ✔ Images loaded: {len(dataset)}")

#         print("🔹 Exporting dataset to Datumaro format...")
#         dataset.export(
#             DATUMARO_OUT,
#             format="datumaro",
#             save_images=True
#         )

#         print(f"✅ Datumaro dataset created at: {DATUMARO_OUT}")
#     else:
#         print("⚠ Datumaro output already exists, skipping")

#     # -------------------------
#     # CVAT Manifest
#     # -------------------------
#     print("\n🔹 Generating CVAT manifest...")

#     subprocess.run(
#         [
#             "cvat-manifest-builder",
#             "--input_data_path", DATASET_DIR,
#             "--output_manifest_file", CVAT_MANIFEST
#         ],
#         check=True
#     )

#     print("\n✅ Phase-2 completed successfully")
#     print(f"📦 Datumaro dataset : {DATUMARO_OUT}")
#     print(f"🧾 CVAT manifest   : {CVAT_MANIFEST}")

# # =========================
# if __name__ == "__main__":
#     main()
import os
import sys
import shutil
import subprocess
from datumaro.components.dataset import Dataset

# =========================
# CONFIG
# =========================
DATASET_DIR = "/home/wi/Avinash_Works/Auto_Annotation/Umbergaum_2"

ANNOT_DIR = os.path.join(DATASET_DIR, "annotations")
IMAGES_DIR = os.path.join(DATASET_DIR, "images")

COCO_SRC = os.path.join(ANNOT_DIR, "coco.json")
COCO_DST = os.path.join(ANNOT_DIR, "instances.json")

DATUMARO_OUT = DATASET_DIR + "_datumaro"
CVAT_MANIFEST = os.path.join(DATASET_DIR, "manifest.json")

# =========================
def die(msg):
    print(f"❌ {msg}")
    sys.exit(1)

# =========================
def normalize_coco_layout():
    print("🔧 Normalizing dataset to canonical COCO layout...")

    if not os.path.isfile(COCO_SRC):
        die("coco.json not found in annotations/")

    # ---- ensure images/ exists
    if not os.path.isdir(IMAGES_DIR):
        os.makedirs(IMAGES_DIR, exist_ok=True)

        moved = 0
        for f in os.listdir(DATASET_DIR):
            if f.lower().endswith((".jpg", ".jpeg", ".png")):
                shutil.move(
                    os.path.join(DATASET_DIR, f),
                    os.path.join(IMAGES_DIR, f)
                )
                moved += 1

        print(f"   ✔ Moved {moved} images into images/")

    # ---- rename coco.json → instances.json
    if not os.path.isfile(COCO_DST):
        shutil.copy(COCO_SRC, COCO_DST)
        print("   ✔ Renamed coco.json → instances.json (copy)")

# =========================
def main():
    print("✅ Phase-2 pipeline started")
    print(f"📂 Dataset dir : {DATASET_DIR}")

    if not os.path.isdir(DATASET_DIR):
        die("Dataset directory not found")

    if not os.path.isdir(ANNOT_DIR):
        die("annotations/ folder missing")

    # ---------- STEP 0: Normalize layout ----------
    normalize_coco_layout()

    # ---------- STEP 1: COCO → Datumaro ----------
    if not os.path.exists(DATUMARO_OUT):
        print("\n🔹 Importing COCO dataset via Datumaro API...")

        dataset = Dataset.import_from(
            DATASET_DIR,
            format="coco"
        )

        print(f"   ✔ Images loaded: {len(dataset)}")

        print("🔹 Exporting to Datumaro format...")
        dataset.export(
            DATUMARO_OUT,
            format="datumaro",
            save_images=True
        )

        print(f"✅ Datumaro dataset created at: {DATUMARO_OUT}")
    else:
        print("⚠ Datumaro output already exists, skipping")

    # ---------- STEP 2: CVAT Manifest ----------
    print("\n🔹 Generating CVAT manifest...")

    subprocess.run(
        [
            "cvat-manifest-builder",
            "--input_data_path", DATASET_DIR,
            "--output_manifest_file", CVAT_MANIFEST
        ],
        check=True
    )

    print("\n✅ Phase-2 completed successfully")
    print(f"📦 Datumaro dataset : {DATUMARO_OUT}")
    print(f"🧾 CVAT manifest   : {CVAT_MANIFEST}")

# =========================
if __name__ == "__main__":
    main()
