import os
import cv2
import json
import torch
import numpy as np
import argparse
from multiprocessing import Process, Queue, set_start_method
from typing import List, Dict, Any

# Check for SAM2 or Ultralytics
try:
    from sam2.build_sam import build_sam2
    from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator
    SAM2_AVAILABLE = True
except ImportError:
    SAM2_AVAILABLE = False

def mask_to_polygons(mask: np.ndarray, x_offset: int, y_offset: int) -> List[List[float]]:
    """
    Converts a binary mask to COCO polygon format, applying ROI offsets.
    """
    # Find contours
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    polygons = []
    
    for contour in contours:
        # Flatten and convert to list
        if len(contour) >= 3: # valid polygon
            # Apply offset to every point
            contour = contour.squeeze()
            if contour.ndim == 1: # Single point case
                continue
            
            # contour is [[x, y], ...]
            # Add offsets
            contour[:, 0] += x_offset
            contour[:, 1] += y_offset
            
            # Flatten to [x1, y1, x2, y2, ...]
            poly = contour.flatten().tolist()
            polygons.append(poly)
            
    return polygons

def sam_worker(task_q: Queue, result_q: Queue, roi: Dict[str, int], checkpoint: str, config: str, device: str):
    """
    Worker process to run SAM2 inference.
    """
    if not SAM2_AVAILABLE:
        print("SAM2 not installed. Worker exiting.")
        return

    # Load model (Each worker has its own copy - VRAM heavy!)
    print(f"Worker loading model... {device}")
    try:
        model = build_sam2(config, checkpoint, device=device)
        generator = SAM2AutomaticMaskGenerator(model)
    except Exception as e:
        print(f"Worker failed to load model: {e}")
        return

    x_roi, y_roi, w_roi, h_roi = roi.get("x", 0), roi.get("y", 0), roi.get("w", 0), roi.get("h", 0)
    # If using tuple from other format
    if w_roi == 0: # Try trying to unpack
        pass # Handle if needed

    while True:
        item = task_q.get()
        if item is None:
            break

        img_id, img_path = item
        
        try:
            img = cv2.imread(img_path)
            if img is None:
                continue
                
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

            # Crop Logic
            # Handle out of bounds
            h_img, w_img = rgb.shape[:2]
            x = max(0, x_roi)
            y = max(0, y_roi)
            w = min(w_roi, w_img - x)
            h = min(h_roi, h_img - y)
            
            roi_img = rgb[y:y+h, x:x+w]

            # Inference
            # masks is a list of dicts: segmentation (bool map), area, bbox, predicted_iou, etc.
            masks = generator.generate(roi_img)

            # Post-Process here to save pickling huge boolean arrays if we only need polygons?
            # Or send back raw data. Sending boolean arrays is okay for local queues.
            
            result_q.put((img_id, img_path, masks, (x, y)))
            
        except Exception as e:
            print(f"Error processing {img_path}: {e}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image_dir", required=True)
    parser.add_argument("--roi", nargs=4, type=int, metavar=('X','Y','W','H'), help="ROI x y w h", required=True)
    parser.add_argument("--checkpoint", default="sam2_hiera_large.pt")
    parser.add_argument("--config", default="sam2_hiera_l.yaml")
    parser.add_argument("--output", default="coco_output.json")
    parser.add_argument("--workers", type=int, default=1, help="Number of processes. Be careful with VRAM.")
    args = parser.parse_args()

    # ROI Dict
    roi = {"x": args.roi[0], "y": args.roi[1], "w": args.roi[2], "h": args.roi[3]}
    
    # Get Images
    if not os.path.exists(args.image_dir):
        print("Image dir not found")
        return
    images = sorted([f for f in os.listdir(args.image_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])

    # Multiprocessing Setup
    try:
        set_start_method('spawn')
    except RuntimeError:
        pass # Context already set

    task_q = Queue()
    result_q = Queue()
    workers = []

    print(f"Starting {args.workers} workers...")
    for _ in range(args.workers):
        p = Process(target=sam_worker, args=(task_q, result_q, roi, args.checkpoint, args.config, "cuda"))
        p.start()
        workers.append(p)

    # Feed Tasks
    for i, img in enumerate(images):
        task_q.put((i, os.path.join(args.image_dir, img)))

    for _ in workers:
        task_q.put(None)

    # COCO Structure
    coco = {
        "images": [],
        "annotations": [],
        "categories": [{"id": 1, "name": "object"}]
    }

    print(f"Processing {len(images)} images...")
    
    processed_count = 0
    ann_id = 1
    
    # Collect Results
    # We expect len(images) results if no errors, but workers might fail. 
    # Better to count results or use a barrier? 
    # Simple approach: Loop until all images processed or timeout. 
    # Since this is a simple script, we'll just loop expected range.
    
    for _ in range(len(images)):
        try:
            # Add timeout to avoid hanging forever
            data = result_q.get(timeout=600) # 10 min timeout per image
            img_id, path, masks, offset = data
            x_off, y_off = offset
            
            # Read image dims for COCO
            # Note: Reading image again in main process might be slow, can optimize by passing dims from worker
            img_chk = cv2.imread(path)
            h_img, w_img = img_chk.shape[:2]

            coco["images"].append({
                "id": img_id,
                "file_name": os.path.basename(path),
                "width": w_img,
                "height": h_img
            })

            for m in masks:
                # 1. Coordinate Correction - BBox
                # m['bbox'] is [x, y, w, h] relative to crop
                local_x, local_y, w, h = m["bbox"]
                global_x = local_x + x_off
                global_y = local_y + y_off
                
                # 2. Polygon Generation
                # m['segmentation'] is binary mask
                polygons = mask_to_polygons(m["segmentation"], x_off, y_off)
                
                if not polygons:
                    continue

                coco["annotations"].append({
                    "id": ann_id,
                    "image_id": img_id,
                    "category_id": 1,
                    "segmentation": polygons,
                    "area": float(m["area"]),
                    "bbox": [global_x, global_y, w, h],
                    "iscrowd": 0
                })
                ann_id += 1
            
            processed_count += 1
            if processed_count % 5 == 0:
                print(f"Processed {processed_count}/{len(images)}")
                
        except Exception as e:
            print(f"Error collecting result: {e}")
            break

    # Save
    with open(args.output, "w") as f:
        json.dump(coco, f, indent=2)
    print(f"COCO saved: {args.output}")

    # Cleanup
    for p in workers:
        p.join()

if __name__ == "__main__":
    main()
