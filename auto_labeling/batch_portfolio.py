import os
import sys
import json
import numpy as np
import torch
import faiss
from PIL import Image
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
REFERENCE_ROOT = "reference_embeddings"
QUERY_FOLDER = "data/cropped_by_label_polygon/object"          # <-- folder of query images
OUTPUT_DIR = "data/portfolio_output_2"        # <-- results saved here

BANKS_TO_LOAD = [
    "by_application",
    "by_general_application_categories",
    "by_colour",
    "by_material",
    "by_category",
    "by_grade",
]

SIM_THRESHOLD = 0.45
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# --------------------------------------------------
# EMBEDDING EXTRACTOR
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
        feat = self.model.encode_image(x)
        feat = feat / feat.norm(dim=-1, keepdim=True)
        return feat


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
# BANK
# --------------------------------------------------
class Bank:
    def __init__(self, name, embeddings, labels):
        self.name = name
        self.labels = labels
        self.index = faiss.IndexHNSWFlat(embeddings.shape[1], 32)
        self.index.add(embeddings)

    def match(self, query_embedding):
        scores, indices = self.index.search(query_embedding[None, :], 1)
        return self.labels[indices[0][0]], float(scores[0][0])


# --------------------------------------------------
# LOAD BANKS
# --------------------------------------------------
def load_banks():
    banks = {}

    for bank_name in BANKS_TO_LOAD:
        bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

        embeddings = np.load(
            os.path.join(bank_dir, "embeddings.npy")
        ).astype("float32")

        labels = np.load(
            os.path.join(bank_dir, "labels.npy"),
            allow_pickle=True
        )

        banks[bank_name] = Bank(bank_name, embeddings, labels)

        print(
            f"✔ Loaded {bank_name} | "
            f"size={embeddings.shape[0]:,} | "
            f"dim={embeddings.shape[1]}"
        )

    return banks


# --------------------------------------------------
# PARALLEL MATCHING
# --------------------------------------------------
def match_bank(bank_name, bank, query_embedding):
    label, score = bank.match(query_embedding)

    return bank_name, {
        "label": label if score <= SIM_THRESHOLD else "UNKNOWN",
        "similarity": round(score, 3)
    }


# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":

    # Load banks
    banks = load_banks()
    extractor = QueryEmbeddingExtractor()

    query_images = [
        os.path.join(QUERY_FOLDER, f)
        for f in os.listdir(QUERY_FOLDER)
        if f.lower().endswith((".jpg", ".png", ".jpeg"))
    ]

    all_rows = []

    for qpath in tqdm(query_images, desc="Processing queries"):
        query_emb = extractor.extract(qpath)

        portfolio = {}

        with ThreadPoolExecutor(max_workers=len(banks)) as executor:
            futures = [
                executor.submit(
                    match_bank, name, bank, query_emb
                )
                for name, bank in banks.items()
            ]

            for f in futures:
                bank_name, result = f.result()
                portfolio[bank_name] = result

        # Save JSON portfolio
        out_json = {
            "query_image": os.path.basename(qpath),
            "threshold": SIM_THRESHOLD,
            "portfolio": portfolio
        }

        json_path = os.path.join(
            OUTPUT_DIR,
            os.path.splitext(os.path.basename(qpath))[0] + ".json"
        )

        with open(json_path, "w") as f:
            json.dump(out_json, f, indent=2)

        # Flatten for CSV
        row = {"query_image": os.path.basename(qpath)}
        for bank, res in portfolio.items():
            row[f"{bank}_label"] = res["label"]
            row[f"{bank}_similarity"] = res["similarity"]

        all_rows.append(row)

    # Save CSV summary
    df = pd.DataFrame(all_rows)
    csv_path = os.path.join(OUTPUT_DIR, "portfolio_summary.csv")
    df.to_csv(csv_path, index=False)

    print("\n✅ Batch inference completed")
    print(f"📁 JSON outputs: {OUTPUT_DIR}")
    print(f"📄 CSV summary: {csv_path}")
