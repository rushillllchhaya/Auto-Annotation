import os
import sys
import numpy as np
import torch
import faiss
from PIL import Image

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

REFERENCE_DIR = "Umbergaum_2/cropped_by_label"
QUERY_DIR = "Umbergaum_2/object"
OUTPUT_DIR = "output_matches"   # 🔥 NEW

os.makedirs(OUTPUT_DIR, exist_ok=True)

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
# LOAD REFERENCE IMAGES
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
# REAL-TIME IMAGE MATCHER (NO VOTING)
# --------------------------------------------------
class RealTimeImageMatcher:
    def __init__(self):
        self.extractor = PEFeatureExtractor()

        print("🔹 Loading reference images...")
        self.ref_paths, self.ref_labels = load_reference_images()

        print("🔹 Extracting reference embeddings...")
        ref_embeddings = self.extractor.extract(self.ref_paths)

        dim = ref_embeddings.shape[1]
        self.index = faiss.IndexHNSWFlat(dim, 32)
        self.index.add(ref_embeddings)

        print(f"✅ Indexed {len(self.ref_paths)} reference images")

    def match(self, query_image_path):
        query_emb = self.extractor.extract([query_image_path])
        scores, indices = self.index.search(query_emb, TOP_K)

        best_idx = indices[0][0]
        best_score = float(scores[0][0])
        best_label = self.ref_labels[best_idx]
        best_ref_image = self.ref_paths[best_idx]

        status = "ASSIGNED" if best_score >= SIM_THRESHOLD else "UNKNOWN"
        final_label = best_label if status == "ASSIGNED" else "UNKNOWN"

        # --------------------------------------------------
        # SAVE MATCHED IMAGE
        # --------------------------------------------------
        save_dir = os.path.join(OUTPUT_DIR, final_label)
        os.makedirs(save_dir, exist_ok=True)

        query_name = os.path.splitext(os.path.basename(query_image_path))[0]
        save_name = f"{query_name}__{final_label.lower()}__{best_score:.3f}.jpg"
        save_path = os.path.join(save_dir, save_name)

        Image.open(best_ref_image).save(save_path)

        return {
            "query_image": os.path.basename(query_image_path),
            "predicted_label": final_label,
            "best_similarity": best_score,
            "matched_reference": os.path.basename(best_ref_image),
            "saved_path": save_path,
            "status": status
        }


# --------------------------------------------------
# MAIN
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
        print("Similarity:", round(result["best_similarity"], 3))
        print("Matched Ref:", result["matched_reference"])
        print("Saved To:", result["saved_path"])
