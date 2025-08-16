import cv2
import requests
import os
import re
from datetime import datetime
from plate_utils import detect_plate

# Load image
image_path = "test_images/image.png"
frame = cv2.imread(image_path)

if frame is None:
    print(f"❌ Could not read image: {image_path}")
    exit()

plate_text, plate_img = detect_plate(frame)

if plate_text:
    # Remove all non-alphanumeric characters for filename safety
    safe_plate_text = re.sub(r'[^A-Za-z0-9]', '', plate_text)
    print(f"✅ Detected Plate: {plate_text}")

    # Save image
    os.makedirs("images", exist_ok=True)
    img_path = f"images/{safe_plate_text}.jpg"
    cv2.imwrite(img_path, plate_img)

    # Create entry time
    entry_time = datetime.now().isoformat()

    try:
        res = requests.post("http://localhost:3000/api/entry", json={
            "plate": plate_text,
            "imagePath": img_path,
            "entryTime": entry_time
        })
        print(res.json())
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to send request to backend: {e}")
else:
    print("❌ License plate not detected.")
