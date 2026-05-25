# # import os
# # import sys
# # import json
# # import numpy as np
# # import torch
# # import faiss
# # from PIL import Image
# # from tqdm import tqdm

# # # --------------------------------------------------
# # # CONFIG
# # # --------------------------------------------------
# # REFERENCE_ROOT = "reference_embeddings"
# # BANK_NAME = "by_material"          # <<< CHANGE BANK HERE
# # QUERY_PATH = "data/cropped_objects"        # folder or single image
# # TOP_K = 5
# # SIM_THRESHOLD = 0.45

# # DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# # # --------------------------------------------------
# # # PE SETUP
# # # --------------------------------------------------
# # sys.path.append('../../../')
# # import core.vision_encoder.pe as pe
# # import core.vision_encoder.transforms as transforms

# # # --------------------------------------------------
# # # EMBEDDING EXTRACTOR
# # # --------------------------------------------------
# # class PEExtractor:
# #     def __init__(self, model_name="PE-Core-B16-224"):
# #         self.model = pe.CLIP.from_config(
# #             model_name, pretrained=True
# #         ).to(DEVICE).eval()

# #         self.preprocess = transforms.get_image_transform(
# #             self.model.image_size
# #         )

# #     @torch.no_grad()
# #     def extract(self, img_path):
# #         img = Image.open(img_path).convert("RGB")
# #         img = self.preprocess(img).unsqueeze(0).to(DEVICE)

# #         with torch.autocast(
# #             device_type="cuda", dtype=torch.float16, enabled=(DEVICE == "cuda")
# #         ):
# #             emb = self.model.encode_image(img)

# #         emb = emb / emb.norm(dim=-1, keepdim=True)
# #         return emb.cpu().numpy()[0].astype("float32")


# # # --------------------------------------------------
# # # LOAD BANK
# # # --------------------------------------------------
# # def load_bank(bank_name):
# #     bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

# #     embeddings = np.load(
# #         os.path.join(bank_dir, "embeddings.npy")
# #     ).astype("float32")

# #     labels = np.load(
# #         os.path.join(bank_dir, "labels.npy"),
# #         allow_pickle=True
# #     )

# #     meta = json.load(
# #         open(os.path.join(bank_dir, "meta.json"))
# #     )

# #     index = faiss.IndexHNSWFlat(embeddings.shape[1], 32)
# #     index.add(embeddings)

# #     print(
# #         f"✔ Loaded bank '{bank_name}' | "
# #         f"size={len(labels):,} | "
# #         f"threshold={meta.get('threshold', SIM_THRESHOLD)}"
# #     )

# #     return index, labels


# # # --------------------------------------------------
# # # MATCHING
# # # --------------------------------------------------
# # def match_query(img_path, extractor, index, labels):
# #     q_emb = extractor.extract(img_path)

# #     scores, idxs = index.search(q_emb[None, :], TOP_K)

# #     matches = []
# #     for i, s in zip(idxs[0], scores[0]):
# #         matches.append({
# #             "label": labels[i],
# #             "similarity": round(float(s), 3)
# #         })

# #     best = matches[0]
# #     status = "MATCH" if best["similarity"] >= SIM_THRESHOLD else "UNKNOWN"

# #     return {
# #         "query_image": os.path.basename(img_path),
# #         "status": status,
# #         "best_label": best["label"] if status == "MATCH" else None,
# #         "best_similarity": best["similarity"],
# #         "top_k": matches
# #     }


# # # --------------------------------------------------
# # # MAIN
# # # --------------------------------------------------
# # if __name__ == "__main__":

# #     extractor = PEExtractor()
# #     index, labels = load_bank(BANK_NAME)

# #     # Handle folder or single image
# #     if os.path.isdir(QUERY_PATH):
# #         query_images = [
# #             os.path.join(QUERY_PATH, f)
# #             for f in os.listdir(QUERY_PATH)
# #             if f.lower().endswith((".jpg", ".png", ".jpeg"))
# #         ]
# #     else:
# #         query_images = [QUERY_PATH]

# #     for q in tqdm(query_images, desc="Matching"):
# #         result = match_query(q, extractor, index, labels)

# #         print("\n------------------------------")
# #         print("Query:", result["query_image"])
# #         print("Status:", result["status"])
# #         print("Best Label:", result["best_label"])
# #         print("Best Similarity:", result["best_similarity"])
# #         print("Top-K:")
# #         for m in result["top_k"]:
# #             print(f"  {m['label']} | {m['similarity']}")
# import os
# import sys
# import json
# import shutil
# import numpy as np
# import torch
# import faiss
# from PIL import Image
# from tqdm import tqdm

# # --------------------------------------------------
# # CONFIG
# # --------------------------------------------------
# REFERENCE_ROOT = "reference_embeddings"
# BANK_NAME = "Material"           # <<< change bank here
# QUERY_DIR = "data/cropped_by_label_polygon/object"          # folder of query images
# OUTPUT_DIR = "data/output_matches_4"       # results saved here

# TOP_K = 5
# DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # --------------------------------------------------
# # PE SETUP
# # --------------------------------------------------
# sys.path.append('../../../')
# import core.vision_encoder.pe as pe
# import core.vision_encoder.transforms as transforms

# # --------------------------------------------------
# # EMBEDDING EXTRACTOR
# # --------------------------------------------------
# class PEExtractor:
#     def __init__(self, model_name="PE-Core-B16-224"):
#         self.model = pe.CLIP.from_config(
#             model_name, pretrained=True
#         ).to(DEVICE).eval()

#         self.preprocess = transforms.get_image_transform(
#             self.model.image_size
#         )

#     @torch.no_grad()
#     def extract(self, img_path):
#         img = Image.open(img_path).convert("RGB")
#         img = self.preprocess(img).unsqueeze(0).to(DEVICE)

