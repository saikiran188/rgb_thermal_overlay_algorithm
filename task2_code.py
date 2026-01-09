import cv2
import os
import numpy as np

INPUT_FOLDER = "input-images"
OUTPUT_FOLDER = "task_2_output"

def ensure_output_dir():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

def get_image_pairs(folder):
    files = os.listdir(folder)
    files_lower = [f.lower() for f in files]
    image_pairs = []
    for f in files:
        if f.lower().endswith(".jpg") and "~2" not in f and "~3" not in f:
            base = f[:-4]  # remove .jpg
            after_name = base + "~2.jpg"
            # Find the actual file name with correct case
            after_actual = next((ff for ff in files if ff.lower() == after_name), None)
            if after_actual:
                image_pairs.append((f, after_actual))
    return image_pairs

def highlight_differences(before_path, after_path, output_path):
    before = cv2.imread(before_path)
    after = cv2.imread(after_path)

    # Convert to grayscale
    gray_before = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY)
    gray_after = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY)

    # Compute absolute difference
    diff = cv2.absdiff(gray_before, gray_after)

    # Thresholding to get binary mask
    _, thresh = cv2.threshold(diff, 30, 255, cv2.THRESH_BINARY)

    # Morphological ops to reduce noise
    kernel = np.ones((5,5), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)

    # Find contours of changes
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw bounding boxes around contours
    annotated_after = after.copy()
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 500:  # skip small changes/noise
            x, y, w, h = cv2.boundingRect(cnt)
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
