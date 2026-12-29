import json
import os
from pathlib import Path

import numpy as np
import tensorflow as tf

from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(
    os.environ.get(
        "PLANT_DISEASE_MODEL_PATH",
        str(PROJECT_ROOT / "src" / "vision" / "disease_model.keras"),
    )
)
CLASS_NAMES_PATH = MODEL_PATH.with_name("disease_model.classes.json")
IMG_SIZE = 224
MIN_DISEASE_CONFIDENCE = 0.97
UNKNOWN_DISEASE = "Unknown / unsupported image"

CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy"
]


def load_classes():
    if CLASS_NAMES_PATH.exists():
        with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    return CLASSES


model = tf.keras.models.load_model(MODEL_PATH)


def predict_disease(
    image_input,
    confidence_threshold=MIN_DISEASE_CONFIDENCE,
):
    if not 0.0 <= confidence_threshold <= 1.0:
        raise ValueError("confidence_threshold must be between 0 and 1.")

    image = Image.open(image_input).convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE))

    image = np.array(
        image,
        dtype=np.float32
    )

    image = preprocess_input(image)
    image = np.expand_dims(
        image,
        axis=0
    )

    predictions = model.predict(
        image,
        verbose=0
    )

    index = int(np.argmax(predictions[0]))

    confidence = float(predictions[0][index])
    if confidence < confidence_threshold:
        return UNKNOWN_DISEASE, confidence

    classes = load_classes()
    if index >= len(classes):
        raise ValueError(
            "The disease model output has more classes than its saved labels."
        )
    disease = classes[index]

    return disease, confidence