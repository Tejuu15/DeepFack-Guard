"""
Production DeepFake Image Prediction
=====================================

Production model:
    models/deepfake_efficientnet_100k_best.keras

Production threshold:
    REAL probability >= 0.48 -> REAL
    REAL probability <  0.48 -> DEEPFAKE

Important:
    The model output represents the probability that the image is REAL.
"""

import os
import sys
import cv2
import numpy as np
import tensorflow as tf


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "models",
    "deepfake_efficientnet_100k_best.keras"
)

IMAGE_SIZE = (224, 224)

# Locked production threshold.
THRESHOLD = 0.48


# ============================================================
# LOAD MODEL
# ============================================================

print("Loading DeepFake detection model...")

try:
    model = tf.keras.models.load_model(
        MODEL_PATH,
        compile=False
    )

    print("Model loaded successfully.")

except Exception as error:

    print("ERROR: Could not load model.")
    print(error)

    model = None


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def preprocess_image(image_path):
    """
    Load and preprocess an image for EfficientNet-B0.

    Returns:
        numpy array with shape (1, 224, 224, 3)
    """

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError(
            f"Could not read image: {image_path}"
        )

    # OpenCV loads images as BGR.
    # Convert to RGB because the model expects RGB.
    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    # Resize to model input size.
    image = cv2.resize(
        image,
        IMAGE_SIZE
    )

    # Keep the same preprocessing used during
    # our validated model testing.
    image = image.astype(
        np.float32
    )

    # Add batch dimension.
    image = np.expand_dims(
        image,
        axis=0
    )

    return image


# ============================================================
# PREDICTION FUNCTION
# ============================================================

def predict_image(image_path):
    """
    Predict whether an image is REAL or DEEPFAKE.

    Returns a dictionary containing:

        result
        real_probability
        fake_probability
        confidence
        threshold
    """

    if model is None:
        raise RuntimeError(
            "Model is not loaded."
        )

    if not os.path.isfile(image_path):
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    # Preprocess image.
    image = preprocess_image(
        image_path
    )

    # Get model output.
    prediction = model.predict(
        image,
        verbose=0
    )

    # The model output is the REAL probability.
    real_probability = float(
        prediction[0][0]
    )

    # Keep probability inside valid range.
    real_probability = max(
        0.0,
        min(1.0, real_probability)
    )

    fake_probability = (
        1.0 - real_probability
    )

    # Apply locked production threshold.
    if real_probability >= THRESHOLD:

        result = "REAL"

        # Confidence corresponds to predicted class.
        confidence = real_probability

    else:

        result = "DEEPFAKE"

        confidence = fake_probability

    return {
        "result": result,

        "real_probability": real_probability,

        "fake_probability": fake_probability,

        "confidence": confidence,

        "threshold": THRESHOLD
    }


# ============================================================
# COMMAND-LINE OUTPUT
# ============================================================

def print_prediction(
    image_path,
    prediction
):
    """
    Display prediction in a clean format.
    """

    real_probability = (
        prediction["real_probability"]
    )

    fake_probability = (
        prediction["fake_probability"]
    )

    confidence = (
        prediction["confidence"]
    )

    result = prediction["result"]

    print()
    print("=" * 60)
    print("REAL-TIME DEEPFAKE DETECTION")
    print("=" * 60)

    print()
    print(
        f"Image      : {image_path}"
    )

    print(
        f"Result     : {result}"
    )

    print(
        f"Confidence : {confidence * 100:.2f}%"
    )

    print()

    print(
        f"REAL       : {real_probability * 100:.2f}%"
    )

    print(
        f"DEEPFAKE   : {fake_probability * 100:.2f}%"
    )

    print()

    print(
        f"Threshold  : {THRESHOLD:.2f}"
    )

    print(
        "Rule       : REAL probability >= "
        f"{THRESHOLD:.2f} -> REAL"
    )

    print(
        "             REAL probability <  "
        f"{THRESHOLD:.2f} -> DEEPFAKE"
    )

    print()
    print("=" * 60)


# ============================================================
# MAIN PROGRAM
# ============================================================

if __name__ == "__main__":

    # Check command-line argument.
    if len(sys.argv) < 2:

        print()
        print("Usage:")
        print(
            "python src/predict_efficientnet.py "
            "<image_path>"
        )
        print()

        sys.exit(1)

    image_path = sys.argv[1]

    try:

        prediction = predict_image(
            image_path
        )

        print_prediction(
            image_path,
            prediction
        )

    except Exception as error:

        print()
        print("ERROR:")
        print(error)
        print()

        sys.exit(1)