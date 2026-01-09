import cv2
import os
import numpy as np

INPUT_FOLDER = "input-images"
OUTPUT_FOLDER = "task_1_output"

def ensure_output_dir():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

def get_image_pairs(folder):
    files = os.listdir(folder)
    files_lower = [f.lower() for f in files]
    image_pairs = []
    for f in files:
        if f.lower().endswith(".jpg") and "_t.jpg" in f.lower():
            base = f.rsplit('_T', 1)[0]  # Get the base name before _T
            after_name = base + "_Z.JPG"
            # Find the actual file name with correct case
            after_actual = next((ff for ff in files if ff.lower() == after_name.lower()), None)
            if after_actual:
                image_pairs.append((f, after_actual))
    return image_pairs

def highlight_differences(before_path, after_path, output_path):
    before = cv2.imread(before_path)
    after = cv2.imread(after_path)

    # Ensure both images are the same size
    if before.shape != after.shape:
        after = cv2.resize(after, (before.shape[1], before.shape[0]))

    # Convert to grayscale
    gray_before = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY)
    gray_after = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian blur to reduce noise
    gray_before = cv2.GaussianBlur(gray_before, (5, 5), 0)
    gray_after = cv2.GaussianBlur(gray_after, (5, 5), 0)

    # Compute absolute difference
    diff = cv2.absdiff(gray_before, gray_after)

    # Enhanced thresholding with adaptive method
    thresh = cv2.adaptiveThreshold(diff, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

    # More aggressive morphological operations
    kernel = np.ones((7,7), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
    
    # Additional dilation to connect nearby components
    thresh = cv2.dilate(thresh, kernel, iterations=1)

    # Find contours of changes
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw bounding boxes around contours with more strict filtering
    annotated_after = after.copy()
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 1000:  # Increased minimum area threshold
            x, y, w, h = cv2.boundingRect(cnt)
            # Calculate aspect ratio and density
            aspect_ratio = float(w)/h
            rect_area = w * h
            extent = float(area)/rect_area
            
            # Filter based on shape characteristics
            if 0.2 < aspect_ratio < 5 and extent > 0.3:
                cv2.rectangle(annotated_after, (x, y), (x + w, y + h), (0, 0, 255), 2)

    # Save result
    cv2.imwrite(output_path, annotated_after)

def main():
    ensure_output_dir()
    pairs = get_image_pairs(INPUT_FOLDER)
    print(f"[INFO] Found {len(pairs)} image pairs.")

    for before_name, after_name in pairs:
        before_path = os.path.join(INPUT_FOLDER, before_name)
        after_path = os.path.join(INPUT_FOLDER, after_name)
        output_name = before_name.replace(".jpg", "~3.jpg")
        output_path = os.path.join(OUTPUT_FOLDER, output_name)

        highlight_differences(before_path, after_path, output_path)
        print(f"[INFO] Processed: {before_name} -> {output_name}")

if __name__ == "__main__":
    main()