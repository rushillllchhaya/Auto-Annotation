#!/usr/bin/env python3
"""
Build reference banks from each subfolder under a source folder.

Usage:
    python build_banks.py --src output_crops --out reference_embeddings --batch 8 --threshold 0.60 --build-index

Behavior:
- Each direct child of --src is treated as a bank.
- If a bank folder contains label subfolders (directories with image files),
  those subfolders become labels within that bank. Otherwise the bank folder
  itself is treated as a single-label bank (label name = bank folder name).
- Outputs per-bank artifacts in OUT/<bank_name>/
"""

import os
import sys
import json
import argparse
from pathlib import Path
from tqdm import tqdm
import numpy as np
from PIL import Image
import torch

# PE imports (expect perception_models repo in sys.path or installed)
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

# optional faiss index
try:
    import faiss
    _HAS_FAISS = True
except Exception:
    _HAS_FAISS = False

# ----------------------
# Utility functions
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
# PE backbone & extractor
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
    def __init__(self, model_name="PE-Core-B16-224", device="cuda", batch_size=8):
        self.device = device
        self.batch_size = batch_size
        self.backbone = PEBackbone(model_name=model_name, device=device)

    def extract(self, image_paths):
        if len(image_paths) == 0:
            return np.zeros((0, self.backbone.model.visual.output_dim), dtype=np.float32)

        out_feats = []
        for i in range(0, len(image_paths), self.batch_size):
            batch = image_paths[i:i+self.batch_size]
            imgs = []
            for p in batch:
                try:
                    img = Image.open(p).convert("RGB")
                except Exception:
                    # create a black image placeholder if load fails (will be filtered later)
                    img = Image.new("RGB", (self.backbone.model.image_size, self.backbone.model.image_size), (0,0,0))
                imgs.append(self.backbone.preprocess(img))
            imgs = torch.stack(imgs).to(self.device)
            # use autocast only if cuda
            dtype_context = torch.autocast if (self.device.startswith("cuda")) else lambda *a, **k: (lambda x: x)
            with (torch.autocast(device_type="cuda", dtype=torch.float16) if (self.device.startswith("cuda")) else torch.no_grad()):
                emb = self.backbone(imgs)
            out_feats.append(emb.cpu().numpy())
        feats = np.vstack(out_feats).astype("float32")
        # ensure normalization again (safety)
        norms = np.linalg.norm(feats, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        feats = feats / norms
        return feats

# ----------------------
# Bank build routine
# ----------------------
def build_bank(bank_src: str, out_root: str, extractor: PEExtractor, threshold: float = 0.6, build_index: bool = False):
    """
    bank_src: path to bank folder
    out_root: path where bank folder artifacts will be written
    """
    bank_src = Path(bank_src)
    bank_name = bank_src.name
    out_bank = Path(out_root) / bank_name
    out_bank.mkdir(parents=True, exist_ok=True)

    # Determine if bank has label subfolders
    direct_dirs = [d for d in sorted(bank_src.iterdir()) if d.is_dir()]
    image_paths = []
    image_labels = []

    if direct_dirs:
        # treat each subdir as a label if it contains images
        any_label_found = False
        for lbl_dir in direct_dirs:
            imgs = list_image_files(str(lbl_dir))
            if len(imgs) == 0:
                continue
            any_label_found = True
            for p in imgs:
                image_paths.append(p)
                image_labels.append(lbl_dir.name)
        if not any_label_found:
            # no images in subdirs; fallback to treating bank folder as single label
            imgs = list_image_files(str(bank_src))
            for p in imgs:
                image_paths.append(p)
                image_labels.append(bank_name)
    else:
        # no subdirectories: treat bank folder as single label
        imgs = list_image_files(str(bank_src))
        for p in imgs:
            image_paths.append(p)
            image_labels.append(bank_name)

    image_paths = sorted(image_paths)
    image_labels = [l for _, l in sorted(zip(image_paths, image_labels))]  # keep ordering matched

    if len(image_paths) == 0:
        print(f"[WARN] Bank '{bank_name}' has no images — skipping.")
        return

    print(f"[INFO] Building bank '{bank_name}' with {len(image_paths)} images...")

    # Extract embeddings in batches
    feats = extractor.extract(image_paths)
    if feats.shape[0] != len(image_paths):
        # possible mismatch — keep only min
        n = min(feats.shape[0], len(image_paths))
        feats = feats[:n]
        image_paths = image_paths[:n]
        image_labels = image_labels[:n]

    emb_dim = feats.shape[1]

    # Save artifacts
    emb_path = out_bank / "embeddings.npy"
    paths_path = out_bank / "paths.npy"
    labels_path = out_bank / "labels.npy"
    meta_path = out_bank / "meta.json"

    np.save(str(emb_path), feats)
    np.save(str(paths_path), np.array(image_paths, dtype=object))
    np.save(str(labels_path), np.array(image_labels, dtype=object))

    unique_labels = sorted(list(set(image_labels)))
    meta = {
        "bank_name": bank_name,
        "model": extractor.backbone.model._get_name() if hasattr(extractor.backbone.model, "_get_name") else "PE-Core-L14-336",
        "embedding_dim": int(emb_dim),
        "normalized": True,
        "num_images": int(len(image_paths)),
        "labels": unique_labels,
        "threshold": float(threshold)
    }

    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"[INFO] Saved bank artifacts for '{bank_name}' → {out_bank}")

    # optional: build & save a FAISS index (IndexHNSWFlat)
    if build_index:
        if not _HAS_FAISS:
            print("[WARN] faiss not available; skipping index build.")
        else:
            idx = faiss.IndexHNSWFlat(emb_dim, 32)
            idx.add(feats.astype(np.float32))
            idx_path = out_bank / "faiss.index"
            faiss.write_index(idx, str(idx_path))
            print(f"[INFO] Saved FAISS index for '{bank_name}' → {idx_path}")

# ----------------------
# CLI entrypoint
# ----------------------
def main():
    parser = argparse.ArgumentParser(description="Build reference banks from subfolders")
    parser.add_argument("--src", type=str, default="output_crops", help="source folder containing bank subfolders")
    parser.add_argument("--out", type=str, default="auto_annotation_pipeline/reference_embeddings", help="output root to write banks")
    parser.add_argument("--model", type=str, default="PE-Core-L14-336", help="PE model config name")
    parser.add_argument("--batch", type=int, default=64, help="batch size for extractor")
    parser.add_argument("--threshold", type=float, default=0.6, help="default similarity threshold to store in meta.json")
    parser.add_argument("--build-index", action="store_true", help="if set, build a faiss.index per bank (requires faiss)")
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu", help="device for extraction (cuda/cpu)")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # update device usage in extractor creation
    device = args.device
    batch = args.batch

    # Create extractor
    extractor = PEExtractor(model_name=args.model, device=device, batch_size=batch)

    # iterate over immediate children of src (every child is a bank)
    children = [p for p in sorted(src.iterdir()) if p.is_dir()]
    if not children:
        print(f"[ERR] No subfolders found in {src}. Nothing to build.")
        return

    for bank_folder in children:
        build_bank(str(bank_folder), str(out), extractor, threshold=args.threshold, build_index=args.build_index)

    print("[DONE] All banks processed.")

if __name__ == "__main__":
    main()
