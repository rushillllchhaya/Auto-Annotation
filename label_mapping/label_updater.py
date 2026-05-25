# # import os
# # import cv2
# # import numpy as np
# # import pandas as pd

# # # ================================
# # # PATHS
# # # ================================
# # csv_path = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1/portfolio_summary.csv"
# # label_dir = "/media/wi/ssd_hub/Avinash_work/original"
# # image_dir = "/media/wi/ssd_hub/Avinash_work/original"
# # vis_dir = "/media/wi/ssd_hub/Avinash_work/label_visualization"

# # os.makedirs(vis_dir, exist_ok=True)

# # # ================================
# # # CLASS MAP
# # # ================================
# # class_map = {
#     # "Blue_HD": 0,
# #     "Red_HD": 1,
# #     "White_HD": 2,
# #     "Color_HD": 3,
# #     "Unknown": 4,
# #     "Film": 5,
# #     "Oil Pouch": 6,
# #     "Milk Packaging": 7,
# #     "HMLD": 8,
# #     "Clear_PP": 9,
# #     "White_PP": 10,
# #     "Black_PP": 11,
# #     "Color_PP": 12,
# #     "Red_PP": 13,
# #     "HIPS": 14,
# #     "MLP": 15,
# #     "Newspaper": 16,
# #     "Cardboard": 17,
# #     "Paper": 18,
# #     "Greyboard": 19,
# #     "Aluminium_Cans": 20,
# #     "Aluminium_Foil": 21,
# #     "Steel": 22,
# #     "PET": 23,
# #     "Glass_PP": 24,
# # }

# # # ================================
# # # HELPER FUNCTION
# # # ================================
# # def get_class_name(color, material):
# #     color = str(color).lower()
# #     material = str(material).lower()

# #     # PET always PET
# #     if material == "pet":
# #         return "PET"

# #     # HDPE mapping
# #     if material == "hdpe":
# #         if "blue" in color:
# #             return "Blue_HD"
# #         elif "red" in color:
# #             return "Red_HD"
# #         elif "white" in color:
# #             return "White_HD"
# #         else:
# #             return "Color_HD"

# #     # PP mapping
# #     if material == "pp":
# #         if "clear" in color:
# #             return "Clear_PP"
# #         elif "white" in color:
# #             return "White_PP"
# #         elif "black" in color:
# #             return "Black_PP"
# #         elif "red" in color:
# #             return "Red_PP"
# #         else:
# #             return "Color_PP"

# #     return "Unknown"


# # # ================================
# # # LOAD CSV
# # # ================================
# # df = pd.read_csv(csv_path, sep="\t", header=None)

# # # Build filename → class mapping
# # file_to_class = {}

# # for _, row in df.iterrows():
# #     filename = row[0]

# #     color = row[4]     # color column
# #     material = row[6]  # material column

# #     class_name = get_class_name(color, material)
# #     class_id = class_map[class_name]

# #     base = os.path.splitext(filename)[0]
# #     file_to_class[base] = class_id


# # # ================================
# # # UPDATE LABELS
# # # ================================
# # for file in os.listdir(label_dir):
# #     if not file.endswith(".txt"):
# #         continue

# #     base = os.path.splitext(file)[0]
# #     label_path = os.path.join(label_dir, file)

# #     if base not in file_to_class:
# #         continue

# #     new_class = file_to_class[base]

# #     with open(label_path, "r") as f:
# #         lines = f.readlines()

# #     updated_lines = []
# #     for line in lines:
# #         parts = line.strip().split()
# #         if len(parts) < 7:
# #             continue

# #         coords = parts[1:]
# #         new_line = f"{new_class} " + " ".join(coords)
# #         updated_lines.append(new_line)

# #     with open(label_path, "w") as f:
# #         f.write("\n".join(updated_lines))

# # print("Labels updated successfully.")


# # # ================================
# # # VISUALIZATION
# # # ================================
# # for file in os.listdir(image_dir):
# #     if not file.lower().endswith((".jpg", ".png", ".jpeg")):
# #         continue

# #     base = os.path.splitext(file)[0]
# #     label_path = os.path.join(label_dir, base + ".txt")
# #     img_path = os.path.join(image_dir, file)

# #     if not os.path.exists(label_path):
# #         continue

# #     img = cv2.imread(img_path)
# #     h, w = img.shape[:2]

# #     with open(label_path, "r") as f:
# #         lines = f.readlines()

# #     for line in lines:
# #         parts = line.strip().split()
# #         class_id = int(parts[0])
# #         coords = list(map(float, parts[1:]))

