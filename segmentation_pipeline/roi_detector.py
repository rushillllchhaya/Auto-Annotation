import cv2
import os
import numpy as np

def detect_green_conveyor(image_path, output_path):
    # Load image
    img = cv2.imread(image_path)
    if img is None:
        print(f"Failed to load: {image_path}")
        return

    # Convert to HSV
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # Define range for green color
    # Adjust these values if needed. Standard green is around 60.
    # Allow a broad range for "conveyor belt green"
    lower_green = np.array([35, 40, 40])
    upper_green = np.array([85, 255, 255])

    # Threshold the HSV image to get only green colors
    mask = cv2.inRange(hsv, lower_green, upper_green)

    # Find contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        # Find likely the largest contour, assuming the belt is a significant part
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Get bounding box
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # Draw rectangle
        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 2)
        
        # Save output
        cv2.imwrite(output_path, img)
        print(f"Processed: {os.path.basename(image_path)}")
    else:
        print(f"No green detected in: {os.path.basename(image_path)}")

def main():
    base_dir = __file__.replace("roi_detector.py", "")
    if not base_dir: base_dir = "."
    
    dirs = ["Umbergaum_1", "Umbergaum_2"]
    output_dir = os.path.join(base_dir, "roi_output")
    os.makedirs(output_dir, exist_ok=True)
    
    for d in dirs:
        input_dir = os.path.join(base_dir, d)
        if not os.path.exists(input_dir):
            print(f"Directory not found: {input_dir}")
            continue
            
        print(f"Processing directory: {d}")
        # Process first 5 images as a sample
        files = sorted([f for f in os.listdir(input_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        
        for f in files[:5]:
            detect_green_conveyor(os.path.join(input_dir, f), os.path.join(output_dir, f"{d}_{f}"))

if __name__ == "__main__":
    main()
