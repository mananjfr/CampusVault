import cv2
import face_recognition
import pickle
from pathlib import Path
import numpy as np

# Setup paths
TRAINING_PATH = Path("training")
ENCODINGS_PATH = Path("output/encodings.pkl")

# Ensure directories exist
Path("output").mkdir(exist_ok=True)

if not TRAINING_PATH.exists():
    print(f"ERROR: '{TRAINING_PATH}' folder not found.")
    exit()

names = []
encodings = []

print("Scanning 'training' folder...")

files_processed = 0

for filepath in TRAINING_PATH.glob("*/*"):
    # Skip hidden files
    if filepath.name.startswith('.'): continue 
    
    # Get the person's name from the folder name
    name = filepath.parent.name
    print(f"  [PROCESSING] {name} | File: {filepath.name}")
    
    try:
        # 1. Load using OpenCV (Robust loader)
        # str(filepath) is needed because cv2 doesn't like Path objects on some versions
        img_bgr = cv2.imread(str(filepath))
        
        if img_bgr is None:
            print(f"    -> ERROR: Could not load image. File might be corrupt.")
            continue

        # 2. Convert from BGR (OpenCV default) to RGB (Face_recognition standard)
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        
        # 3. Detect faces
        # We assume the photo has one clear face.
        face_locations = face_recognition.face_locations(img_rgb, model="hog")
        face_encs = face_recognition.face_encodings(img_rgb, face_locations)
        
        if face_encs:
            encodings.append(face_encs[0])
            names.append(name)
            files_processed += 1
            print(f"    -> Success: Face encoded.")
        else:
            print(f"    -> WARNING: No face found in this photo.")
            
    except Exception as e:
        print(f"    -> ERROR: {e}")

# Save the result
if files_processed == 0:
    print("\nFAILED: No valid faces were encoded.")
else:
    data = {"names": names, "encodings": encodings}
    with ENCODINGS_PATH.open(mode="wb") as f:
        pickle.dump(data, f)
    print(f"\nTraining Complete. Data saved to {ENCODINGS_PATH}")