#         with torch.autocast(
#             device_type="cuda",
#             dtype=torch.float16,
#             enabled=(DEVICE == "cuda")
#         ):
#             emb = self.model.encode_image(img)

#         emb = emb / emb.norm(dim=-1, keepdim=True)
#         return emb.cpu().numpy()[0].astype("float32")


# # --------------------------------------------------
# # LOAD BANK
# # --------------------------------------------------
# def load_bank(bank_name):
#     bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

#     embeddings = np.load(
#         os.path.join(bank_dir, "embeddings.npy")
#     ).astype("float32")

#     labels = np.load(
#         os.path.join(bank_dir, "labels.npy"),
#         allow_pickle=True
#     )

#     paths = np.load(
#         os.path.join(bank_dir, "paths.npy"),
#         allow_pickle=True
#     )

#     index = faiss.IndexHNSWFlat(embeddings.shape[1], 32)
#     index.add(embeddings)

#     print(
#         f"✔ Loaded bank '{bank_name}' | "
#         f"size={len(labels):,}"
#     )

#     return index, labels, paths


# # --------------------------------------------------
# # MAIN
# # --------------------------------------------------
# if __name__ == "__main__":

#     extractor = PEExtractor()
#     index, labels, ref_paths = load_bank(BANK_NAME)

#     query_images = [
#         os.path.join(QUERY_DIR, f)
#         for f in os.listdir(QUERY_DIR)
#         if f.lower().endswith((".jpg", ".png", ".jpeg"))
#     ]

#     for qpath in tqdm(query_images, desc="Processing queries"):

#         qname = os.path.splitext(os.path.basename(qpath))[0]
#         out_qdir = os.path.join(OUTPUT_DIR, qname)
#         os.makedirs(out_qdir, exist_ok=True)

#         # Save query image
#         shutil.copy(qpath, os.path.join(out_qdir, "query.jpg"))

#         # Extract query embedding
#         q_emb = extractor.extract(qpath)

#         scores, idxs = index.search(q_emb[None, :], TOP_K)

#         matches = []

#         for rank, (idx, score) in enumerate(
#             zip(idxs[0], scores[0]), start=1
#         ):
#             label = labels[idx]
#             ref_img_path = ref_paths[idx]

#             out_name = (
#                 f"match_{rank}_{label}_{score:.3f}.jpg"
#             )
#             out_path = os.path.join(out_qdir, out_name)

#             if os.path.exists(ref_img_path):
#                 shutil.copy(ref_img_path, out_path)

#             matches.append({
#                 "rank": rank,
#                 "label": label,
#                 "similarity": round(float(score), 3),
#                 "reference_image": os.path.basename(ref_img_path)
#             })

#         # Save metadata
#         meta = {
#             "query_image": os.path.basename(qpath),
#             "bank": BANK_NAME,
#             "top_k": matches
#         }

#         with open(os.path.join(out_qdir, "matches.json"), "w") as f:
#             json.dump(meta, f, indent=2)

#     print("\n✅ All query matches saved to:", OUTPUT_DIR)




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
REFERENCE_ROOT = "auto_annotation_pipeline/reference_embeddings"
QUERY_FOLDER = "/media/wi/ssd_hub/Avinash_work/cropped_objects_flat"
OUTPUT_DIR = "/media/wi/ssd_hub/Avinash_work/portfolio_output_1"

# SINGLE BANK ONLY
BANK_NAME = "waste_bank"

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
    def __init__(self, name, embeddings, labels, paths):
        self.name = name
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
        return self.labels[idx], float(scores[0][0]), self.paths[idx]

# --------------------------------------------------
# LOAD SINGLE BANK
# --------------------------------------------------
def load_bank():
    bank_dir = os.path.join(REFERENCE_ROOT, BANK_NAME)

    embeddings = np.load(
        os.path.join(bank_dir, "embeddings.npy")
    ).astype("float32")

    labels = np.load(
        os.path.join(bank_dir, "labels.npy"),
        allow_pickle=True
    )

    paths = np.load(
        os.path.join(bank_dir, "paths.npy"),
        allow_pickle=True
    )

    bank = Bank(BANK_NAME, embeddings, labels, paths)

    print(
        f"✔ Loaded {BANK_NAME} | "
        f"size={embeddings.shape[0]:,} | "
        f"dim={embeddings.shape[1]}"
    )

    return bank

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

        query_emb = extractor.extract(qpath)

        shutil.copy(
            qpath,
            os.path.join(
                QUERY_IMG_OUT,
                os.path.basename(qpath)
            )
        )

        label, score, matched_path = bank.match(query_emb)

        if score <= SIM_THRESHOLD:
            final_label = label
        else:
            final_label = "UNKNOWN"
            matched_path = None

        # Save matched image
        if matched_path and os.path.exists(matched_path):
            dst_name = (
                os.path.splitext(
                    os.path.basename(qpath)
                )[0]
                + "__"
                + str(final_label)
                + ".jpg"
            )

            shutil.copy(
                matched_path,
                os.path.join(MATCHED_IMG_OUT, dst_name)
            )

        # JSON output
        out_json = {
            "query_image": os.path.basename(qpath),
            "threshold": SIM_THRESHOLD,
            "label": final_label,
            "similarity": round(score, 3)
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
            "label": final_label,
            "similarity": round(score, 3)
        }

        all_rows.append(row)

    # CSV summary
    df = pd.DataFrame(all_rows)
    csv_path = os.path.join(
        OUTPUT_DIR, "portfolio_summary.csv"
    )
    df.to_csv(csv_path, index=False)

    print("\n✅ Single-bank inference completed")
    print(f"📁 Output folder: {OUTPUT_DIR}")
    print(f"📄 CSV summary: {csv_path}")
