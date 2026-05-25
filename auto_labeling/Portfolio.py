import os
import sys
import json
import shutil
import numpy as np
import torch
import faiss
from PIL import Image
from tqdm import tqdm
import pandas as pd

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
BANK_DIR = "/home/wi/Avinash_Works/waste-masknet/banks/waste"
QUERY_FOLDER = "/media/wi/ssd_hub/Avinash_work/output_v6/cropped_by_label_polygon/yolo_object"          # folder of query images
OUTPUT_DIR = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1"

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
# SINGLE BANK
# --------------------------------------------------
class Bank:
    def __init__(self, embeddings, labels, paths):
        self.labels = labels
        self.paths = paths

        self.index = faiss.IndexHNSWFlat(
            embeddings.shape[1], 32
        )
        self.index.add(embeddings)

    def match(self, query_embedding):
        scores, indices = self.index.search(
            query_embedding[None, :], 1
        )
        idx = indices[0][0]
        return (
            self.labels[idx],
            self.paths[idx],
            float(scores[0][0])
        )

# --------------------------------------------------
# LOAD BANK
# --------------------------------------------------
def load_bank():
    embeddings = np.load(
        os.path.join(BANK_DIR, "embeddings.npy")
    ).astype("float32")

    labels = np.load(
        os.path.join(BANK_DIR, "labels.npy"),
        allow_pickle=True
    )

    paths = np.load(
        os.path.join(BANK_DIR, "paths.npy"),
        allow_pickle=True
    )

    print(
        f"✔ Loaded bank | size={embeddings.shape[0]:,} | dim={embeddings.shape[1]}"
    )

    return Bank(embeddings, labels, paths)

# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":

    bank = load_bank()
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

        label, ref_path, score = bank.match(query_emb)

        if score > SIM_THRESHOLD:
            label = "UNKNOWN"
            ref_path = None

        # Save matched image
        if ref_path and os.path.exists(ref_path):
            dst_name = (
                os.path.splitext(os.path.basename(qpath))[0]
                + "__"
                + str(label)
                + ".jpg"
            )

            shutil.copy(
                ref_path,
                os.path.join(MATCHED_IMG_OUT, dst_name)
            )

        # JSON output
        out_json = {
            "query_image": os.path.basename(qpath),
            "threshold": SIM_THRESHOLD,
            "label": label,
            "similarity": round(score, 3),
            "reference_image": ref_path
        }

        json_path = os.path.join(
            OUTPUT_DIR,
            os.path.splitext(
                os.path.basename(qpath)
            )[0] + ".json"
        )

        with open(json_path, "w") as f:
            json.dump(out_json, f, indent=2)

        # CSV row
        row = {
            "query_image": os.path.basename(qpath),
            "label": label,
            "similarity": round(score, 3)
        }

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
