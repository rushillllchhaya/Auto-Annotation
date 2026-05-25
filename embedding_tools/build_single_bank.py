#!/usr/bin/env python3
import os
import sys
import json
import argparse
from pathlib import Path
from tqdm import tqdm
import numpy as np
from PIL import Image
import torch

# PE imports
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# optional faiss
try:
    import faiss
    _HAS_FAISS = True
except Exception:
    _HAS_FAISS = False


# ----------------------
# Utility
# ----------------------
def list_image_files(folder):
    exts = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp')
    files = []
    for root, _, filenames in os.walk(folder):
        for fn in filenames:
            if fn.lower().endswith(exts):
                files.append(os.path.join(root, fn))
    return sorted(files)


# ----------------------
# PE backbone
# ----------------------
class PEBackbone(torch.nn.Module):
    def __init__(self, model_name="PE-Core-L14-336", device="cuda"):
        super().__init__()
        self.device = device
        self.model = pe.CLIP.from_config(model_name, pretrained=True).to(self.device).eval()
        self.preprocess = transforms.get_image_transform(self.model.image_size)

    @torch.no_grad()
    def forward(self, x):
        feats = self.model.encode_image(x)
        feats = feats / feats.norm(dim=-1, keepdim=True)
        return feats


class PEExtractor:
    def __init__(self, model_name="PE-Core-L14-336", device="cuda", batch_size=8):
        self.device = device
        self.batch_size = batch_size
        self.backbone = PEBackbone(model_name=model_name, device=device)

    def extract(self, image_paths):
        out_feats = []

        for i in range(0, len(image_paths), self.batch_size):
            batch = image_paths[i:i+self.batch_size]
            imgs = []
            for p in batch:
                try:
                    img = Image.open(p).convert("RGB")
                except:
                    img = Image.new("RGB", (224, 224), (0, 0, 0))
                imgs.append(self.backbone.preprocess(img))

            imgs = torch.stack(imgs).to(self.device)

            with torch.no_grad():
                emb = self.backbone(imgs)

            out_feats.append(emb.cpu().numpy())

        feats = np.vstack(out_feats).astype("float32")
        norms = np.linalg.norm(feats, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        feats = feats / norms
        return feats


# ----------------------
# Build single bank
# ----------------------
def build_single_bank(src, out_root, extractor, threshold=0.6, build_index=False):
    src = Path(src)
    out_bank = Path(out_root) / "waste_bank"
    out_bank.mkdir(parents=True, exist_ok=True)

    image_paths = []
    image_labels = []

    # Each class folder becomes a label
    class_dirs = [d for d in sorted(src.iterdir()) if d.is_dir()]

    for class_dir in class_dirs:
        imgs = list_image_files(str(class_dir))
        for p in imgs:
            image_paths.append(p)
            image_labels.append(class_dir.name)

    if len(image_paths) == 0:
        print("[ERR] No images found.")
        return

    print(f"[INFO] Building single bank with {len(image_paths)} images...")

    feats = extractor.extract(image_paths)
    emb_dim = feats.shape[1]

    # Save
    np.save(out_bank / "embeddings.npy", feats)
    np.save(out_bank / "paths.npy", np.array(image_paths, dtype=object))
    np.save(out_bank / "labels.npy", np.array(image_labels, dtype=object))

    meta = {
        "bank_name": "waste_bank",
        "embedding_dim": int(emb_dim),
        "normalized": True,
        "num_images": int(len(image_paths)),
        "labels": sorted(list(set(image_labels))),
        "threshold": float(threshold)
    }

    with open(out_bank / "meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    print(f"[INFO] Saved bank → {out_bank}")

    if build_index and _HAS_FAISS:
        idx = faiss.IndexHNSWFlat(emb_dim, 32)
        idx.add(feats.astype(np.float32))
        faiss.write_index(idx, str(out_bank / "faiss.index"))
        print("[INFO] FAISS index saved.")


# ----------------------
# Main
# ----------------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True, help="cropped objects root")
    parser.add_argument("--out", required=True, help="output embeddings root")
    parser.add_argument("--model", default="PE-Core-L14-336")
    parser.add_argument("--batch", type=int, default=64)
    parser.add_argument("--threshold", type=float, default=0.6)
    parser.add_argument("--build-index", action="store_true")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    extractor = PEExtractor(args.model, args.device, args.batch)

    build_single_bank(
        src=args.src,
        out_root=args.out,
        extractor=extractor,
        threshold=args.threshold,
        build_index=args.build_index
    )

    print("[DONE]")


if __name__ == "__main__":
    main()