# #         pts = []
# #         for i in range(0, len(coords), 2):
# #             x = int(coords[i] * w)
# #             y = int(coords[i+1] * h)
# #             pts.append([x, y])

# #         pts = np.array(pts, np.int32)
# #         cv2.polylines(img, [pts], True, (0, 255, 0), 2)

# #         cv2.putText(img, str(class_id), pts[0],
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

# #     cv2.imwrite(os.path.join(vis_dir, file), img)

# # print("Visualization saved to:", vis_dir)






# import os
# import cv2
# import numpy as np
# import pandas as pd

# # ================================
# # PATHS
# # ================================
# csv_path = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1/portfolio_summary.csv"

# original_dir = "/media/wi/ssd_hub/Avinash_work/original"
# updated_label_dir = "/media/wi/ssd_hub/Avinash_work/updated_labels"
# vis_dir = "/media/wi/ssd_hub/Avinash_work/label_visualization"

# os.makedirs(updated_label_dir, exist_ok=True)
# os.makedirs(vis_dir, exist_ok=True)

# # ================================
# # CLASS MAP
# # ================================
# class_map = {
#     "Blue_HD": 0,
#     "Red_HD": 1,
#     "White_HD": 2,
#     "Color_HD": 3,
#     "Unknown": 4,
#     "Film": 5,
#     "Oil Pouch": 6,
#     "Milk Packaging": 7,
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
#     "Glass_PP": 24,
# }

# # ================================
# # CLASS LOGIC
# # ================================
# def get_class_name(color, material):
#     color = str(color).lower()
#     material = str(material).lower()

#     if material == "pet":
#         return "PET"

#     if material == "hdpe":
#         if "blue" in color:
#             return "Blue_HD"
#         elif "red" in color:
#             return "Red_HD"
#         elif "white" in color:
#             return "White_HD"
#         else:
#             return "Color_HD"

#     if material == "pp":
#         if "clear" in color:
#             return "Clear_PP"
#         elif "white" in color:
#             return "White_PP"
#         elif "black" in color:
#             return "Black_PP"
#         elif "red" in color:
#             return "Red_PP"
#         else:
#             return "Color_PP"

#     return "Unknown"


# # ================================
# # LOAD CSV
# # ================================
# print("Loading CSV...")
# df = pd.read_csv(
#     csv_path,
#     sep=r"\s+",
#     engine="python",
#     header=None
# )

# file_to_class = {}

# for _, row in df.iterrows():
#     if len(row) < 8:
#         continue

#     filename = row.iloc[0]
#     color = row.iloc[5]
#     material = row.iloc[7]

#     class_name = get_class_name(color, material)
#     class_id = class_map[class_name]

#     base = os.path.splitext(filename)[0]
#     file_to_class[base] = class_id

# print(f"CSV mapping created for {len(file_to_class)} files.")


# # ================================
# # UPDATE LABELS (SAVE TO NEW FOLDER)
# # ================================
# print("Updating labels into new folder...")

# for file in os.listdir(original_dir):
#     if not file.endswith(".txt"):
#         continue

#     base = os.path.splitext(file)[0]
#     old_label_path = os.path.join(original_dir, file)
#     new_label_path = os.path.join(updated_label_dir, file)

#     if base not in file_to_class:
#         # copy original label if no mapping
#         with open(old_label_path, "r") as f:
#             content = f.read()
#         with open(new_label_path, "w") as f:
#             f.write(content)
#         continue

#     new_class = file_to_class[base]

#     with open(old_label_path, "r") as f:
#         lines = f.readlines()

#     updated_lines = []
#     for line in lines:
#         parts = line.strip().split()
#         if len(parts) < 7:
#             continue

#         coords = parts[1:]
#         new_line = f"{new_class} " + " ".join(coords)
#         updated_lines.append(new_line)

#     with open(new_label_path, "w") as f:
#         f.write("\n".join(updated_lines))

# print("Updated labels saved to:", updated_label_dir)


# # ================================
# # VISUALIZATION (USING UPDATED LABELS)
# # ================================
# print("Generating visualizations...")

# for file in os.listdir(original_dir):
#     if not file.lower().endswith((".jpg", ".png", ".jpeg")):
#         continue

#     base = os.path.splitext(file)[0]
#     label_path = os.path.join(updated_label_dir, base + ".txt")
#     img_path = os.path.join(original_dir, file)

#     if not os.path.exists(label_path):
#         continue

#     img = cv2.imread(img_path)
#     if img is None:
#         continue

#     h, w = img.shape[:2]

#     with open(label_path, "r") as f:
#         lines = f.readlines()

#     for line in lines:
#         parts = line.strip().split()
#         class_id = int(parts[0])
#         coords = list(map(float, parts[1:]))

