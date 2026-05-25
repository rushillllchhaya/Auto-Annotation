import os
import sys
import json
import shutil
import numpy as np
import torch
from PIL import Image
from tqdm import tqdm
from collections import defaultdict

# --------------------------------------------------
# PATH SETUP
# --------------------------------------------------
sys.path.append('../../../')

REFERENCE_DIR = "/home/wi/Avinash_Works/waste-masknet/waste/data/cropped_by_rules"
OUTPUT_DIR = "/home/wi/Avinash_Works/waste-masknet/waste/data/reference_embeddings"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# MERGE OPAQUE + TRANSPARENT (COLOURWISE)
# --------------------------------------------------
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

def is_image(fname):
    return os.path.splitext(fname)[1].lower() in IMG_EXTS

def extract_colour(folder_name):
    name = folder_name.lower()
    if name.endswith("_opaque"):
        return folder_name[:-7]
    if name.endswith("_transparent"):
        return folder_name[:-12]
    return None

def merge_colour_folders(root_dir):
    folders = [
        f for f in os.listdir(root_dir)
        if os.path.isdir(os.path.join(root_dir, f))
    ]

    colour_map = defaultdict(list)

    for folder in folders:
        colour = extract_colour(folder)
        if colour:
            colour_map[colour].append(folder)

    for colour, src_folders in colour_map.items():
        dst_dir = os.path.join(root_dir, colour)
        os.makedirs(dst_dir, exist_ok=True)

        for src in src_folders:
            src_path = os.path.join(root_dir, src)

            for fname in os.listdir(src_path):
                if not is_image(fname):
                    continue

                src_file = os.path.join(src_path, fname)
                dst_file = os.path.join(dst_dir, fname)

                # avoid overwrite
                if os.path.exists(dst_file):
                    base, ext = os.path.splitext(fname)
                    i = 1
                    while os.path.exists(dst_file):
                        dst_file = os.path.join(dst_dir, f"{base}_{i}{ext}")
                        i += 1

                shutil.move(src_file, dst_file)

            if not os.listdir(src_path):
                os.rmdir(src_path)

    print("✅ Colour folders merged (opaque + transparent)")

# --------------------------------------------------
# RUN MERGE STEP FIRST
# --------------------------------------------------
merge_colour_folders(REFERENCE_DIR)

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
PE_MODEL = "PE-Core-L14-336"
BATCH_SIZE = 32

# --------------------------------------------------
# PE BACKBONE
# --------------------------------------------------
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
        feats = feats / feats.norm(dim=-1, keepdim=True)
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
# LOAD REFERENCE IMAGES (MERGED FOLDERS)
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

print(f"✅ Found {len(image_paths)} reference images after merge")

# --------------------------------------------------
# EXTRACT EMBEDDINGS
# --------------------------------------------------
extractor = PEFeatureExtractor()

print("🔹 Extracting reference embeddings...")
embeddings = extractor.extract(image_paths)

# --------------------------------------------------
# SAVE OUTPUT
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
