import os
import sys
import numpy as np
import torch
import faiss
from PIL import Image
from tqdm import tqdm
import pandas as pd
from collections import defaultdict

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
PE_MODEL_NAME = "PE-Core-B16-224"
BATCH_SIZE = 8

ARTIFACT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/artifacts"
OBJECT_DIR = "Umbergaum_2/cropped_by_label/object"
OUTPUT_CSV = "auto_labeled_topk_voting.csv"

TOP_K = 5
SIM_THRESHOLD = 0.75
VOTE_RATIO_THRESHOLD = 0.6   # ≥60% votes

# --------------------------------------------------
# PE BACKBONE
# --------------------------------------------------
class PEBackbone(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.model = pe.CLIP.from_config(
            PE_MODEL_NAME, pretrained=True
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
        features = []

        for i in range(0, len(image_paths), BATCH_SIZE):
            batch = image_paths[i:i + BATCH_SIZE]
            imgs = []

            for p in batch:
                img = Image.open(p).convert("RGB")
                imgs.append(self.backbone.preprocess(img))

            imgs = torch.stack(imgs).to(DEVICE)

            with torch.autocast(device_type="cuda", dtype=torch.float16):
                emb = self.backbone(imgs)

            features.append(emb.cpu().numpy())

        return np.vstack(features).astype("float32")


# --------------------------------------------------
# LOAD STORED REFERENCE INDEX
# --------------------------------------------------
def load_reference_index():
    index = faiss.read_index(
        os.path.join(ARTIFACT_DIR, "faiss_ref.index")
    )

    meta = np.load(
        os.path.join(ARTIFACT_DIR, "ref_metadata.pkl"),
        allow_pickle=True
    ).item()

    return index, meta["paths"], meta["labels"]


# --------------------------------------------------
# TOP-K VOTING SEARCH ENGINE
# --------------------------------------------------
class PEDeepImageSearch:
    def __init__(self):
        self.extractor = PEFeatureExtractor()
        self.index, self.ref_paths, self.ref_labels = load_reference_index()

        print(f"✅ Loaded {len(self.ref_labels)} reference embeddings")

    def search_with_voting(self, query_image_path):
        query_feat = self.extractor.extract([query_image_path])
        scores, indices = self.index.search(query_feat, TOP_K)

        votes = defaultdict(list)
        matched_images = []

        for idx, score in zip(indices[0], scores[0]):
            label = self.ref_labels[idx]
            votes[label].append(score)

            matched_images.append({
                "image": os.path.basename(self.ref_paths[idx]),
                "label": label,
                "score": float(score)
            })

        # Voting
        best_label = None
        best_vote_count = 0
        best_mean_score = 0.0

        for label, label_scores in votes.items():
            vote_count = len(label_scores)
            mean_score = np.mean(label_scores)

            if (
                vote_count > best_vote_count or
                (vote_count == best_vote_count and mean_score > best_mean_score)
            ):
                best_label = label
                best_vote_count = vote_count
                best_mean_score = mean_score

        vote_ratio = best_vote_count / TOP_K

        status = (
            "ASSIGNED"
            if vote_ratio >= VOTE_RATIO_THRESHOLD and best_mean_score >= SIM_THRESHOLD
            else "UNKNOWN"
        )

        return {
            "predicted_label": best_label if status == "ASSIGNED" else None,
            "vote_ratio": vote_ratio,
            "mean_similarity": best_mean_score,
            "status": status,
            "topk_matches": matched_images
        }


# --------------------------------------------------
# AUTO LABEL OBJECT FOLDER
# --------------------------------------------------
def auto_label_object_folder():
    search_engine = PEDeepImageSearch()

    object_images = [
        os.path.join(OBJECT_DIR, f)
        for f in os.listdir(OBJECT_DIR)
        if f.lower().endswith((".jpg", ".png", ".jpeg"))
    ]

    rows = []

    for img_path in tqdm(object_images, desc="Auto-labeling"):
        result = search_engine.search_with_voting(img_path)

        rows.append([
            os.path.basename(img_path),
            result["predicted_label"],
            result["vote_ratio"],
            result["mean_similarity"],
            result["status"],
            result["topk_matches"]
        ])

    df = pd.DataFrame(
        rows,
        columns=[
            "object_image",
            "predicted_label",
            "vote_ratio",
            "mean_similarity",
            "status",
            "topk_matches"
        ]
    )

    df.to_csv(OUTPUT_CSV, index=False)
    print(f"✅ Auto-labeling complete → {OUTPUT_CSV}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":
    auto_label_object_folder()
