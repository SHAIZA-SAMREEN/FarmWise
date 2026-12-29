import os
from functools import lru_cache
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(
    os.environ.get(
        "FARMER_INTENT_MODEL_PATH",
        str(PROJECT_ROOT / "models" / "nlp" / "farmer-intent-distilbert"),
    )
)
MIN_INTENT_CONFIDENCE = 0.35


@lru_cache(maxsize=1)
def load_intent_model():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)
    model.eval()
    return tokenizer, model


def predict_intent(query, confidence_threshold=MIN_INTENT_CONFIDENCE):
    """
    Predict the intent of a farmer query, abstaining on weak predictions.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")
    if not 0.0 <= confidence_threshold <= 1.0:
        raise ValueError("confidence_threshold must be between 0 and 1.")

    tokenizer, model = load_intent_model()

    inputs = tokenizer(
        query,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.softmax(
        outputs.logits,
        dim=1
    )[0]

    predicted_id = torch.argmax(
        probabilities
    ).item()

    predicted_intent = model.config.id2label[
        predicted_id
    ]

    confidence = probabilities[
        predicted_id
    ].item()

    if confidence < confidence_threshold:
        predicted_intent = "Other / Out-of-Scope"

    return predicted_intent, confidence