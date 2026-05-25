# # import os
# # import json
# # import numpy as np
# # import matplotlib.pyplot as plt
# # from sklearn.decomposition import PCA
# # from sklearn.manifold import TSNE

# # # --------------------------------------------------
# # # CONFIG
# # # --------------------------------------------------
# # REFERENCE_ROOT = "reference_embeddings"

# # BANKS_TO_VISUALIZE = [
# #     "by_application",
# #     "by_general_application_categories",
# #     "by_colour",
# #     "by_material",
# #     "by_category",
# #     "by_grade",
# # ]

# # QUERY_FOLDER = None   # e.g. "query_images" or None
# # SAMPLES_PER_BANK = 500   # reduce if memory is tight
# # RANDOM_SEED = 42

# # np.random.seed(RANDOM_SEED)

# # # --------------------------------------------------
# # # LOAD BANK EMBEDDINGS
# # # --------------------------------------------------
# # def load_bank_embeddings(bank_name):
# #     bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

# #     emb = np.load(
# #         os.path.join(bank_dir, "embeddings.npy")
# #     ).astype("float32")

# #     labels = np.load(
# #         os.path.join(bank_dir, "labels.npy"),
# #         allow_pickle=True
# #     )

# #     return emb, labels


# # # --------------------------------------------------
# # # MAIN
# # # --------------------------------------------------
# # def main():
# #     all_embeddings = []
# #     all_colors = []
# #     all_legends = []

# #     color_map = plt.cm.get_cmap("tab10", len(BANKS_TO_VISUALIZE))

# #     print("🔹 Sampling embeddings from banks...")

# #     for i, bank in enumerate(BANKS_TO_VISUALIZE):
# #         emb, labels = load_bank_embeddings(bank)

# #         n = min(SAMPLES_PER_BANK, emb.shape[0])
# #         idx = np.random.choice(emb.shape[0], n, replace=False)

# #         sampled = emb[idx]

# #         all_embeddings.append(sampled)
# #         all_colors.extend([color_map(i)] * n)
# #         all_legends.append(bank)

# #         print(f"✔ {bank}: sampled {n} embeddings")

# #     X = np.vstack(all_embeddings)

# #     # --------------------------------------------------
# #     # DIMENSIONALITY REDUCTION
# #     # --------------------------------------------------
# #     print("\n🔹 Running PCA → t-SNE")

# #     X_pca = PCA(n_components=50, random_state=RANDOM_SEED).fit_transform(X)
# #     X_tsne = TSNE(
# #         n_components=2,
# #         perplexity=30,
# #         n_iter=1000,
# #         init="random",
# #         random_state=RANDOM_SEED
# #     ).fit_transform(X_pca)

# #     # --------------------------------------------------
# #     # PLOT
# #     # --------------------------------------------------
# #     plt.figure(figsize=(14, 10))

# #     start = 0
# #     for i, bank in enumerate(BANKS_TO_VISUALIZE):
# #         end = start + min(SAMPLES_PER_BANK, len(X_tsne) - start)
# #         plt.scatter(
# #             X_tsne[start:end, 0],
# #             X_tsne[start:end, 1],
# #             s=8,
# #             alpha=0.6,
# #             label=bank
# #         )
# #         start = end

# #     plt.legend(markerscale=2)
# #     plt.title("Embedding Distribution Across Banks")
# #     plt.xlabel("t-SNE dim 1")
# #     plt.ylabel("t-SNE dim 2")
# #     plt.grid(False)
# #     plt.tight_layout()
# #     plt.show()


# # if __name__ == "__main__":
# #     main()
# import os
# import numpy as np
# import matplotlib.pyplot as plt
# from sklearn.decomposition import PCA
# from sklearn.manifold import TSNE

# # --------------------------------------------------
# # CONFIG
# # --------------------------------------------------
# REFERENCE_ROOT = "reference_embeddings"

# BANKS_TO_VISUALIZE = [
#     "by_application",
#     "by_general_application_categories",
#     "by_colour",
#     "by_material",
#     "by_category",
#     "by_grade",
# ]

# OUTPUT_DIR = "embedding_visualizations"
# SAMPLES_PER_BANK = 2000     # reduce if RAM is tight
# RANDOM_SEED = 42

# np.random.seed(RANDOM_SEED)
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # --------------------------------------------------
# # LOAD EMBEDDINGS
# # --------------------------------------------------
# def load_embeddings(bank_name):
#     bank_dir = os.path.join(REFERENCE_ROOT, bank_name)
#     return np.load(
#         os.path.join(bank_dir, "embeddings.npy")
#     ).astype("float32")

# # --------------------------------------------------
# # VISUALIZE ONE BANK
# # --------------------------------------------------
# def visualize_bank(bank_name):
#     print(f"\n🔹 Visualizing bank: {bank_name}")

#     emb = load_embeddings(bank_name)
#     n = min(SAMPLES_PER_BANK, emb.shape[0])

#     idx = np.random.choice(emb.shape[0], n, replace=False)
#     X = emb[idx]

#     print(f"   using {n} samples")

