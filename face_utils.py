# face_utils.py
import face_recognition
import numpy as np
import json
import os
import cv2
from config import ENCODINGS_DIR, IMAGES_DIR, USER_DATA, FACE_UPSAMPLES, NUM_JITTERS, MODEL


def save_face_encoding(user_id, image_path):
    try:
        # Load image with OpenCV for preprocessing
        image = cv2.imread(image_path)
        if image is None:
            return None

        # Convert to RGB (face_recognition uses RGB)
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Resize if too large
        height, width = rgb_image.shape[:2]
        if height > 1200 or width > 1200:
            scale = 1200 / max(height, width)
            rgb_image = cv2.resize(rgb_image, (0, 0), fx=scale, fy=scale)

        # Detect faces with improved parameters
        face_locations = face_recognition.face_locations(
            rgb_image,
            number_of_times_to_upsample=FACE_UPSAMPLES,
            model=MODEL
        )

        if not face_locations:
            return None

        # Get encodings with jittering
        encodings = face_recognition.face_encodings(
            rgb_image,
            known_face_locations=face_locations,
            num_jitters=NUM_JITTERS
        )

        if not encodings:
            return None

        # Save the first face found
        encoding = encodings[0]
        np.save(os.path.join(ENCODINGS_DIR, f"{user_id}.npy"), encoding)
        return encoding
    except Exception as e:
        print(f"Error processing image: {e}")
        return None


def load_all_encodings():
    encodings = {}
    for file in os.listdir(ENCODINGS_DIR):
        if file.endswith(".npy"):
            user_id = file.split('.')[0]
            encodings[user_id] = np.load(os.path.join(ENCODINGS_DIR, file))
    return encodings


def verify_face(unknown_encoding):
    known_encodings = load_all_encodings()
    results = {}

    for user_id, known_encoding in known_encodings.items():
        distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
        results[user_id] = distance

    return results


def save_user_data(user_id, user_info):
    data = {}
    if os.path.exists(USER_DATA):
        with open(USER_DATA, 'r') as f:
            data = json.load(f)

    data[user_id] = user_info

    with open(USER_DATA, 'w') as f:
        json.dump(data, f)


def get_user_info(user_id):
    if os.path.exists(USER_DATA):
        with open(USER_DATA, 'r') as f:
            data = json.load(f)
            return data.get(user_id, {})
    return {}