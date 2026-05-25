# import os
# import sys
# import json
# import numpy as np
# import torch
# import faiss
# from PIL import Image

# # --------------------------------------------------
# # CONFIG
# # --------------------------------------------------
# REFERENCE_EMB_DIR = "reference_embeddings"
# QUERY_DIR = "cropped_by_colour_flat"
# OUTPUT_DIR = "version_5.1_output"

# SIM_THRESHOLD = 0.4

# DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # --------------------------------------------------
# # LOAD META.JSON (CRITICAL)
# # --------------------------------------------------
# meta_path = os.path.join(REFERENCE_EMB_DIR, "meta.json")
# if not os.path.exists(meta_path):
#     raise FileNotFoundError("meta.json not found in reference_embeddings")

# with open(meta_path, "r") as f:
#     meta = json.load(f)

# REF_MODEL = meta["model"]
# REF_DIM = meta["embedding_dim"]
# REF_NORMALIZED = meta["normalized"]

# print("🔹 Loaded meta.json")
# print("   Model        :", REF_MODEL)
# print("   Embedding dim:", REF_DIM)
# print("   Normalized   :", REF_NORMALIZED)

# if not REF_NORMALIZED:
#     raise RuntimeError("Reference embeddings are NOT normalized. Cosine similarity unsafe.")

# # --------------------------------------------------
# # PE SETUP (MUST MATCH META)
# # --------------------------------------------------
# sys.path.append('../../../')

# import core.vision_encoder.pe as pe
# import core.vision_encoder.transforms as transforms

# if REF_MODEL != "PE-Core-B16-224":
#     raise RuntimeError(
#         f"Model mismatch: meta.json uses {REF_MODEL}, "
#         f"but script expects PE-Core-B16-224"
#     )

# PE_MODEL = REF_MODEL
# BATCH_SIZE = 8

# # --------------------------------------------------
# # PE BACKBONE (QUERY ONLY)
# # --------------------------------------------------
# class PEBackbone(torch.nn.Module):
#     def __init__(self):
#         super().__init__()
#         self.model = pe.CLIP.from_config(
#             PE_MODEL, pretrained=True
#         ).to(DEVICE).eval()

#         self.preprocess = transforms.get_image_transform(
#             self.model.image_size
#         )

#     @torch.no_grad()
#     def forward(self, x):
#         feats = self.model.encode_image(x)
#         feats = feats / feats.norm(dim=-1, keepdim=True)
#         return feats


# # --------------------------------------------------
# # FEATURE EXTRACTOR
# # --------------------------------------------------
# class PEFeatureExtractor:
#     def __init__(self):
#         self.backbone = PEBackbone()

#     def extract(self, image_paths):
#         feats = []

#         for i in range(0, len(image_paths), BATCH_SIZE):
#             batch = image_paths[i:i + BATCH_SIZE]
#             imgs = []

#             for p in batch:
#                 img = Image.open(p).convert("RGB")
#                 imgs.append(self.backbone.preprocess(img))

#             imgs = torch.stack(imgs).to(DEVICE)

#             with torch.autocast(device_type="cuda", dtype=torch.float16):
#                 emb = self.backbone(imgs)

#             feats.append(emb.cpu().numpy())

#         feats = np.vstack(feats).astype("float32")

#         # 🔐 safety check
#         if feats.shape[1] != REF_DIM:
#             raise RuntimeError(
#                 f"Embedding dim mismatch: query={feats.shape[1]}, ref={REF_DIM}"
#             )

#         return feats


# # --------------------------------------------------
# # LOAD STORED REFERENCE EMBEDDINGS
# # --------------------------------------------------
# print("🔹 Loading reference embeddings...")

# ref_embeddings = np.load(
#     os.path.join(REFERENCE_EMB_DIR, "embeddings.npy")
# ).astype("float32")

# ref_paths = np.load(
#     os.path.join(REFERENCE_EMB_DIR, "paths.npy"),
#     allow_pickle=True
# )

# ref_labels = np.load(
#     os.path.join(REFERENCE_EMB_DIR, "labels.npy"),
#     allow_pickle=True
# )

# if ref_embeddings.shape[1] != REF_DIM:
#     raise RuntimeError("Stored embedding dimension does not match meta.json")

# print(f"✅ Loaded {len(ref_embeddings)} reference embeddings")

# # --------------------------------------------------
# # BUILD FAISS INDEX (COSINE)
# # --------------------------------------------------
# index = faiss.IndexHNSWFlat(REF_DIM, 32)
# index.add(ref_embeddings)

# # --------------------------------------------------
# # MATCH QUERY IMAGES
# # --------------------------------------------------
# extractor = PEFeatureExtractor()

# query_images = [
#     os.path.join(QUERY_DIR, f)
#     for f in os.listdir(QUERY_DIR)
#     if f.lower().endswith((".jpg", ".png", ".jpeg"))
# ]

# if not query_images:
#     raise RuntimeError("No query images found in Blue_opaque")

# for qpath in query_images:
#     q_emb = extractor.extract([qpath])
#     scores, indices = index.search(q_emb, 1)

#     best_idx = indices[0][0]
#     best_score = float(scores[0][0])

#     best_ref_path = ref_paths[best_idx]
#     best_label = ref_labels[best_idx]