#     # PCA → t-SNE
#     X_pca = PCA(n_components=50, random_state=RANDOM_SEED).fit_transform(X)
#     X_tsne = TSNE(
#         n_components=2,
#         perplexity=30,
#         n_iter=1000,
#         init="random",
#         random_state=RANDOM_SEED
#     ).fit_transform(X_pca)

#     # Plot
#     plt.figure(figsize=(10, 8))
#     plt.scatter(
#         X_tsne[:, 0],
#         X_tsne[:, 1],
#         s=6,
#         alpha=0.6
#     )

#     plt.title(f"Embedding Distribution — {bank_name}")
#     plt.xlabel("t-SNE dim 1")
#     plt.ylabel("t-SNE dim 2")
#     plt.tight_layout()

#     out_path = os.path.join(
#         OUTPUT_DIR,
#         f"{bank_name}_tsne.png"
#     )

#     plt.savefig(out_path, dpi=300)
#     plt.close()

#     print(f"   ✅ saved → {out_path}")

# # --------------------------------------------------
# # MAIN
# # --------------------------------------------------
# if __name__ == "__main__":
#     for bank in BANKS_TO_VISUALIZE:
#         visualize_bank(bank)

#     print("\n[DONE] All bank visualizations saved.")
import os
import json
import numpy as np
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA
import hdbscan

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
REFERENCE_ROOT = "reference_embeddings"
BANK_NAME = "by_material"   # <-- change bank here
OUTPUT_DIR = "embedding_visualizations"

SAMPLES_PER_LABEL = 300   # limit per label to balance
MIN_CLUSTER_SIZE = 30     # HDBSCAN parameter
RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# --------------------------------------------------
# LOAD BANK DATA
# --------------------------------------------------
def load_bank(bank_name):
    bank_dir = os.path.join(REFERENCE_ROOT, bank_name)

    embeddings = np.load(
        os.path.join(bank_dir, "embeddings.npy")
    ).astype("float32")

    labels = np.load(
        os.path.join(bank_dir, "labels.npy"),
        allow_pickle=True
    )

    return embeddings, labels


# --------------------------------------------------
# MAIN
# --------------------------------------------------
def main():
    print(f"\n🔹 Loading bank: {BANK_NAME}")
    embeddings, labels = load_bank(BANK_NAME)

    # --------------------------------------------------
    # BALANCED SAMPLING PER LABEL
    # --------------------------------------------------
    sampled_embeddings = []
    sampled_true_labels = []

    unique_labels = sorted(set(labels))

    for lbl in unique_labels:
        idx = np.where(labels == lbl)[0]
        if len(idx) == 0:
            continue

        n = min(SAMPLES_PER_LABEL, len(idx))
        chosen = np.random.choice(idx, n, replace=False)

        sampled_embeddings.append(embeddings[chosen])
        sampled_true_labels.extend([lbl] * n)

    X = np.vstack(sampled_embeddings)
    true_labels = np.array(sampled_true_labels)

    print(f"   sampled {len(X)} points from {len(unique_labels)} labels")

    # --------------------------------------------------
    # DIM REDUCTION (PCA → 2D)
    # --------------------------------------------------
    X_pca = PCA(n_components=2, random_state=RANDOM_SEED).fit_transform(X)

    # --------------------------------------------------
    # CLUSTERING (HDBSCAN)
    # --------------------------------------------------
    print("🔹 Running HDBSCAN clustering")

    clusterer = hdbscan.HDBSCAN(
        min_cluster_size=MIN_CLUSTER_SIZE,
        metric="euclidean"
    )

    cluster_ids = clusterer.fit_predict(X)

    # --------------------------------------------------
    # PLOT
    # --------------------------------------------------
    plt.figure(figsize=(12, 10))

    unique_clusters = sorted(set(cluster_ids))
    cmap = plt.cm.get_cmap("tab20", len(unique_clusters))

    for i, cid in enumerate(unique_clusters):
        mask = cluster_ids == cid

        label = "noise" if cid == -1 else f"cluster_{cid}"
        plt.scatter(
            X_pca[mask, 0],
            X_pca[mask, 1],
            s=8,
            alpha=0.6,
            color=cmap(i),
            label=label
        )

    plt.title(f"{BANK_NAME} — HDBSCAN clusters (PCA space)")
    plt.xlabel("PCA dim 1")
    plt.ylabel("PCA dim 2")
    plt.legend(markerscale=2, bbox_to_anchor=(1.05, 1), loc="upper left")
    plt.tight_layout()

    out_path = os.path.join(
        OUTPUT_DIR,
        f"{BANK_NAME}_clusters_hdbscan.png"
    )

    plt.savefig(out_path, dpi=300)
    plt.close()

    print(f"\n✅ Saved cluster visualization → {out_path}")

    # --------------------------------------------------
    # CLUSTER vs TRUE LABEL ANALYSIS
    # --------------------------------------------------
    print("\n🔍 Cluster → True label distribution:\n")

    for cid in unique_clusters:
        if cid == -1:
            continue

        mask = cluster_ids == cid
        lbls, counts = np.unique(true_labels[mask], return_counts=True)
        top = sorted(
            zip(lbls, counts),
            key=lambda x: -x[1]
        )[:5]

        print(f"Cluster {cid}:")
        for l, c in top:
            print(f"   {l}: {c}")
        print()

if __name__ == "__main__":
    main()
