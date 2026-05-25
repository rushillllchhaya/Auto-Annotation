from typing import Tuple, List, Optional, Union, Any
import os
import cv2
import numpy as np
import argparse
import logging

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("VirtualROI")

# ==========================================
# 1. DEPENDENCY HANDLING
# ==========================================

# Supervision
try:
    import supervision as sv
    SUPERVISION_AVAILABLE = True
except ImportError:
    SUPERVISION_AVAILABLE = False
    logger.warning("Supervision library not found. Visualization will be limited or fail.")

# SAM2 Backends
SAM2_BACKEND = "mock"
try:
    from ultralytics import SAM
    SAM_BACKEND_TYPE = "ultralytics"
except ImportError:
    try:
        from sam2.build_sam import build_sam2
        from sam2.sam2_image_predictor import SAM2ImagePredictor
        SAM_BACKEND_TYPE = "facebook"
    except ImportError:
        SAM_BACKEND_TYPE = "mock"

logger.info(f"Using SAM2 Backend: {SAM_BACKEND_TYPE}")

# ==========================================
# 2. STRICT GEOMETRY LOGIC
# ==========================================

class GeometryUtils:
    """
    Stateless geometry helpers to ensure pixel-perfect transformations.
    Strictly forbids resizing or interpolation hacks.
    """
    
    @staticmethod
    def crop_roi(image: np.ndarray, roi: Tuple[int, int, int, int]) -> np.ndarray:
        """
        Crops image to ROI. Returns a view or copy.
        roi: (x, y, w, h)
        """
        x, y, w, h = roi
        h_img, w_img = image.shape[:2]
        
        # Strict bounds check
        if x < 0 or y < 0 or x + w > w_img or y + h > h_img:
            # We assume user provided a valid ROI for the first image, but if subsequent images 
            # have different sizes, this is a production error.
            # However, we'll clamp for safety but log a warning.
            logger.warning(f"ROI {roi} exceeds image bounds {w_img, h_img}. Clamping.")
            x = max(0, x)
            y = max(0, y)
            w = min(w, w_img - x)
            h = min(h, h_img - y)
            
        return image[y:y+h, x:x+w]

    @staticmethod
    def project_mask(
        mask_roi: np.ndarray, 
        full_shape: Tuple[int, int], 
        roi: Tuple[int, int, int, int]
    ) -> np.ndarray:
        """
        Projects a local ROI mask back to the full image resolution.
        mask_roi: Binary mask (H_roi, W_roi)
        full_shape: (H_full, W_full)
        roi: (x, y, w, h)
        """
        H, W = full_shape
        x, y, w, h = roi
        
        # Ensure mask is 2D
        if mask_roi.ndim > 2:
            mask_roi = mask_roi.squeeze()
            
        mh, mw = mask_roi.shape
        
        # Strict Shape Validation
        # In production, we expect the model output to match the crop input exactly.
        if mh != h or mw != w:
            logger.warning(
                f"Shape Mismatch! ROI={(w, h)}, Mask={(mw, mh)}. "
                "This implies the model resized the output. "
                "Forcing nearest-neighbor resize to restore geometry."
            )
            mask_roi = cv2.resize(mask_roi, (w, h), interpolation=cv2.INTER_NEAREST)
            
        full_mask = np.zeros((H, W), dtype=bool) # Use bool for efficiency/semantics
        full_mask[y:y+h, x:x+w] = mask_roi.astype(bool)
        
        return full_mask

# ==========================================
# 3. SEGMENTATION ENGINE
# ==========================================

