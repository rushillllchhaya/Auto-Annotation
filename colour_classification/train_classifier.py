import os
import math
import random
import pandas as pd
from PIL import Image

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms

# =========================================================
# CONFIG (MATCHES YOUR FINAL SETUP)
# =========================================================
RANDOM_SEED = 42

IMAGE_DIR = "/home/wi/Avinash_Works/Auto_Annotation/cropped_by_colour_flat"
TRAIN_CSV = "/home/wi/Avinash_Works/Auto_Annotation/data/train_tao.csv"
VAL_CSV   = "/home/wi/Avinash_Works/Auto_Annotation/data/val_tao.csv"

BATCH_SIZE = 32
NUM_EPOCHS = 80
IMG_SIZE = 224

LR_MIN = 5e-5
LR_MAX = 2e-2
SOFT_START = 0.15
ANNEALING = 0.8

L1_WEIGHT = 3e-5
NUM_WORKERS = 4          # keep modest for SSHFS
PIN_MEMORY = True

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# =========================================================
# REPRODUCIBILITY
# =========================================================
torch.manual_seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

# =========================================================
# CLASS-AWARE AUGMENTATION
# =========================================================
LIGHT_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(p=0.3),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

MEDIUM_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.ColorJitter(brightness=0.2, contrast=0.2),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

STRONG_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.ColorJitter(brightness=0.3, contrast=0.3),
    transforms.GaussianBlur(kernel_size=3, sigma=(0.1, 1.0)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

VAL_AUG = transforms.Compose([
    transforms.Resize((IMG_SIZE, IMG_SIZE)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

# =========================================================
# DATASET
# =========================================================
class CSVImageDataset(Dataset):
    def __init__(self, csv_path, image_dir, train=True):
        self.df = pd.read_csv(csv_path)
        self.image_dir = image_dir
        self.train = train

        self.classes = sorted(self.df["label"].unique())
        self.class_to_idx = {c: i for i, c in enumerate(self.classes)}

        # Based on your final distribution
        self.strong_classes = {"Mixed", "Grey", "Brown"}
        self.medium_classes = {"Red", "Green", "Yellow", "Silver"}

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        fname = row["fname"]
        label_name = row["label"]

        img_path = os.path.join(self.image_dir, fname)
        image = Image.open(img_path).convert("RGB")

        if self.train:
            if label_name in self.strong_classes:
                image = STRONG_AUG(image)
            elif label_name in self.medium_classes:
                image = MEDIUM_AUG(image)
            else:
                image = LIGHT_AUG(image)
        else:
            image = VAL_AUG(image)

        label = self.class_to_idx[label_name]
        return image, label

# =========================================================
# DATALOADERS
# =========================================================
train_ds = CSVImageDataset(TRAIN_CSV, IMAGE_DIR, train=True)
val_ds   = CSVImageDataset(VAL_CSV, IMAGE_DIR, train=False)

train_loader = DataLoader(
    train_ds,
    batch_size=BATCH_SIZE,
    shuffle=True,
    num_workers=NUM_WORKERS,
    pin_memory=PIN_MEMORY,
)

val_loader = DataLoader(
    val_ds,
    batch_size=BATCH_SIZE,
    shuffle=False,
    num_workers=NUM_WORKERS,
    pin_memory=PIN_MEMORY,
)

NUM_CLASSES = len(train_ds.classes)
print(f"Detected {NUM_CLASSES} classes:", train_ds.classes)

# =========================================================
# MODEL (RESNET-101)
# =========================================================
model = models.resnet101(weights=models.ResNet101_Weights.IMAGENET1K_V1)
model.fc = nn.Linear(model.fc.in_features, NUM_CLASSES)

# Freeze blocks 0–2 (stem + layer1–3)
for p in model.conv1.parameters():
    p.requires_grad = False
for p in model.layer1.parameters():
    p.requires_grad = False
for p in model.layer2.parameters():
    p.requires_grad = False
for p in model.layer3.parameters():
    p.requires_grad = False

model = model.to(DEVICE)

# =========================================================
# LOSS & OPTIMIZER
# =========================================================
criterion = nn.CrossEntropyLoss()

optimizer = optim.Adam(
    filter(lambda p: p.requires_grad, model.parameters()),
    lr=LR_MAX,
    betas=(0.9, 0.999),
    eps=1e-7,
)

# =========================================================
# LR SCHEDULER (SOFT-START + ANNEAL)
# =========================================================
def lr_scale(epoch):
    progress = epoch / NUM_EPOCHS
    if progress < SOFT_START:
        return progress / SOFT_START
    elif progress < ANNEALING:
        return 1.0
    else:
        decay = (progress - ANNEALING) / (1 - ANNEALING)
        return 0.5 * (1 + math.cos(math.pi * decay))

# =========================================================
# TRAIN / VALIDATE
# =========================================================
for epoch in range(NUM_EPOCHS):
    # ------------------ TRAIN ------------------
    model.train()
    running_loss = 0.0

    for images, labels in train_loader:
        images = images.to(DEVICE, non_blocking=True)
        labels = labels.to(DEVICE, non_blocking=True)

        logits = model(images)
        loss = criterion(logits, labels)

        # L1 regularization (pruning-friendly)
        l1_penalty = sum(p.abs().sum() for p in model.parameters())
        loss = loss + L1_WEIGHT * l1_penalty

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        running_loss += loss.item()

    # Update LR
    scale = lr_scale(epoch)
    lr = LR_MIN + scale * (LR_MAX - LR_MIN)
    for pg in optimizer.param_groups:
        pg["lr"] = lr

    # ------------------ VALIDATE ------------------
    model.eval()
    correct, total = 0, 0

    with torch.no_grad():
        for images, labels in val_loader:
            images = images.to(DEVICE, non_blocking=True)
            labels = labels.to(DEVICE, non_blocking=True)

            preds = model(images).argmax(dim=1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

    val_acc = 100.0 * correct / total

    print(
        f"Epoch [{epoch+1:03d}/{NUM_EPOCHS}] "
        f"Loss: {running_loss/len(train_loader):.4f} "
        f"Val Acc: {val_acc:.2f}% "
        f"LR: {lr:.6f}"
    )

    if (epoch + 1) % 10 == 0:
        ckpt = f"checkpoint_epoch_{epoch+1}.pth"
        torch.save(model.state_dict(), ckpt)
        print(f"Saved {ckpt}")
