import cv2
import os
import json

def select_roi_for_folder(folder_path):
    # Find first image
    images = sorted([f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    if not images:
        print(f"No images found in {folder_path}")
        return None
    
    img_path = os.path.join(folder_path, images[0])
    img = cv2.imread(img_path)
    
    if img is None:
        print(f"Could not read {img_path}")
        return None
        
    print(f"Opening selector for {folder_path}. Draw a box using your mouse.")
    print("Press SPACE or ENTER to confirm selection.")
    print("Press c to cancel selection (and keep previous/skip).")
    
    # allow the user to select the ROI
    # fromCenter=False, showCrosshair=True
    roi = cv2.selectROI(f"Select ROI for {os.path.basename(folder_path)}", img, fromCenter=False, showCrosshair=True)
    
    # cv2.selectROI returns (x, y, w, h). If cancelled it returns (0,0,0,0)
    cv2.destroyAllWindows()
    
    if roi != (0, 0, 0, 0):
        # Verification step
        x, y, w, h = roi
        if w > 0 and h > 0:
            cropped = img[y:y+h, x:x+w]
            cv2.imshow(f"Cropped ROI: {os.path.basename(folder_path)}", cropped)
            print("Showing cropped ROI. Press any key to continue...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            
    return roi

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    folders = ["Umbergaum_1", "Umbergaum_2"]
    
    results = {}
    
    print("Instructions:")
    print("1. A window will pop up showing the first image of the folder.")
    print("2. Use your mouse to click and drag a rectangle around the Conveyor Belt.")
    print("3. Press SPACE or ENTER to confirm.")
    print("4. Press 'c' to cancel/skip.")
    print("-" * 30)

    for folder in folders:
        full_path = os.path.join(base_dir, folder)
        if not os.path.exists(full_path):
            continue
            
        roi = select_roi_for_folder(full_path)
        if roi and roi != (0,0,0,0):
            print(f"Selected ROI for {folder}: {roi}")
            results[folder] = roi
            
            print("Showing cropped ROI. Press any key to continue...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()

            # Ask for confirmation
            response = input(f"Do you want to apply this ROI to all images in {folder}? (y/n): ")
            if response.lower().startswith('y'):
                print(f"Applying ROI to all images in {folder}...")
                output_folder = os.path.join(base_dir, f"{folder}_cropped")
                os.makedirs(output_folder, exist_ok=True)
                
                # ... existing cropping logic ...
                images = sorted([f for f in os.listdir(full_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
                
                count = 0
                for img_name in images:
                    src_path = os.path.join(full_path, img_name)
                    dst_path = os.path.join(output_folder, img_name)
                    
                    img = cv2.imread(src_path)
                    if img is None: continue
                    
                    if w > 0 and h > 0:
                        cropped = img[y:y+h, x:x+w]
                        cv2.imwrite(dst_path, cropped)
                        count += 1
                
                print(f"Successfully cropped {count} images to {output_folder}")
            else:
                print("Operation cancelled for this folder.")
            
        else:
            print(f"Skipped {folder}")
            
    # Save results
    output_file = os.path.join(base_dir, "roi_config.json")
    with open(output_file, "w") as f:
        json.dump(results, f, indent=4)
        
    print("-" * 30)
    print(f"Selections saved to {output_file}")
    print("You can now ask the assistant to use these coordinates.")

if __name__ == "__main__":
    main()
