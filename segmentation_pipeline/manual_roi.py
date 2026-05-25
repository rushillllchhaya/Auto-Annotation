import cv2
import os

# ==========================================
# CONFIGURATION
# ==========================================
# Format: (x, y, width, height)
MANUAL_ROIS = {
    "Umbergaum_1": (84, 0, 1656, 1200),   # Baseline from auto-detection. Probaly needs adjustment.
    "Umbergaum_2": (392, 1104, 147, 189)  # Baseline from auto-detection.
}

OUTPUT_DIR_NAME = "manual_roi_output"

# ==========================================
# SCRIPT
# ==========================================

def draw_manual_roi(image_path, output_path, roi):
    img = cv2.imread(image_path)
    if img is None:
        print(f"Failed to load: {image_path}")
        return

    x, y, w, h = roi
    
    # Draw rectangle (Green, thickness 3)
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 3)
    
    # Save output
    cv2.imwrite(output_path, img)
    print(f"Saved: {os.path.basename(output_path)}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, OUTPUT_DIR_NAME)
    os.makedirs(output_dir, exist_ok=True)
    
    for folder_name, roi in MANUAL_ROIS.items():
        input_dir = os.path.join(base_dir, folder_name)
        if not os.path.exists(input_dir):
            print(f"Directory not found: {input_dir}")
            continue
            
        print(f"Processing {folder_name} with ROI {roi}...")
        
        # Process sample of 5 images
        files = sorted([f for f in os.listdir(input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        
        for f in files[:5]:
            draw_manual_roi(
                os.path.join(input_dir, f), 
                os.path.join(output_dir, f"{folder_name}_{f}"),
                roi
            )

if __name__ == "__main__":
    main()
