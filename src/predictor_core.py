"""Shared inference core for DeepGuard.

Uses the same RGB conversion, 224x224 resize, float32 input and
REAL-probability threshold as the validated Streamlit predictor.
"""
from pathlib import Path
import os

import cv2
import numpy as np
import tensorflow as tf

ROOT_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = Path(os.environ.get(
    "DEEPGUARD_MODEL_PATH",
    str(ROOT_DIR / "models" / "deepfake_efficientnet_100k_best.keras"),
))
IMAGE_SIZE = (224, 224)
THRESHOLD = 0.48

_model = None


def get_model():
    global _model
    if _model is None:
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Model file not found at {MODEL_PATH}. "
                "Set DEEPGUARD_MODEL_PATH to the model file location."
            )
        _model = tf.keras.models.load_model(str(MODEL_PATH), compile=False)
    return _model


def predict_bytes(image_bytes: bytes) -> dict:
    if not image_bytes:
        raise ValueError("The uploaded image is empty.")

    buffer = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(buffer, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Could not decode this image. Upload JPG, JPEG, PNG or WEBP.")

    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    image = cv2.resize(image, IMAGE_SIZE)
    image = image.astype(np.float32)
    image = np.expand_dims(image, axis=0)

    prediction = get_model().predict(image, verbose=0)
    real_probability = float(np.clip(prediction[0][0], 0.0, 1.0))
    fake_probability = 1.0 - real_probability

    if real_probability >= THRESHOLD:
        result = "REAL"
        confidence = real_probability
    else:
        result = "DEEPFAKE"
        confidence = fake_probability

    return {
        "result": result,
        "real_probability": real_probability,
        "fake_probability": fake_probability,
        "confidence": confidence,
        "threshold": THRESHOLD,
    }
