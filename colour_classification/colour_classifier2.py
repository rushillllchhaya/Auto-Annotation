import os
import random
import pandas as pd
from collections import Counter

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
from torchvision import models, transforms
from PIL import Image
from tqdm import tqdm
from sklearn.metrics import f1_score

# =========================================================
# CONFIG (LOCKED)
# =========================================================
CSV_PATH = "/home/wi/Avinash_Works/Auto_Annotation/data/train_merged.csv"
IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/cropped_by_colour_flat"
CKPT_DIR = "/home/wi/Avinash_Works/Auto_Annotation/checkpoints_colour"

MAX_SAMPLES_PER_CLASS = 3500
IMG_SIZE = 160                  # ⬅ smaller is better for color
BATCH_SIZE = 64
EPOCHS = 30
LR = 3e-4
WEIGHT_DECAY = 1e-4             # L2
VAL_SPLIT = 0.15
NUM_WORKERS = 4
SEED = 42

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
os.makedirs(CKPT_DIR, exist_ok=True)

random.seed(SEED)
torch.manual_seed(SEED)

# =========================================================
# LOAD & NORMALIZE CSV
# =========================================================
raw_df = pd.read_csv(CSV_PATH)

if "image_path" in raw_df.columns:
    raw_df["fname"] = raw_df["image_path"].apply(os.path.basename)
elif "fname" not in raw_df.columns:
    raise ValueError("CSV must contain 'image_path' or 'fname'")

df = raw_df[["fname", "label"]].copy()

# =========================================================
# BALANCE (CAP DOMINANT CLASSES)
# =========================================================
balanced = []
for label, g in df.groupby("label"):
    balanced.append(g.sample(min(len(g), MAX_SAMPLES_PER_CLASS), random_state=SEED))

df = pd.concat(balanced).sample(frac=1, random_state=SEED).reset_index(drop=True)

print("Class distribution after cap:")
print(df["label"].value_counts())

classes = sorted(df["label"].unique())
class_to_idx = {c: i for i, c in enumerate(classes)}
num_classes = len(classes)

# =========================================================
# DATASET
# =========================================================
class ColorDataset(Dataset):
    def __init__(self, dataframe, image_dir, transform):
        self.df = dataframe.reset_index(drop=True)
        self.image_dir = image_dir
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img = Image.open(os.path.join(self.image_dir, row["fname"])).convert("RGB")
        img = self.transform(img)
        label = class_to_idx[row["label"]]
        return img, label

# =========================================================
# TRANSFORMS (COLOR-SAFE)
# =========================================================
train_tf = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(brightness=0.1, contrast=0.1),  # ⬅ conservative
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
full_ds = ColorDataset(df, IMAGE_DIR, train_tf)

val_size = int(len(full_ds) * VAL_SPLIT)
train_size = len(full_ds) - val_size

train_ds, val_ds = random_split(
    full_ds,
    [train_size, val_size],
    generator=torch.Generator().manual_seed(SEED)
)
val_ds.dataset.transform = val_tf

train_loader = DataLoader(train_ds, BATCH_SIZE, shuffle=True,
                          num_workers=NUM_WORKERS, pin_memory=True)
val_loader = DataLoader(val_ds, BATCH_SIZE, shuffle=False,
                        num_workers=NUM_WORKERS, pin_memory=True)

# =========================================================
# MODEL — RESNET18 (FROZEN BACKBONE)
# =========================================================
model = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)

for name, p in model.named_parameters():
    if not name.startswith("layer4") and not name.startswith("fc"):
        p.requires_grad = False

model.fc = nn.Linear(model.fc.in_features, num_classes)
model = model.to(DEVICE)

# =========================================================
# LOSS & OPTIMIZER
# =========================================================
criterion = nn.CrossEntropyLoss()
optimizer = optim.AdamW(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LR,
    weight_decay=WEIGHT_DECAY
)

# =========================================================
# TRAIN LOOP (BEST = MACRO F1)
# =========================================================
best_f1 = 0.0

for epoch in range(1, EPOCHS + 1):
    # -------- TRAIN --------
    model.train()
    for x, y in tqdm(train_loader, desc=f"Epoch {epoch}/{EPOCHS} [Train]"):
        x, y = x.to(DEVICE), y.to(DEVICE)
        loss = criterion(model(x), y)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

    # -------- VALIDATE --------
    model.eval()
    all_p, all_y = [], []

    with torch.no_grad():
        for x, y in tqdm(val_loader, desc=f"Epoch {epoch}/{EPOCHS} [Val]"):
            x, y = x.to(DEVICE), y.to(DEVICE)
            p = model(x).argmax(1)
            all_p.extend(p.cpu().numpy())
            all_y.extend(y.cpu().numpy())

    macro_f1 = f1_score(all_y, all_p, average="macro")
    print(f"\nEpoch {epoch:02d} | Macro-F1: {macro_f1:.4f}")

    # -------- SAVE --------
    torch.save(model.state_dict(), os.path.join(CKPT_DIR, "last.pth"))
    torch.save(model.state_dict(), os.path.join(CKPT_DIR, f"epoch_{epoch:02d}.pth"))

    if macro_f1 > best_f1:
        best_f1 = macro_f1
        torch.save(model.state_dict(), os.path.join(CKPT_DIR, "best.pth"))
        print("✅ Saved BEST model")

print("\n🎉 Training finished (FINAL BASELINE)")
