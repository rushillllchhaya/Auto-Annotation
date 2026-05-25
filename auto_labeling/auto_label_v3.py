import os
import sys
import numpy as np
import torch
import faiss
from PIL import Image
from collections import defaultdict

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
PE_MODEL = "PE-Core-B16-224"
BATCH_SIZE = 8

TOP_K = 5
SIM_THRESHOLD = 0.5
VOTE_RATIO_THRESHOLD = 0.6

REFERENCE_DIR = "Umbergaum_2/cropped_by_label"
QUERY_DIR = "Umbergaum_2/object"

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

        return np.vstack(feats).astype("float32")


# --------------------------------------------------
# LOAD REFERENCE IMAGES (REAL-TIME)
# --------------------------------------------------
def load_reference_images():
    paths, labels = [], []

    for label in os.listdir(REFERENCE_DIR):
        label_dir = os.path.join(REFERENCE_DIR, label)
        if not os.path.isdir(label_dir):
            continue

        for f in os.listdir(label_dir):
            if f.lower().endswith((".jpg", ".png", ".jpeg")):
                paths.append(os.path.join(label_dir, f))
                labels.append(label)

    return paths, labels


# --------------------------------------------------
# REAL-TIME IMAGE MATCHER
# --------------------------------------------------
class RealTimeImageMatcher:
    def __init__(self):
        self.extractor = PEFeatureExtractor()

        print("🔹 Loading reference images...")
        self.ref_paths, self.ref_labels = load_reference_images()

        print("🔹 Extracting reference embeddings (real-time)...")
        ref_embeddings = self.extractor.extract(self.ref_paths)

        dim = ref_embeddings.shape[1]
        self.index = faiss.IndexHNSWFlat(dim, 32)
        self.index.add(ref_embeddings)

        print(f"✅ Indexed {len(self.ref_paths)} reference images")

    def match(self, query_image_path):
        query_emb = self.extractor.extract([query_image_path])
        scores, indices = self.index.search(query_emb, TOP_K)

        votes = defaultdict(list)
        matches = []

        for idx, score in zip(indices[0], scores[0]):
            label = self.ref_labels[idx]
            votes[label].append(score)

            matches.append({
                "image": os.path.basename(self.ref_paths[idx]),
                "label": label,
                "score": float(score)
            })

        # Voting
        best_label, best_votes, best_mean = None, 0, 0.0

        for label, vals in votes.items():
            if len(vals) > best_votes or (
                len(vals) == best_votes and np.mean(vals) > best_mean
            ):
                best_label = label
                best_votes = len(vals)
                best_mean = np.mean(vals)

        vote_ratio = best_votes / TOP_K

        status = (
            "ASSIGNED"
            if vote_ratio >= VOTE_RATIO_THRESHOLD and best_mean >= SIM_THRESHOLD
            else "UNKNOWN"
        )

        return {
            "query_image": os.path.basename(query_image_path),
            "predicted_label": best_label if status == "ASSIGNED" else None,
            "vote_ratio": vote_ratio,
            "mean_similarity": best_mean,
            "status": status,
            "topk_matches": matches
        }


# --------------------------------------------------
# MAIN (REAL-TIME LOOP)
# --------------------------------------------------
if __name__ == "__main__":
    matcher = RealTimeImageMatcher()

    query_images = [
        os.path.join(QUERY_DIR, f)
        for f in os.listdir(QUERY_DIR)
        if f.lower().endswith((".jpg", ".png", ".jpeg"))
    ]

    for img in query_images:
        result = matcher.match(img)

        print("\n==============================")
        print("Query:", result["query_image"])
        print("Status:", result["status"])
        print("Predicted Label:", result["predicted_label"])
        print("Vote Ratio:", round(result["vote_ratio"], 2))
        print("Mean Similarity:", round(result["mean_similarity"], 3))

        print("Top-K Matches:")
        for m in result["topk_matches"]:
            print(
                f"  {m['image']} | {m['label']} | {m['score']:.3f}"
            )
