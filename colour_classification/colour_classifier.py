# import os
# import cv2
# import shutil
# import numpy as np
# from tqdm import tqdm

# # =========================================================
# # CONFIG
# # =========================================================
# INPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/cropped_by_colour_flat"
# OUTPUT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/colour_classified"

# PIXEL_SAMPLES = 1200
# SUPPORTED_EXT = (".jpg", ".jpeg", ".png", ".bmp")

# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # =========================================================
# # COLOR CLASSIFIER
# # =========================================================
# def sample_pixels(img, n=1000):
#     h, w, _ = img.shape
#     ys = np.random.randint(0, h, n)
#     xs = np.random.randint(0, w, n)
#     return img[ys, xs]

# def classify_color(image_bgr):
#     pixels = sample_pixels(image_bgr, n=PIXEL_SAMPLES)

#     hsv = cv2.cvtColor(pixels.reshape(-1,1,3), cv2.COLOR_BGR2HSV).reshape(-1,3)
#     lab = cv2.cvtColor(pixels.reshape(-1,1,3), cv2.COLOR_BGR2LAB).reshape(-1,3)

#     H = hsv[:,0]
#     S = hsv[:,1] / 255.0
#     V = hsv[:,2] / 255.0

#     L = lab[:,0]
#     A = lab[:,1] - 128
#     B = lab[:,2] - 128

#     # ---------- CLEAR / WHITE / BLACK / GREY ----------
#     if S.mean() < 0.1 and V.mean() > 0.8:
#         return "Clear"

#     if L.mean() > 85 and np.abs(A).mean() < 5 and np.abs(B).mean() < 5:
#         return "White"

#     if L.mean() < 20:
#         return "Black"

#     if np.abs(A).mean() < 6 and np.abs(B).mean() < 6:
#         return "Grey"

#     # ---------- HUE BASED ----------
#     hue = np.median(H)

#     if hue < 10 or hue > 170:
#         return "Red"
#     elif 20 < hue < 35:
#         return "Yellow"
#     elif 36 < hue < 85:
#         return "Green"
#     elif 90 < hue < 130:
#         return "Blue"

#     # ---------- SPECIAL ----------
#     if V.mean() < 0.4:
#         return "Brown"

#     if S.mean() > 0.4:
#         return "Coloured"

#     return "Mixed"

# # =========================================================
# # RUN ON FOLDER
# # =========================================================
# def run_folder():
#     images = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(SUPPORTED_EXT)]

#     print(f"Found {len(images)} images")

#     for fname in tqdm(images, desc="Classifying"):
#         src_path = os.path.join(INPUT_DIR, fname)

#         img = cv2.imread(src_path)
#         if img is None:
#             label = "Unapplicable"
#         else:
#             label = classify_color(img)

#         dst_dir = os.path.join(OUTPUT_DIR, label)
#         os.makedirs(dst_dir, exist_ok=True)

#         dst_path = os.path.join(dst_dir, fname)
#         shutil.copy2(src_path, dst_path)

#     print("✅ Classification complete")

# # =========================================================
# # MAIN
# # =========================================================
# if __name__ == "__main__":
#     run_folder()
import os
import random
import pandas as pd
from collections import defaultdict

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
from torchvision import models, transforms
from PIL import Image
from tqdm import tqdm

# =========================================================
# CONFIG
# =========================================================
CSV_PATH = "/home/wi/Avinash_Works/Auto_Annotation/data/train_merged.csv"
IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/cropped_by_colour_flat"
CKPT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/checkpoints_colour"

MAX_SAMPLES_PER_CLASS = 3500   # 3000–4000 cap
IMG_SIZE = 224
BATCH_SIZE = 64
EPOCHS = 30
LR = 3e-4
L2_WEIGHT_DECAY = 1e-4         # ✅ L2
VAL_SPLIT = 0.15
NUM_WORKERS = 4
SEED = 42

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
os.makedirs(CKPT_DIR, exist_ok=True)

random.seed(SEED)
torch.manual_seed(SEED)

# =========================================================
# LOAD & BALANCE CSV
# =========================================================
# df = pd.read_csv(CSV_PATH)
# =========================================================
# LOAD & NORMALIZE CSV
# =========================================================
raw_df = pd.read_csv(CSV_PATH)

# Convert image_path → fname
if "image_path" in raw_df.columns:
    raw_df["fname"] = raw_df["image_path"].apply(os.path.basename)
