#!/usr/bin/env bash
set -euo pipefail

# -------- CONFIG ----------
VENV_NAME="sam2_auto_annotate"
VENV_DIR="$HOME/$VENV_NAME"
REPO_DIR="$HOME/Avinash_Works/segment-anything-2"   # change if repo is elsewhere
CHECKPOINT_DIR="$HOME/checkpoints"
PYTHON_BIN="python3.10"   # ensure python3.10 is installed
CUDA_WHEEL_INDEX="https://download.pytorch.org/whl/cu121"
TORCH_VERSION="2.4.1"
# --------------------------

echo
echo ">>> 1) Ensure python3.10 is available"
if ! command -v $PYTHON_BIN >/dev/null 2>&1; then
  echo "python3.10 not found. On Ubuntu you can install it with:"
  echo "  sudo apt update && sudo apt install -y python3.10 python3.10-venv python3.10-dev"
  echo "After installing, re-run this script."
  exit 1
fi
echo "Found $($PYTHON_BIN --version)"

echo
echo ">>> 2) Remove old venv (if exists) and create a fresh one at: $VENV_DIR"
if [ -d "$VENV_DIR" ]; then
  echo "Removing existing venv at $VENV_DIR"
  rm -rf "$VENV_DIR"
fi
$PYTHON_BIN -m venv "$VENV_DIR"
echo "Created venv."

echo
echo ">>> 3) Activate venv and upgrade build tooling"
# shellcheck disable=SC1090
source "$VENV_DIR/bin/activate"
python -m pip install --upgrade pip setuptools wheel

echo
echo ">>> 4) Install PyTorch (CUDA 12.x compatible using cu121 wheel)"
echo "Installing torch==${TORCH_VERSION} (cu121). If you have a different CUDA, adjust accordingly."
pip install "torch==${TORCH_VERSION}" torchvision torchaudio --index-url "${CUDA_WHEEL_INDEX}"

echo
echo ">>> 5) Clone SAM-2 repo if missing"
if [ ! -d "$REPO_DIR" ]; then
  echo "Cloning SAM-2 repo into $REPO_DIR"
  git clone https://github.com/facebookresearch/segment-anything-2.git "$REPO_DIR"
else
  echo "SAM-2 repo already exists at $REPO_DIR"
fi

echo
echo ">>> 6) Install SAM-2 in editable mode (no-build-isolation, no-deps) and skip CUDA extension"
cd "$REPO_DIR"
# use env SAM2_BUILD_CUDA=0 to skip building the optional CUDA extension
SAM2_BUILD_CUDA=0 pip install -e . --no-build-isolation --no-deps

echo
echo ">>> 7) Install helper libraries for pipeline"
pip install supervision boto3 opencv-python-headless pycocotools cvat-manifest-builder

echo
echo ">>> 8) Create checkpoints folder (user should download weights manually or with wget)"
mkdir -p "$CHECKPOINT_DIR"
echo "Please download SAM2 checkpoints into $CHECKPOINT_DIR (e.g. sam2_hiera_large.pt). Example wget commands:"
echo "  wget -P $CHECKPOINT_DIR https://dl.fbaipublicfiles.com/segment_anything_2/072824/sam2_hiera_large.pt"
echo
echo ">>> 9) Done. To activate venv later:"
echo "  source $VENV_DIR/bin/activate"
echo
echo ">>> QUICK VERIFY (run after activating venv):"
echo "  python - <<'PY'\nfrom sam2.build_sam import build_sam2\nimport torch\nprint('torch', torch.__version__, 'cuda available', torch.cuda.is_available())\ntry:\n  m=build_sam2('sam2_hiera_l.yaml', '$CHECKPOINT_DIR/sam2_hiera_large.pt', device='cuda')\n  print('SAM2 loaded ok')\nexcept Exception as e:\n  print('SAM2 load warning:', e)\nPY"
echo
echo "Installation finished."
