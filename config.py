# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REGISTERED_DIR = os.path.join(BASE_DIR, 'registered_users')
ENCODINGS_DIR = os.path.join(REGISTERED_DIR, 'encodings')
IMAGES_DIR = os.path.join(REGISTERED_DIR, 'images')
USER_DATA = os.path.join(REGISTERED_DIR, 'user_data.json')

# Face recognition parameters
THRESHOLD = 0.6
FACE_UPSAMPLES = 2  # Increase for better detection of small faces
NUM_JITTERS = 5     # More jitters improve accuracy
MODEL = "cnn"        # Use CNN model for better accuracy (if available)