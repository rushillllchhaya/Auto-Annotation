import os
import sys
import json
import numpy as np
import torch
import faiss
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
REFERENCE_ROOT = "reference_embeddings"
BANKS_TO_LOAD = [
    "by_application",
    "by_general_application_categories",
    "by_colour",
    "by_material",
    "by_category",
    "by_grade",
]

QUERY_IMAGE = "data/cropped_objects/IN-SURAT-EV-01-03-2025-VU0001_20250315_103314__mix_rigids_mask_00001.png"   # path to query image
SIM_THRESHOLD = 0.45
BATCH_SIZE = 8

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')

import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# --------------------------------------------------
# PE EMBEDDING EXTRACTOR
# --------------------------------------------------
class PEBackbone(torch.nn.Module):
    def __init__(self, model_name="PE-Core-B16-224"):
        super().__init__()
        self.model = pe.CLIP.from_config(
            model_name, pretrained=True
        ).to(DEVICE).eval()

        self.preprocess = transforms.get_image_transform(
            self.model.image_size
        )

    @torch.no_grad()
    def forward(self, x):
        feats = self.model.encode_image(x)
        feats = feats / feats.norm(dim=-1, keepdim=True)
        return feats


class QueryEmbeddingExtractor:
    def __init__(self):
        self.backbone = PEBackbone()

    def extract(self, image_path):
        img = Image.open(image_path).convert("RGB")
        img = self.backbone.preprocess(img).unsqueeze(0).to(DEVICE)

        with torch.autocast(
            device_type="cuda", dtype=torch.float16, enabled=(DEVICE == "cuda")
        ):
            emb = self.backbone(img)

        return emb.cpu().numpy()[0].astype("float32")


# --------------------------------------------------
# BANK OBJECT
# --------------------------------------------------
class Bank:
    def __init__(self, name, embeddings, labels):
        self.name = name
        self.embeddings = embeddings
        self.labels = labels
        self.dim = embeddings.shape[1]

        self.index = faiss.IndexHNSWFlat(self.dim, 32)
        self.index.add(self.embeddings)

    def match(self, query_embedding):
        scores, indices = self.index.search(
            query_embedding[None, :], 1
        )
        score = float(scores[0][0])
        label = self.labels[indices[0][0]]
        return label, score


# --------------------------------------------------
# LOAD SELECTED BANKS
# --------------------------------------------------
def load_banks():
    banks = {}

    for bank_name in BANKS_TO_LOAD:
        bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

        emb = np.load(
            os.path.join(bank_dir, "embeddings.npy")
        ).astype("float32")

        labels = np.load(
            os.path.join(bank_dir, "labels.npy"),
            allow_pickle=True
        )

        banks[bank_name] = Bank(bank_name, emb, labels)

        print(
            f"✔ Loaded bank {bank_name} "
            f"| size={emb.shape[0]:,} "
            f"| dim={emb.shape[1]}"
        )

    return banks


# --------------------------------------------------
# PARALLEL MATCHING
# --------------------------------------------------
def match_bank(bank_name, bank, query_embedding):
    label, score = bank.match(query_embedding)

    if score >= SIM_THRESHOLD:
        return bank_name, {
            "label": label,
            "similarity": round(score, 3)
        }
    else:
        return bank_name, {
            "label": "UNKNOWN",
            "similarity": round(score, 3)
        }


# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":

    # Load banks
    banks = load_banks()

    # Extract query embedding (customer)
    extractor = QueryEmbeddingExtractor()
    query_embedding = extractor.extract(QUERY_IMAGE)

    # Parallel matching
    portfolio = {}

    with ThreadPoolExecutor(max_workers=len(banks)) as executor:
        futures = [
            executor.submit(
                match_bank, name, bank, query_embedding
            )
            for name, bank in banks.items()
        ]

        for f in futures:
            bank_name, result = f.result()
            portfolio[bank_name] = result

    # Final output
    output = {
        "query_image": os.path.basename(QUERY_IMAGE),
        "threshold": SIM_THRESHOLD,
        "portfolio": portfolio
    }

    print("\n================ PORTFOLIO ================\n")
    print(json.dumps(output, indent=2))
    print("\n===========================================\n")