elif "fname" not in raw_df.columns:
    raise ValueError("CSV must contain either 'image_path' or 'fname' column")

df = raw_df[["fname", "label"]].copy()

print("✅ CSV normalized: using columns", df.columns.tolist())

balanced_rows = []
for label, group in df.groupby("label"):
    group = group.sample(
        n=min(len(group), MAX_SAMPLES_PER_CLASS),
        random_state=SEED
    )
    balanced_rows.append(group)

df = pd.concat(balanced_rows).sample(frac=1, random_state=SEED).reset_index(drop=True)

print("\nClass distribution after cap:")
print(df["label"].value_counts())

classes = sorted(df["label"].unique())
class_to_idx = {c: i for i, c in enumerate(classes)}
num_classes = len(classes)

print(f"\nTotal classes: {num_classes}")

# =========================================================
# DATASET
# =========================================================
class ColorCSVDataset(Dataset):
    def __init__(self, dataframe, image_dir, transform=None):
        self.df = dataframe
        self.image_dir = image_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = os.path.join(self.image_dir, row["fname"])
        label = class_to_idx[row["label"]]

        img = Image.open(img_path).convert("RGB")
        if self.transform:
            img = self.transform(img)

        return img, label

# =========================================================
# TRANSFORMS
# =========================================================
train_tf = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(0.2, 0.2, 0.2),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],
                         [0.229,0.224,0.225])
])

val_tf = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],
                         [0.229,0.224,0.225])
])

# =========================================================
# SPLIT
# =========================================================
full_dataset = ColorCSVDataset(df, IMAGE_DIR, transform=train_tf)

val_size = int(len(full_dataset) * VAL_SPLIT)
train_size = len(full_dataset) - val_size

train_ds, val_ds = random_split(
    full_dataset,
    [train_size, val_size],
    generator=torch.Generator().manual_seed(SEED)
)

val_ds.dataset.transform = val_tf

train_loader = DataLoader(
    train_ds,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=NUM_WORKERS,
    pin_memory=True
)

val_loader = DataLoader(
    val_ds,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=NUM_WORKERS,
    pin_memory=True
)

# =========================================================
# MODEL — RESNET18
# =========================================================
model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
model.fc = nn.Linear(model.fc.in_features, num_classes)
model = model.to(DEVICE)

# =========================================================
# LOSS & OPTIMIZER (L2)
# =========================================================
criterion = nn.CrossEntropyLoss()

optimizer = optim.AdamW(
    model.parameters(),
    lr=LR,
    weight_decay=L2_WEIGHT_DECAY   # ✅ L2
)

# =========================================================
# TRAIN LOOP
# =========================================================
best_val_loss = float("inf")

for epoch in range(1, EPOCHS + 1):
    # ---------------- TRAIN ----------------
    model.train()
    train_loss = 0.0

    for imgs, labels in tqdm(train_loader, desc=f"Epoch {epoch}/{EPOCHS} [Train]"):
        imgs = imgs.to(DEVICE)
        labels = labels.to(DEVICE)

        logits = model(imgs)
        loss = criterion(logits, labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        train_loss += loss.item()

    train_loss /= len(train_loader)

    # ---------------- VALIDATE ----------------
    model.eval()
    val_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for imgs, labels in tqdm(val_loader, desc=f"Epoch {epoch}/{EPOCHS} [Val]"):
            imgs = imgs.to(DEVICE)
            labels = labels.to(DEVICE)

            logits = model(imgs)
            loss = criterion(logits, labels)

            val_loss += loss.item()
            preds = logits.argmax(dim=1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

    val_loss /= len(val_loader)
    val_acc = 100.0 * correct / total

    print(
        f"\nEpoch {epoch:02d} | "
        f"Train Loss: {train_loss:.4f} | "
        f"Val Loss: {val_loss:.4f} | "
        f"Val Acc: {val_acc:.2f}%"
    )

    # ---------------- SAVE ----------------
    torch.save(model.state_dict(), os.path.join(CKPT_DIR, f"epoch_{epoch:02d}.pth"))
    torch.save(model.state_dict(), os.path.join(CKPT_DIR, "last.pth"))

    if val_loss < best_val_loss:
        best_val_loss = val_loss
        torch.save(model.state_dict(), os.path.join(CKPT_DIR, "best.pth"))
        print("✅ Saved BEST checkpoint")

print("\n🎉 Training finished successfully")
