import os
import sys
import json
import shutil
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
REFERENCE_ROOT = "/home/wi/Avinash_Works/waste-masknet/waste/data/reference_embeddings/Blue_HD"
QUERY_FOLDER = "/home/wi/Avinash_Works/waste-masknet/waste/data/cropped_by_rules/Color_HD"          # folder of query images
OUTPUT_DIR = "/home/wi/Avinash_Works/waste-masknet/waste/data/portfolio_output_1"

BANKS_TO_LOAD = [
    "by_application",
    "by_general_application_categories",
    "by_colour",
    "by_material",
    "by_category",
    "by_grade",
    "by_cap_material",
    "by_feature",
    "by_generic_material_type",
    "by_damage"
]

SIM_THRESHOLD = 0.45
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# --------------------------------------------------
# OUTPUT STRUCTURE
# --------------------------------------------------
QUERY_IMG_OUT = os.path.join(OUTPUT_DIR, "query_images")
MATCHED_IMG_OUT = os.path.join(OUTPUT_DIR, "matched_images")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(QUERY_IMG_OUT, exist_ok=True)
os.makedirs(MATCHED_IMG_OUT, exist_ok=True)

# --------------------------------------------------
# PE SETUP
# --------------------------------------------------
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# --------------------------------------------------
# EMBEDDING BACKBONE
# --------------------------------------------------
class PEBackbone(torch.nn.Module):
    def __init__(self, model_name="PE-Core-L14-336"):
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
            device_type="cuda",
            dtype=torch.float16,
            enabled=(DEVICE == "cuda")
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
        self.image_root = os.path.join(
            REFERENCE_ROOT, name, "images"
        )

        self.index = faiss.IndexHNSWFlat(
            embeddings.shape[1], 32
        )
        self.index.add(embeddings)

    def match(self, query_embedding):
        scores, indices = self.index.search(
            query_embedding[None, :], 1
        )
        idx = indices[0][0]
        return self.labels[idx], float(scores[0][0])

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

        banks[bank_name] = Bank(
            bank_name, embeddings, labels
        )

        print(
            f"✔ Loaded {bank_name} | "
            f"size={embeddings.shape[0]:,} | "
            f"dim={embeddings.shape[1]}"
        )

    return banks

# --------------------------------------------------
# MATCHING
# --------------------------------------------------
def match_bank(bank_name, bank, query_embedding):
    label, score = bank.match(query_embedding)

    if score <= SIM_THRESHOLD:
        image_path = os.path.join(
            bank.image_root, f"{label}.jpg"
        )
    else:
        image_path = None

    return bank_name, {
        "label": label if score <= SIM_THRESHOLD else "UNKNOWN",
        "similarity": round(score, 3),
        "image_path": image_path
    }

# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":

    banks = load_banks()
    extractor = QueryEmbeddingExtractor()

    query_images = [
        os.path.join(QUERY_FOLDER, f)
        for f in os.listdir(QUERY_FOLDER)
        if f.lower().endswith((".jpg", ".png", ".jpeg"))
    ]

    all_rows = []

    for qpath in tqdm(query_images, desc="Processing queries"):

        # Extract embedding
        query_emb = extractor.extract(qpath)

        # Save query image
        shutil.copy(
            qpath,
            os.path.join(
                QUERY_IMG_OUT,
                os.path.basename(qpath)
            )
        )

        portfolio = {}

        with ThreadPoolExecutor(
            max_workers=len(banks)
        ) as executor:
            futures = [
                executor.submit(
                    match_bank, name, bank, query_emb
                )
                for name, bank in banks.items()
            ]

            for f in futures:
                bank_name, result = f.result()
                portfolio[bank_name] = result

        # Save matched images
        for bank_name, res in portfolio.items():
            if (
                res["image_path"]
                and os.path.exists(res["image_path"])
            ):
                bank_out = os.path.join(
                    MATCHED_IMG_OUT, bank_name
                )
                os.makedirs(bank_out, exist_ok=True)

                dst_name = (
                    os.path.splitext(
                        os.path.basename(qpath)
                    )[0]
                    + "__"
                    + str(res["label"])
                    + ".jpg"
                )

                shutil.copy(
                    res["image_path"],
                    os.path.join(bank_out, dst_name)
                )

        # JSON output
        out_json = {
            "query_image": os.path.basename(qpath),
            "threshold": SIM_THRESHOLD,
            "portfolio": portfolio
        }

        json_path = os.path.join(
            OUTPUT_DIR,
            os.path.splitext(
                os.path.basename(qpath)
            )[0] + ".json"
        )

        with open(json_path, "w") as f:
            json.dump(out_json, f, indent=2)

        # CSV flattening
        row = {"query_image": os.path.basename(qpath)}
        for bank, res in portfolio.items():
            row[f"{bank}_label"] = res["label"]
            row[f"{bank}_similarity"] = res["similarity"]

        all_rows.append(row)

    # CSV summary
    df = pd.DataFrame(all_rows)
    csv_path = os.path.join(
        OUTPUT_DIR, "portfolio_summary.csv"
    )
    df.to_csv(csv_path, index=False)

    print("\n✅ Batch inference completed")
    print(f"📁 Output folder: {OUTPUT_DIR}")
    print(f"📄 CSV summary: {csv_path}")
  