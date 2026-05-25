import os
import sys
import json
import numpy as np
import torch
from PIL import Image
from tqdm import tqdm

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
PE_MODEL = "PE-Core-B16-224"
BATCH_SIZE = 8

REFERENCE_DIR = "version_5.1_output"
OUTPUT_DIR = "version_5.1_output/reference_embeddings"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# PE BACKBONE
# --------------------------------------------------lder 
class PEBackbone(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.model = pe.CLIP.from_config(
            PE_MODEL, pretrained=True
        ).to(DEVICE).eval()

        self.preprocess = transforms.get_image_transform(
            self.model.image_size
        )

    @torch.no_grad()
    def forward(self, x):
        feats = self.model.encode_image(x)
        feats = feats / feats.norm(dim=-1, keepdim=True)  # cosine-ready
        return feats


# --------------------------------------------------
# FEATURE EXTRACTOR
# --------------------------------------------------
class PEFeatureExtractor:
    def __init__(self):
        self.backbone = PEBackbone()

    def extract(self, image_paths):
        all_feats = []

        for i in range(0, len(image_paths), BATCH_SIZE):
            batch = image_paths[i:i + BATCH_SIZE]
            imgs = []

            for p in batch:
                img = Image.open(p).convert("RGB")
                imgs.append(self.backbone.preprocess(img))

            imgs = torch.stack(imgs).to(DEVICE)

            with torch.autocast(device_type="cuda", dtype=torch.float16):
                emb = self.backbone(imgs)

            all_feats.append(emb.cpu().numpy())

        return np.vstack(all_feats).astype("float32")


# --------------------------------------------------
# LOAD REFERENCE IMAGES
# --------------------------------------------------
image_paths = []
labels = []

for label in os.listdir(REFERENCE_DIR):
    label_dir = os.path.join(REFERENCE_DIR, label)
    if not os.path.isdir(label_dir):
        continue

    for f in os.listdir(label_dir):
        if f.lower().endswith((".jpg", ".png", ".jpeg")):
            image_paths.append(os.path.join(label_dir, f))
            labels.append(label)

print(f"✅ Found {len(image_paths)} reference images")

# --------------------------------------------------
# EXTRACT EMBEDDINGS
# --------------------------------------------------
extractor = PEFeatureExtractor()

print("🔹 Extracting reference embeddings...")
embeddings = extractor.extract(image_paths)

# --------------------------------------------------
# SAVE TO ONE FOLDER
# --------------------------------------------------
np.save(os.path.join(OUTPUT_DIR, "embeddings.npy"), embeddings)
np.save(os.path.join(OUTPUT_DIR, "labels.npy"), np.array(labels))
np.save(os.path.join(OUTPUT_DIR, "paths.npy"), np.array(image_paths))

meta = {
    "model": PE_MODEL,
    "embedding_dim": embeddings.shape[1],
    "num_images": len(image_paths),
    "normalized": True
}

with open(os.path.join(OUTPUT_DIR, "meta.json"), "w") as f:
    json.dump(meta, f, indent=2)

print("✅ Reference embeddings saved successfully")
print(f"📂 Output folder: {OUTPUT_DIR}")
