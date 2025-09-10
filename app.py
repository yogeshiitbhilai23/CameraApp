# app.py
from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import base64
from datetime import datetime
from config import REGISTERED_DIR, ENCODINGS_DIR, IMAGES_DIR, USER_DATA, THRESHOLD
from face_utils import save_face_encoding, verify_face, save_user_data, get_user_info
import face_recognition
import numpy as np
from PIL import Image
import io

app = Flask(__name__)

# Create directories
os.makedirs(REGISTERED_DIR, exist_ok=True)
os.makedirs(ENCODINGS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/verify")
def verify():
    return render_template("verify.html")


# ... existing imports ...

@app.route("/verify_user", methods=["POST"])
def verify_user():
    try:
        payload = request.get_json()
        image_b64 = payload.get("image")

        if not image_b64:
            return jsonify({"status": "error", "message": "No image data"}), 400

        # Process image with proper conversion
        try:
            # Extract base64 data
            header, encoded = image_b64.split(",", 1) if "," in image_b64 else ("", image_b64)
            image_data = base64.b64decode(encoded)

            # Convert to PIL Image
            image = Image.open(io.BytesIO(image_data))

            # Ensure proper format
            if image.mode == 'RGBA':
                # Remove alpha channel
                image = image.convert('RGB')
            elif image.mode not in ['RGB', 'L']:  # L is grayscale
                # Convert unsupported modes to RGB
                image = image.convert('RGB')

            # Convert to numpy array
            image_np = np.array(image)

            # If grayscale, convert to RGB (face_recognition requires RGB)
            if len(image_np.shape) == 2:
                image_np = np.stack((image_np,) * 3, axis=-1)

        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"Image processing failed: {str(e)}"
            }), 400

        # Get face encoding
        try:
            face_encodings = face_recognition.face_encodings(image_np)
            if not face_encodings:
                return jsonify({
                    "status": "error",
                    "message": "No face detected. Ensure face is visible and well-lit."
                }), 400
        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"Face encoding failed: {str(e)}"
            }), 400

        # Compare with registered users
        try:
            results = verify_face(face_encodings[0])
            verified_users = []

            for user_id, distance in results.items():
                if distance <= THRESHOLD:
                    user_info = get_user_info(user_id)
                    verified_users.append({
                        "user_id": user_id,
                        "distance": float(distance),
                        "user_info": user_info
                    })

            # Sort by closest match
            verified_users.sort(key=lambda x: x["distance"])

            return jsonify({
                "status": "success",
                "matches": verified_users
            })
        except Exception as e:
            return jsonify({
                "status": "error",
                "message": f"Verification failed: {str(e)}"
            }), 500

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Server error: {str(e)}"
        }), 500


@app.route("/register_user", methods=["POST"])
def register_user():
    try:
        payload = request.get_json()
        image_b64 = payload.get("image")
        user_id = payload.get("user_id")
        user_info = payload.get("user_info", {})

        if not user_id or not image_b64:
            return jsonify({"status": "error", "message": "Missing data"}), 400

        # Save image
        try:
            image_data = base64.b64decode(image_b64.split(",")[1])
        except:
            return jsonify({"status": "error", "message": "Invalid image data"}), 400

        filename = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
        image_path = os.path.join(IMAGES_DIR, filename)

        # Save original image
        with open(image_path, "wb") as f:
            f.write(image_data)

        # Create a copy for face detection
        try:
            # Convert to PIL Image
            img = Image.open(io.BytesIO(image_data))

            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')

            # Save a copy for face processing
            img.save(image_path, "PNG")
        except Exception as e:
            print(f"Image processing error: {e}")
            return jsonify({"status": "error", "message": "Invalid image format"}), 400

        # Save face encoding
        encoding = save_face_encoding(user_id, image_path)
        if encoding is None:
            # Attempt to find faces using alternative method
            img_np = np.array(img)
            face_locations = face_recognition.face_locations(img_np)

            if not face_locations:
                return jsonify({
                    "status": "error",
                    "message": "No face detected. Please ensure face is visible and well-lit."
                }), 400
            else:
                return jsonify({
                    "status": "error",
                    "message": "Face detected but could not process. Please try again."
                }), 400

        # Save user data
        user_info["image_path"] = filename
        save_user_data(user_id, user_info)

        return jsonify({"status": "success", "user_id": user_id})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/images/<path:filename>")
def serve_image(filename):
    return send_from_directory(IMAGES_DIR, filename)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
