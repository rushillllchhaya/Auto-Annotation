import os
import math
import random
import sys
import pandas as pd
from PIL import Image

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms

# =========================================================
# HARD GPU REQUIREMENT (FAIL FAST)
# =========================================================
if not torch.cuda.is_available():
    print("❌ CUDA NOT AVAILABLE — GPU REQUIRED")
    sys.exit(1)

DEVICE = torch.device("cuda:0")
torch.backends.cudnn.benchmark = True

# =========================================================
# CONFIG
# =========================================================
RANDOM_SEED = 42

IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/cropped_by_colour_flat"
TRAIN_CSV = "/home/wi/Avinash_Works/Auto_Annotation/data/train_tao.csv"
VAL_CSV   = "/home/wi/Avinash_Works/Auto_Annotation/data/val_tao.csv"

BATCH_SIZE = 16
NUM_EPOCHS = 80
IMG_SIZE = 224

LR_MIN = 5e-5
LR_MAX = 2e-2
SOFT_START = 0.15
ANNEALING = 0.8

L1_WEIGHT = 3e-5
NUM_WORKERS = 4          # CPU only
PIN_MEMORY = True

# =========================================================
# REPRODUCIBILITY
# =========================================================
torch.manual_seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

# =========================================================
# AUGMENTATION (CPU ONLY)
# =========================================================
NORMALIZE = transforms.Normalize(
    mean=[0.485, 0.456, 0.406],
    std=[0.229, 0.224, 0.225],
)

LIGHT_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(0.3),
    transforms.ToTensor(),
    NORMALIZE,
])

MEDIUM_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(0.5),
    transforms.ColorJitter(0.2, 0.2),
    transforms.ToTensor(),
    NORMALIZE,
])

STRONG_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(0.5),
    transforms.ColorJitter(0.3, 0.3),
    transforms.GaussianBlur(3, sigma=(0.1, 1.0)),
    transforms.ToTensor(),
    NORMALIZE,
])

VAL_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    NORMALIZE,
])

# =========================================================
# DATASET (CPU)
# =========================================================
class CSVImageDataset(Dataset):
    def __init__(self, csv_path, image_dir, train=True):
        self.df = pd.read_csv(csv_path)
        self.image_dir = image_dir
        self.train = train

        self.classes = sorted(self.df["label"].unique())
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}

        self.strong_classes = {"Mixed", "Grey", "Brown"}
        self.medium_classes = {"Red", "Green", "Yellow", "Silver"}

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = os.path.join(self.image_dir, row["fname"])
        label = self.class_to_idx[row["label"]]

        image = Image.open(img_path).convert("RGB")

        if self.train:
            if row["label"] in self.strong_classes:
                image = STRONG_AUG(image)
            elif row["label"] in self.medium_classes:
                image = MEDIUM_AUG(image)
            else:
                image = LIGHT_AUG(image)
        else:
            image = VAL_AUG(image)

        return image, label

# =========================================================
# DATALOADERS (CPU)
# =========================================================
train_ds = CSVImageDataset(TRAIN_CSV, IMAGE_DIR, train=True)
val_ds   = CSVImageDataset(VAL_CSV, IMAGE_DIR, train=False)

train_loader = DataLoader(
    train_ds,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=NUM_WORKERS,
    pin_memory=PIN_MEMORY,
    persistent_workers=True,
)

val_loader = DataLoader(
    val_ds,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=NUM_WORKERS,
    pin_memory=PIN_MEMORY,
    persistent_workers=True,
)

NUM_CLASSES = len(train_ds.classes)
print(f"✅ Classes ({NUM_CLASSES}): {train_ds.classes}")
print("🚀 Using GPU:", torch.cuda.get_device_name(0))

# =========================================================
# MODEL — RESNET-50 (GPU)
# =========================================================
model = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V2)
model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)
model = model.to(DEVICE)

# Freeze early layers (recommended)
for name, param in model.named_parameters():
    if any(name.startswith(k) for k in ["conv1", "layer1", "layer2"]):
        param.requires_grad = False

# =========================================================
# LOSS & OPTIMIZER (GPU)
# =========================================================
criterion = nn.CrossEntropyLoss().to(DEVICE)

optimizer = optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LR_MAX,
    betas=(0.9, 0.999),
    eps=1e-7,
)

# =========================================================
# LR SCHEDULER
# =========================================================
def lr_scale(epoch):
    p = epoch / NUM_EPOCHS
    if p < SOFT_START:
        return p / SOFT_START
    if p < ANNEALING:
        return 1.0
    d = (p - ANNEALING) / (1 - ANNEALING)
    return 0.5 * (1 + math.cos(math.pi * d))

# =========================================================
# TRAINING LOOP (GPU)
# =========================================================
for epoch in range(NUM_EPOCHS):
    print(f"\n🚀 Epoch {epoch+1}/{NUM_EPOCHS}")

    model.train()
    total_loss = 0.0

    for images, labels in train_loader:
        images = images.to(DEVICE, non_blocking=True)
        labels = labels.to(DEVICE, non_blocking=True)

        logits = model(images)
        loss = criterion(logits, labels)

        # L1 regularization after warmup
        if epoch >= 5:
            l1 = sum(p.abs().sum() for p in model.parameters())
            loss = loss + L1_WEIGHT * l1

        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

    # Update LR
    lr = LR_MIN + lr_scale(epoch) * (LR_MAX - LR_MIN)
    for g in optimizer.param_groups:
        g["lr"] = lr

    # ---------------- VALIDATION ----------------
    model.eval()
    correct = total = 0

    with torch.no_grad():
        for images, labels in val_loader:
            images = images.to(DEVICE, non_blocking=True)
            labels = labels.to(DEVICE, non_blocking=True)
            preds = model(images).argmax(dim=1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

    acc = 100.0 * correct / total
    print(f"Loss: {total_loss/len(train_loader):.4f} | Val Acc: {acc:.2f}% | LR: {lr:.6f}")

    if (epoch + 1) % 10 == 0:
        torch.save(model.state_dict(), f"checkpoint_epoch_{epoch+1}.pth")
        print("💾 Checkpoint saved")
