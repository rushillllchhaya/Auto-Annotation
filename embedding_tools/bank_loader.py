import os
import json
import numpy as np
import faiss

# --------------------------------------------------
# CONFIG: BANKS TO LOAD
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

# --------------------------------------------------
# Bank Object
# --------------------------------------------------
class Bank:
    def __init__(self, name, embeddings, labels, meta):
        self.name = name
        self.embeddings = embeddings      # (N, D)
        self.labels = labels              # (N,)
        self.meta = meta

        self.threshold = meta.get("threshold", 0.6)
        self.dim = embeddings.shape[1]
        self.size = embeddings.shape[0]

        # FAISS index (cosine similarity via normalized vectors)
        self.index = faiss.IndexHNSWFlat(self.dim, 32)
        self.index.add(self.embeddings)

    def __repr__(self):
        return (
            f"Bank(name={self.name}, "
            f"size={self.size:,}, "
            f"dim={self.dim}, "
            f"threshold={self.threshold})"
        )


# --------------------------------------------------
# Load Selected Banks
# --------------------------------------------------
def load_selected_banks(reference_root, banks_to_load):
    banks = {}

    print("\n🔹 Loading selected banks...\n")

    for bank_name in banks_to_load:
        bank_dir = os.path.join(reference_root, bank_name)

        if not os.path.isdir(bank_dir):
            raise RuntimeError(f"Bank folder not found: {bank_name}")

        print(f"▶ Loading bank: {bank_name}")

        emb_path = os.path.join(bank_dir, "embeddings.npy")
        lbl_path = os.path.join(bank_dir, "labels.npy")
        meta_path = os.path.join(bank_dir, "meta.json")

        # --- File checks ---
        for p in [emb_path, lbl_path, meta_path]:
            if not os.path.exists(p):
                raise RuntimeError(f"[{bank_name}] Missing file: {p}")

        # --- Load ---
        embeddings = np.load(emb_path).astype("float32")
        labels = np.load(lbl_path, allow_pickle=True)

        with open(meta_path, "r") as f:
            meta = json.load(f)

        # --- Validation ---
        if not meta.get("normalized", False):
            raise RuntimeError(f"[{bank_name}] embeddings not normalized")

        if embeddings.shape[0] != len(labels):
            raise RuntimeError(f"[{bank_name}] embeddings/labels mismatch")

        if embeddings.shape[1] != meta["embedding_dim"]:
            raise RuntimeError(
                f"[{bank_name}] embedding dim mismatch "
                f"(found {embeddings.shape[1]}, expected {meta['embedding_dim']})"
            )

        # --- Create bank ---
        bank = Bank(
            name=bank_name,
            embeddings=embeddings,
            labels=labels,
            meta=meta
        )

        banks[bank_name] = bank

        print(
            f"   ✓ size={bank.size:,} "
            f"| dim={bank.dim} "
            f"| threshold={bank.threshold}"
        )

    print(f"\n✅ Loaded {len(banks)} banks into memory\n")
    return banks


# --------------------------------------------------
# TEST
# --------------------------------------------------
if __name__ == "__main__":
    banks = load_selected_banks(REFERENCE_ROOT, BANKS_TO_LOAD)

    print("Loaded banks:")
    for b in banks.values():
        print(" ", b)