#         pts = []
#         for i in range(0, len(coords), 2):
#             x = int(coords[i] * w)
#             y = int(coords[i+1] * h)
#             pts.append([x, y])

#         pts = np.array(pts, np.int32)
#         cv2.polylines(img, [pts], True, (0, 255, 0), 2)

#         cv2.putText(
#             img,
#             str(class_id),
#             tuple(pts[0]),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.7,
#             (0, 0, 255),
#             2
#         )

#     cv2.imwrite(os.path.join(vis_dir, file), img)

# print("Visualization saved to:", vis_dir)
# print("Done.")



import os
import cv2
import numpy as np
import pandas as pd

# ================================
# PATHS
# ================================
csv_path = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1/portfolio_summary.csv"

original_dir = "/media/wi/ssd_hub/Avinash_work/original"
updated_label_dir = "/media/wi/ssd_hub/Avinash_work/updated_labels"
vis_dir = "/media/wi/ssd_hub/Avinash_work/label_visualization"

os.makedirs(updated_label_dir, exist_ok=True)
os.makedirs(vis_dir, exist_ok=True)

# ================================
# CLASS MAP
# ================================
class_map = {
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
    "Glass_PP": 24,
}

# ================================
# CLASS LOGIC
# ================================
def get_class_name(color, material):
    color = str(color).lower()
    material = str(material).lower()

    # PET always PET
    if material == "pet":
        return "PET"

    # HDPE
    if material == "hdpe":
        if "blue" in color:
            return "Blue_HD"
        elif "red" in color:
            return "Red_HD"
        elif "white" in color:
            return "White_HD"
        else:
            return "Color_HD"

    # PP
    if material == "pp":
        if "clear" in color:
            return "Clear_PP"
        elif "white" in color:
            return "White_PP"
        elif "black" in color:
            return "Black_PP"
        elif "red" in color:
            return "Red_PP"
        else:
            return "Color_PP"

    return "Unknown"


# ================================
# LOAD CSV
# ================================
print("Loading CSV...")

df = pd.read_csv(csv_path)

file_to_class = {}

for _, row in df.iterrows():
    filename = row["query_image"]
    color = row["by_colour_label"]
    material = row["by_material_label"]

    class_name = get_class_name(color, material)
    class_id = class_map[class_name]

    base = os.path.splitext(filename)[0]
    file_to_class[base] = class_id

print(f"CSV mapping created for {len(file_to_class)} files.")


# ================================
# UPDATE LABELS
# ================================
print("Updating labels into new folder...")

for file in os.listdir(original_dir):
    if not file.endswith(".txt"):
        continue

    base = os.path.splitext(file)[0]
    old_label_path = os.path.join(original_dir, file)
    new_label_path = os.path.join(updated_label_dir, file)

    if base not in file_to_class:
        # copy original label
        with open(old_label_path, "r") as f:
            content = f.read()
        with open(new_label_path, "w") as f:
            f.write(content)
        continue

    new_class = file_to_class[base]

    with open(old_label_path, "r") as f:
        lines = f.readlines()

    updated_lines = []
    for line in lines:
        parts = line.strip().split()
        if len(parts) < 7:
            continue

        coords = parts[1:]
        new_line = f"{new_class} " + " ".join(coords)
        updated_lines.append(new_line)

    with open(new_label_path, "w") as f:
        f.write("\n".join(updated_lines))

print("Updated labels saved to:", updated_label_dir)


# ================================
# VISUALIZATION
# ================================
print("Generating visualizations...")

for file in os.listdir(original_dir):
    if not file.lower().endswith((".jpg", ".png", ".jpeg")):
        continue

    base = os.path.splitext(file)[0]
    label_path = os.path.join(updated_label_dir, base + ".txt")
    img_path = os.path.join(original_dir, file)

    if not os.path.exists(label_path):
        continue

    img = cv2.imread(img_path)
    if img is None:
        continue

    h, w = img.shape[:2]

    with open(label_path, "r") as f:
        lines = f.readlines()

    for line in lines:
        parts = line.strip().split()
        class_id = int(parts[0])
        coords = list(map(float, parts[1:]))

        pts = []
        for i in range(0, len(coords), 2):
            x = int(coords[i] * w)
            y = int(coords[i+1] * h)
            pts.append([x, y])

        pts = np.array(pts, np.int32)
        cv2.polylines(img, [pts], True, (0, 255, 0), 2)

        cv2.putText(img, str(class_id), tuple(pts[0]),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    cv2.imwrite(os.path.join(vis_dir, file), img)

print("Visualization saved to:", vis_dir)
print("Done.")
