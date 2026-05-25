# import os
# import numpy as np
# import faiss
# import pickle

# REFERENCE_DIR = "Umbergaum_2/cropped_by_label"
# EXCLUDE_CLASS = "object"
# EMB_SAVE_PATH = "reference_embeddings.pkl"
# INDEX_SAVE_PATH = "faiss.index"

# image_paths = []
# image_labels = []

# for label in os.listdir(REFERENCE_DIR):
#     if label == EXCLUDE_CLASS:
#         continue

#     label_dir = os.path.join(REFERENCE_DIR, label)
#     if not os.path.isdir(label_dir):
#         continue

#     for f in os.listdir(label_dir):
#         if f.lower().endswith((".jpg", ".png", ".jpeg")):
#             image_paths.append(os.path.join(label_dir, f))
#             image_labels.append(label)

# print(f"✅ Total reference images: {len(image_paths)}")
import os
import pickle
import numpy as np
import faiss
import torch
from PIL import Image
from tqdm import tqdm

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# ================= CONFIG =================
DATA_DIR = "Umbergaum_2/cropped_by_label"
EXCLUDE_CLASS = "object"
ARTIFACT_DIR = "artifacts"

PE_MODEL = "PE-Core-B16-224"
BATCH_SIZE = 8
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
# =========================================

os.makedirs(ARTIFACT_DIR, exist_ok=True)

# ================= PE EXTRACTOR =================
class PEExtractor:
    def __init__(self):
        self.model = pe.CLIP.from_config(
            PE_MODEL, pretrained=True
        ).to(DEVICE).eval()

        self.preprocess = transforms.get_image_transform(
            self.model.image_size
        )

    @torch.no_grad()
    def extract(self, paths):
        feats = []

        for i in range(0, len(paths), BATCH_SIZE):
            batch = paths[i:i + BATCH_SIZE]
            imgs = []

            for p in batch:
                img = Image.open(p).convert("RGB")
                imgs.append(self.preprocess(img))

            imgs = torch.stack(imgs).to(DEVICE)

            with torch.autocast(device_type="cuda", dtype=torch.float16):
                emb = self.model.encode_image(imgs)

            emb = emb / emb.norm(dim=-1, keepdim=True)
            feats.append(emb.cpu().numpy())

        return np.vstack(feats).astype("float32")

# ================= LOAD REFERENCE IMAGES =================
ref_paths = []
ref_labels = []

for label in os.listdir(DATA_DIR):
    if label == EXCLUDE_CLASS:
        continue

    label_dir = os.path.join(DATA_DIR, label)
    if not os.path.isdir(label_dir):
        continue

    for f in os.listdir(label_dir):
        if f.lower().endswith((".jpg", ".png", ".jpeg")):
            ref_paths.append(os.path.join(label_dir, f))
            ref_labels.append(label)

print(f"✅ Reference images: {len(ref_paths)}")

# ================= EXTRACT & INDEX =================
extractor = PEExtractor()

print("🔹 Extracting embeddings...")
embeddings = extractor.extract(ref_paths)

dim = embeddings.shape[1]
index = faiss.IndexHNSWFlat(dim, 32)
index.add(embeddings)

# ================= SAVE =================
faiss.write_index(index, os.path.join(ARTIFACT_DIR, "faiss_ref.index"))

with open(os.path.join(ARTIFACT_DIR, "ref_metadata.pkl"), "wb") as f:
    pickle.dump(
        {
            "paths": ref_paths,
            "labels": ref_labels
        },
        f
    )

print("✅ Reference embeddings saved successfully")
