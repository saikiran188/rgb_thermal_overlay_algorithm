import cv2
import numpy as np
import pyautogui

# Set the screen resolution
screen_size = (1920, 1080)  # change this to match your screen

# Define the codec and create VideoWriter object
fourcc = cv2.VideoWriter_fourcc(*"XVID")
out = cv2.VideoWriter("screen_record.avi", fourcc, 20.0, screen_size)

print("[INFO] Recording started... Press Ctrl+C to stop.")

try:
    while True:
        # Take a screenshot using pyautogui
        img = pyautogui.screenshot()

        # Convert the screenshot to a numpy array
        frame = np.array(img)

        # Convert colors from RGB to BGR (for OpenCV)
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        # Write the frame
        out.write(frame)

except KeyboardInterrupt:
    print("[INFO] Recording stopped.")

# Release the file
out.release()
cv2.destroyAllWindows()
