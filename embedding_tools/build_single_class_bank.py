#!/usr/bin/env python3
import os
import json
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import torch

import sys
sys.path.append('../../../')
import core.vision_encoder.pe as pe
import core.vision_encoder.transforms as transforms

try:
    import faiss
    _HAS_FAISS = True
except:
    _HAS_FAISS = False


def list_image_files(folder):
    exts = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp')
    files = []
    for root, _, filenames in os.walk(folder):
        for fn in filenames:
            if fn.lower().endswith(exts):
                files.append(os.path.join(root, fn))
    return sorted(files)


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
    def __init__(self, model_name="PE-Core-L14-336", device="cuda", batch_size=64):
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
        feats /= np.linalg.norm(feats, axis=1, keepdims=True)
        return feats


def build_single_class_bank(src, out_root, extractor, class_name, build_index=False):
    src = Path(src)
    out_bank = Path(out_root) / class_name
    out_bank.mkdir(parents=True, exist_ok=True)

    image_paths = list_image_files(str(src))
    labels = [class_name] * len(image_paths)

    if len(image_paths) == 0:
        print("[ERR] No images found.")
        return

    print(f"[INFO] Building bank for {class_name} with {len(image_paths)} images...")

    feats = extractor.extract(image_paths)
    emb_dim = feats.shape[1]

    np.save(out_bank / "embeddings.npy", feats)
    np.save(out_bank / "paths.npy", np.array(image_paths, dtype=object))
    np.save(out_bank / "labels.npy", np.array(labels, dtype=object))

    meta = {
        "bank_name": class_name,
        "embedding_dim": int(emb_dim),
        "num_images": int(len(image_paths)),
        "labels": [class_name]
    }

    with open(out_bank / "meta.json", "w") as f:
        json.dump(meta, f, indent=2)

    if build_index and _HAS_FAISS:
        idx = faiss.IndexHNSWFlat(emb_dim, 32)
        idx.add(feats.astype(np.float32))
        faiss.write_index(idx, str(out_bank / "faiss.index"))

    print(f"[INFO] Bank saved → {out_bank}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--class", required=True)
    parser.add_argument("--model", default="PE-Core-L14-336")
    parser.add_argument("--batch", type=int, default=64)
    parser.add_argument("--build-index", action="store_true")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    args = parser.parse_args()

    extractor = PEExtractor(args.model, args.device, args.batch)

    build_single_class_bank(
        src=args.src,
        out_root=args.out,
        extractor=extractor,
        class_name=args.__dict__["class"],
        build_index=args.build_index
    )


if __name__ == "__main__":
    main()