#     final_label = best_label if best_score >= SIM_THRESHOLD else "UNKNOWN"

#     # --------------------------------------------------
#     # SAVE MATCHED REFERENCE IMAGE
#     # --------------------------------------------------
#     save_dir = os.path.join(OUTPUT_DIR, final_label)
#     os.makedirs(save_dir, exist_ok=True)

#     qname = os.path.splitext(os.path.basename(qpath))[0]
#     save_name = f"{qname}__{final_label}__{best_score:.3f}.jpg"
#     save_path = os.path.join(save_dir, save_name)

#     Image.open(best_ref_path).save(save_path)

#     # --------------------------------------------------
#     # LOG
#     # --------------------------------------------------
#     print("\n==============================")
#     print("Query Image :", os.path.basename(qpath))
#     print("Predicted   :", final_label)
#     print("Similarity  :", round(best_score, 3))
#     print("Matched Ref :", os.path.basename(best_ref_path))
#     print("Saved To    :", save_path)
import os
import sys
import json
import numpy as np
import torch
import faiss
from PIL import Image

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
REFERENCE_EMB_DIR = "by_material/reference_embeddings"
QUERY_DIR = "data/cropped_by_label_polygon/object"
OUTPUT_DIR = "data/cropped_by_label_poly/cropped_objects_labeled_yolo_3"

SIM_THRESHOLD = 0.40
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# LOAD META.JSON
# --------------------------------------------------
meta_path = os.path.join(REFERENCE_EMB_DIR, "meta.json")
if not os.path.exists(meta_path):
    raise FileNotFoundError("meta.json not found in reference_embeddings")

with open(meta_path, "r") as f:
    meta = json.load(f)

REF_MODEL = meta["model"]
REF_DIM = meta["embedding_dim"]
REF_NORMALIZED = meta["normalized"]

if not REF_NORMALIZED:
    raise RuntimeError("Reference embeddings are not normalized")

print("🔹 Loaded meta.json")
print("   Model:", REF_MODEL)
print("   Dim  :", REF_DIM)

# --------------------------------------------------
# PE SETUP (QUERY ENCODER)
# --------------------------------------------------
sys.path.append('../../../')

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

if REF_MODEL != "PE-Core-L14-336":
    raise RuntimeError(f"Model mismatch: expected {REF_MODEL}")

PE_MODEL = REF_MODEL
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
        feats = []

        for i in range(0, len(image_paths), BATCH_SIZE):
            batch = image_paths[i:i + BATCH_SIZE]
            imgs = []

            for p in batch:
                img = Image.open(p).convert("RGB")
                imgs.append(self.backbone.preprocess(img))

            imgs = torch.stack(imgs).to(DEVICE)

            with torch.autocast(device_type="cuda", dtype=torch.float16):
                emb = self.backbone(imgs)

            feats.append(emb.cpu().numpy())

        feats = np.vstack(feats).astype("float32")

        if feats.shape[1] != REF_DIM:
            raise RuntimeError("Embedding dimension mismatch")

        return feats


# --------------------------------------------------
# LOAD STORED REFERENCE EMBEDDINGS
# --------------------------------------------------
ref_embeddings = np.load(
    os.path.join(REFERENCE_EMB_DIR, "embeddings.npy")
).astype("float32")

ref_paths = np.load(
    os.path.join(REFERENCE_EMB_DIR, "paths.npy"),
    allow_pickle=True
)

ref_labels = np.load(
    os.path.join(REFERENCE_EMB_DIR, "labels.npy"),
    allow_pickle=True
)

# --------------------------------------------------
# BUILD FAISS INDEX
# --------------------------------------------------
index = faiss.IndexHNSWFlat(REF_DIM, 32)
index.add(ref_embeddings)

# --------------------------------------------------
# MATCH & SAVE QUERY IMAGES
# --------------------------------------------------
extractor = PEFeatureExtractor()

query_images = [
    os.path.join(QUERY_DIR, f)
    for f in os.listdir(QUERY_DIR)
    if f.lower().endswith((".jpg", ".png", ".jpeg"))
]

if not query_images:
    raise RuntimeError("No query images found")

for qpath in query_images:
    q_emb = extractor.extract([qpath])
    scores, indices = index.search(q_emb, 1)

    best_idx = indices[0][0]
    best_score = float(scores[0][0])
    best_label = ref_labels[best_idx]

    final_label = best_label if best_score >= SIM_THRESHOLD else "UNKNOWN"

    # --------------------------------------------------
    # SAVE QUERY IMAGE (UPDATED)
    # --------------------------------------------------
    save_dir = os.path.join(OUTPUT_DIR, final_label)
    os.makedirs(save_dir, exist_ok=True)

    qname = os.path.splitext(os.path.basename(qpath))[0]
    save_name = f"{qname}__{final_label}__{best_score:.3f}.jpg"
    save_path = os.path.join(save_dir, save_name)

    Image.open(qpath).convert("RGB").save(save_path, quality=95)


    # Image.open(qpath).save(save_path)

    # --------------------------------------------------
    # LOG
    # --------------------------------------------------
    print("\n==============================")
    print("Query Image :", os.path.basename(qpath))
    print("Predicted   :", final_label)
    print("Similarity  :", round(best_score, 3))
    print("Saved To    :", save_path)