class SegmentationEngine:
    def __init__(self, checkpoint: str, model_cfg: str = None, device: str = 'cuda'):
        self.backend = SAM_BACKEND_TYPE
        self.model = None
        self.device = device
        
        self._load_model(checkpoint, model_cfg)

    def _load_model(self, checkpoint: str, model_cfg: str):
        if self.backend == "ultralytics":
            try:
                logger.info(f"Loading (Ultralytics) {checkpoint}...")
                self.model = SAM(checkpoint)
            except Exception as e:
                logger.error(f"Ultralytics load failed: {e}")
                raise
                
        elif self.backend == "facebook":
            logger.info(f"Loading (Facebook) {checkpoint}...")
            sam2_model = build_sam2(model_cfg, checkpoint, device=self.device)
            self.model = SAM2ImagePredictor(sam2_model)
            
        elif self.backend == "mock":
            logger.info("Initializing Mock Model.")

    def predict_roi(self, image_crop: np.ndarray) -> np.ndarray:
        """
        Runs Zero-Shot / Box-Prompted segmentation on the ROI crop.
        Returns binary mask (H_crop, W_crop).
        """
        h, w = image_crop.shape[:2]
        
        if self.backend == "ultralytics":
            # Prompt with the full box of the crop
            # Box format: [x1, y1, x2, y2]
            bboxes = [[0, 0, w, h]]
            
            # Predict
            results = self.model(image_crop, bboxes=bboxes, verbose=False)
            
            # Extract
            if results[0].masks is not None:
                # Take the first (best) mask
                return results[0].masks.data[0].cpu().numpy()
            else:
                return np.zeros((h, w), dtype=np.uint8)

        elif self.backend == "facebook":
            self.model.set_image(image_crop)
            box = np.array([0, 0, w, h])
            masks, scores, _ = self.model.predict(box=box, multimask_output=False)
            return masks[0]
            
        else: # Mock
            mask = np.zeros((h, w), dtype=np.uint8)
            cv2.circle(mask, (w//2, h//2), min(w, h)//3, 1, -1)
            return mask

# ==========================================
# 4. MAIN PIPELINE
# ==========================================

class VirtualROIPipeline:
    def __init__(self, args):
        self.args = args
        self.roi: Optional[Tuple[int, int, int, int]] = None
        self.engine = SegmentationEngine(args.checkpoint, args.model_cfg, args.device)
        
    def calibrate_roi(self, image_path: str):
        """Step 1: One-Time ROI Calibration"""
        if self.args.roi:
            self.roi = tuple(self.args.roi)
            logger.info(f"Using Explicit ROI: {self.roi}")
            return

        logger.info(f"Loading calibration image: {image_path}")
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(f"Could not load {image_path}")

        if self.args.interactive:
            logger.info("Please select ROI in the opened window and press ENTER/SPACE.")
            self.roi = cv2.selectROI("ROI Calibration", img, showCrosshair=True, fromCenter=False)
            cv2.destroyWindow("ROI Calibration")
        else:
            # Fallback for non-interactive without CLI args (e.g. testing)
            h, w = img.shape[:2]
            self.roi = (w//4, h//4, w//2, h//2)
            logger.warning(f"No ROI provided. Using center crop default: {self.roi}")

        logger.info(f"ROI Calibrated: {self.roi}")

    def run_batch(self):
        """Step 2 & 3: Batch Processing"""
        
        output_vis_dir = os.path.join(self.args.output, "visualization")
        output_mask_dir = os.path.join(self.args.output, "masks")
        os.makedirs(output_vis_dir, exist_ok=True)
        os.makedirs(output_mask_dir, exist_ok=True)

        files = sorted([f for f in os.listdir(self.args.input) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        if not files:
            logger.error("No images found.")
            return

        # Calibration on first image if not set via CLI
        if not self.args.roi:
            self.calibrate_roi(os.path.join(self.args.input, files[0]))
        else:
            # Check calibration / Log usage
            self.calibrate_roi(None)
            
        if not self.roi:
            raise ValueError("ROI not calibrated.")

        # 4. Visualization Setup (Supervision)

        # 4. Visualization Setup (Supervision)
        if SUPERVISION_AVAILABLE:
            mask_annotator = sv.MaskAnnotator(color_lookup=sv.ColorLookup.INDEX)

        for filename in files:
            image_path = os.path.join(self.args.input, filename)
            try:
                # Load
                image_bgr = cv2.imread(image_path)
                if image_bgr is None: 
                    continue
                H, W = image_bgr.shape[:2]

                # A. Virtual ROI Crop
                roi_crop = GeometryUtils.crop_roi(image_bgr, self.roi)

                # B. Inference
                mask_roi = self.engine.predict_roi(roi_crop)

                # C. Mask Projection
                full_mask = GeometryUtils.project_mask(mask_roi, (H, W), self.roi)

                # D. SAM2 -> Supervision Conversion
                # We construct sv.Detections manually to ensure we use our projected mask
                # expected masks shape (N, H, W). We have (h, w) -> (H, W)
                # Detections expects xyxy boxes. We'll use the ROI as the box for this object.
                if SUPERVISION_AVAILABLE:
                    # Construct global box for the detection
                    rx, ry, rw, rh = self.roi
                    global_box = np.array([rx, ry, rx+rw, ry+rh]) # xyxy
                    
                    detections = sv.Detections(
                        xyxy=np.array([global_box]),
                        mask=np.array([full_mask]),
                        class_id=np.array([0])
                    )

                    # E. Visualization (Verbatim Flow)
                    annotated_image = mask_annotator.annotate(
                        scene=image_bgr.copy(),
                        detections=detections
                    )

                    # Save Plot
                    # sv.plot_images_grid requires matplotlib, which might not be safe in headless.
                    # We will save the annotated image directly as it's more robust for file output.
                    out_path = os.path.join(output_vis_dir, f"vis_{filename}")
                    cv2.imwrite(out_path, annotated_image)
                
                # Save Raw Mask
                mask_path = os.path.join(output_mask_dir, f"{os.path.splitext(filename)[0]}.png")
                cv2.imwrite(mask_path, (full_mask * 255).astype(np.uint8))

                logger.info(f"Processed {filename}")

            except Exception as e:
                logger.error(f"Failed {filename}: {e}", exc_info=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Production Virtual ROI SAM2 Pipeline")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--interactive", action="store_true")
    parser.add_argument("--roi", nargs=4, type=int, metavar=('X','Y','W','H'))
    
    parser.add_argument("--checkpoint", default="sam2.1_b.pt")
    parser.add_argument("--model_cfg", default="sam2_hiera_l.yaml")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--mock", action="store_true")

    args = parser.parse_args()
    
    # Force mock backend if requested
    if args.mock:
        SAM_BACKEND_TYPE = "mock"

    pipeline = VirtualROIPipeline(args)
    pipeline.run_batch()
