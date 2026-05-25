#!/usr/bin/env python3
import os
import sys
import numpy as np
from PIL import Image
import torch
from tqdm import tqdm

# PE imports
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms


# ================================
# CONFIG
# ================================
COLOR_HD_DIR = "/home/wi/Avinash_Works/waste-masknet/waste/data/cropped_by_rules/Color_HD"
BLUE_HD_BANK = "/home/wi/Avinash_Works/waste-masknet/waste/data/reference_embeddings/Blue_HD"

THRESHOLD = 0.20   # tight threshold
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_NAME = "PE-Core-L14-336"


# ================================
# LOAD BANK
# ================================
def load_bank():
    emb = np.load(os.path.join(BLUE_HD_BANK, "embeddings.npy"))
    paths = np.load(os.path.join(BLUE_HD_BANK, "paths.npy"), allow_pickle=True)
    print(f"[INFO] Blue_HD bank loaded: {len(emb)} embeddings")
    return emb, paths


# ================================
# MODEL
# ================================
class PEBackbone(torch.nn.Module):
    def __init__(self, model_name, device):
        super().__init__()
        self.device = device
        self.model = pe.CLIP.from_config(model_name, pretrained=True).to(device).eval()
        self.preprocess = transforms.get_image_transform(self.model.image_size)

    @torch.no_grad()
    def encode(self, image_path):
        img = Image.open(image_path).convert("RGB")
        img = self.preprocess(img).unsqueeze(0).to(self.device)

        feat = self.model.encode_image(img)
        feat = feat / feat.norm(dim=-1, keepdim=True)
        return feat.cpu().numpy()[0]


# ================================
# MAIN MATCH LOOP
# ================================
def run_matching():
    bank_embeddings, _ = load_bank()
    backbone = PEBackbone(MODEL_NAME, DEVICE)

    image_files = [
        os.path.join(COLOR_HD_DIR, f)
        for f in os.listdir(COLOR_HD_DIR)
        if f.lower().endswith((".jpg", ".png", ".jpeg"))
    ]

    matched = []
    rejected = []

    for img_path in tqdm(image_files, desc="Matching Color_HD vs Blue_HD"):
        query_emb = backbone.encode(img_path)

        sims = bank_embeddings @ query_emb
        best_sim = np.max(sims)
        dist = 1.0 - best_sim

        if dist < THRESHOLD:
            matched.append((img_path, dist))
        else:
            rejected.append((img_path, dist))

    print("\n===== RESULTS =====")
    print(f"Total Color_HD images: {len(image_files)}")
    print(f"Matched as Blue_HD: {len(matched)}")
    print(f"Rejected: {len(rejected)}")

    # Save matched list
    with open("colorhd_matched_as_bluehd.txt", "w") as f:
        for p, d in matched:
            f.write(f"{p}  dist={d:.4f}\n")

    print("\nSaved matches → colorhd_matched_as_bluehd.txt")


if __name__ == "__main__":
    run_matching()
