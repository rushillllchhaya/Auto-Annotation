import os
import pickle
import numpy as np
import pandas as pd
import faiss
import torch
from PIL import Image
from tqdm import tqdm

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# =====================================================
# CONFIG
# =====================================================
ARTIFACT_DIR = "artifacts"
OBJECT_DIR = "Umbergaum_2/cropped_by_label/object"
OUTPUT_CSV = "auto_labeled_objects.csv"

PE_MODEL = "PE-Core-B16-224"
BATCH_SIZE = 8
THRESHOLD = 0.75
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# =====================================================
# LOAD STORED REFERENCE INDEX + METADATA
# =====================================================
index = faiss.read_index(
    os.path.join(ARTIFACT_DIR, "faiss_ref.index")
)

with open(os.path.join(ARTIFACT_DIR, "ref_metadata.pkl"), "rb") as f:
    meta = pickle.load(f)

ref_labels = meta["labels"]

print(f"✅ Loaded FAISS index with {len(ref_labels)} reference embeddings")

# =====================================================
# PE QUERY FEATURE EXTRACTOR
# =====================================================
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

# =====================================================
# LOAD OBJECT (QUERY) IMAGES
# =====================================================
query_images = [
    os.path.join(OBJECT_DIR, f)
    for f in os.listdir(OBJECT_DIR)
    if f.lower().endswith((".jpg", ".png", ".jpeg"))
]

print(f"🔹 Object images found: {len(query_images)}")

# =====================================================
# AUTO LABEL ASSIGNMENT
# =====================================================
extractor = PEExtractor()

print("🔹 Extracting object embeddings...")
query_embeddings = extractor.extract(query_images)

print("🔹 Performing similarity search...")
D, I = index.search(query_embeddings, 1)

rows = []

for i, img_path in enumerate(query_images):
    best_idx = I[i][0]
    score = float(D[i][0])
    predicted_label = ref_labels[best_idx]

    status = "ASSIGNED" if score >= THRESHOLD else "UNKNOWN"

    rows.append([
        os.path.basename(img_path),
        predicted_label if status == "ASSIGNED" else None,
        score,
        status
    ])

# =====================================================
# SAVE RESULTS
# =====================================================
df = pd.DataFrame(
    rows,
    columns=[
        "object_image",
        "predicted_label",
        "similarity_score",
        "status"
    ]
)

df.to_csv(OUTPUT_CSV, index=False)
print(f"✅ Auto-labeling completed → {OUTPUT_CSV}")
