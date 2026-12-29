import base64
import json
import os
from typing import Any

from dotenv import load_dotenv
import requests


load_dotenv()

DEFAULT_MODEL = "gemini-3.8-flash"
DEFAULT_FALLBACK_MODEL = "gemini-3.5-flash-lite"
REQUEST_TIMEOUT_SECONDS = 45
FALLBACK_HTTP_STATUSES = {404, 429, 500, 502, 503, 504}
MAX_IMAGE_BYTES = 15 * 1024 * 1024
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"

TEXT_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "intent": {"type": "STRING"},
        "summary": {"type": "STRING"},
        "recommendations": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "precautions": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "follow_up_questions": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "limitations": {"type": "STRING"},
    },
    "required": [
        "intent",
        "summary",
        "recommendations",
        "precautions",
        "follow_up_questions",
        "limitations",
    ],
}

IMAGE_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "plant_identification": {"type": "STRING"},
        "condition": {"type": "STRING"},
        "visual_signs": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "treatment_steps": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "chemical_guidance": {"type": "STRING"},
        "precautions": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
        },
        "confidence": {"type": "STRING"},
        "when_to_seek_help": {"type": "STRING"},
        "limitations": {"type": "STRING"},
    },
    "required": [
        "plant_identification",
        "condition",
        "visual_signs",
        "treatment_steps",
        "chemical_guidance",
        "precautions",
        "confidence",
        "when_to_seek_help",
        "limitations",
    ],
}


def _generate_content(
    prompt: str,
    response_schema: dict[str, Any],
    image_bytes: bytes | None = None,
    mime_type: str | None = None,
) -> dict[str, Any]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add your Google Gemini API key "
            "to the environment and restart the app."
        )

    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL).strip()
    if not model:
        raise RuntimeError("GEMINI_MODEL cannot be empty.")
    fallback_model = os.environ.get(
        "GEMINI_FALLBACK_MODEL",
        DEFAULT_FALLBACK_MODEL,
    ).strip()
    if not fallback_model:
        raise RuntimeError("GEMINI_FALLBACK_MODEL cannot be empty.")

    input_content: list[dict[str, Any]] = [
        {"type": "text", "text": prompt}
    ]
    if image_bytes is not None:
        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError("An image MIME type is required for image analysis.")
        input_content.append(
            {
                "type": "image",
                "mime_type": mime_type,
                "data": base64.b64encode(image_bytes).decode("ascii"),
            }
        )

    request_body = {
        "model": model,
        "input": input_content,
        "response_format": {
            "type": "text",
            "mime_type": "application/json",
            "schema": _lowercase_schema_types(response_schema),
        },
        "generation_config": {
            "temperature": 0.2,
            "thinking_level": "low",
        },
        "store": False,
    }
    models = [model]
    if fallback_model != model:
        models.append(fallback_model)

    response = None
    response_model = model
    for model_index, response_model in enumerate(models):
        try:
            response = requests.post(
                GEMINI_API_URL,
                headers={"x-goog-api-key": api_key},
                json={**request_body, "model": response_model},
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            if isinstance(exc, requests.Timeout):
                if model_index < len(models) - 1:
                    continue
                raise RuntimeError(
                    "Gemini did not respond within "
                    f"{REQUEST_TIMEOUT_SECONDS} seconds on the configured "
                    "models. Please try again."
                ) from exc
            if isinstance(exc, requests.ConnectionError):
                raise RuntimeError(
                    "Could not connect to the Gemini API. Check internet "
                    "access, VPN, firewall, or proxy settings."
                ) from exc
            raise RuntimeError(
                "The Gemini request failed due to a network/client error "
                f"({type(exc).__name__}). Please try again."
            ) from exc

        if (
            response.status_code not in FALLBACK_HTTP_STATUSES
            or model_index == len(models) - 1
        ):
            break

    if response is None:
        raise RuntimeError("Gemini did not return a response.")

    if not response.ok:
        if response.status_code in FALLBACK_HTTP_STATUSES:
            if response.status_code == 429:
                raise RuntimeError(
                    "Gemini rate-limited this request on the primary and "
                    "fallback models. Please wait briefly and try again."
                )
            if response.status_code == 404:
                raise RuntimeError(
                    "Gemini could not find either configured model. Check "
                    "GEMINI_MODEL and GEMINI_FALLBACK_MODEL."
                )
            raise RuntimeError(
                "Gemini is temporarily unavailable on the primary and "
                f"fallback models (HTTP {response.status_code}). Please try "
                "again shortly."
            )
        raise RuntimeError(
            f"Gemini API returned HTTP {response.status_code} for "
            f"{response_model}: "
            f"{response.text[:500]}"
        )

    try:
        payload = response.json()
        text = _interaction_output_text(payload)
        result = json.loads(text)
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise RuntimeError(
            "Gemini returned an empty or invalid structured response. "
            "Please try again."
        ) from exc

    if not isinstance(result, dict):
        raise RuntimeError("Gemini returned a response in an unexpected format.")

    required_fields = response_schema.get("required", [])
    missing_fields = [
        field for field in required_fields
        if field not in result
    ]
    if missing_fields:
        raise RuntimeError(
            "Gemini response is missing required fields: "
            + ", ".join(missing_fields)
        )

    for field, field_schema in response_schema["properties"].items():
        expected_type = field_schema["type"]
        value = result.get(field)
        if value is None:
            continue
        if expected_type == "STRING" and not isinstance(value, str):
            raise RuntimeError(
                f"Gemini response field '{field}' must be text."
            )
        if expected_type == "ARRAY" and not isinstance(value, list):
            raise RuntimeError(
                f"Gemini response field '{field}' must be a list."
            )

    return result


def _lowercase_schema_types(schema: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(schema)
    schema_type = normalized.get("type")
    if isinstance(schema_type, str):
        normalized["type"] = schema_type.lower()
    if isinstance(normalized.get("properties"), dict):
        normalized["properties"] = {
            name: _lowercase_schema_types(field_schema)
            for name, field_schema in normalized["properties"].items()
        }
    if isinstance(normalized.get("items"), dict):
        normalized["items"] = _lowercase_schema_types(normalized["items"])
    return normalized


def _interaction_output_text(payload: dict[str, Any]) -> str:
    output_text = payload.get("output_text")
    if isinstance(output_text, str) and output_text:
        return output_text

    if "candidates" in payload:
        candidate_text = payload["candidates"][0]["content"]["parts"][0]["text"]
        if isinstance(candidate_text, str):
            return candidate_text

    outputs = payload.get(
        "outputs",
        payload.get("output", payload.get("steps", [])),
    )
    if isinstance(outputs, list):
        for output in reversed(outputs):
            if not isinstance(output, dict):
                continue
            if output.get("type") == "text" and isinstance(
                output.get("text"), str
            ):
                return output["text"]
            content = output.get("content")
            if isinstance(content, list):
                for item in reversed(content):
                    if (
                        isinstance(item, dict)
                        and item.get("type") == "text"
                        and isinstance(item.get("text"), str)
                    ):
                        return item["text"]
    raise ValueError("Interaction response did not include text output.")


def generate_text_advisory(query: str) -> dict[str, Any]:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")

    prompt = (
        "You are a careful agricultural extension assistant. Answer the "
        "farmer's actual question directly; do not look up, cite, or imitate "
        "a stored question-and-answer dataset. Use broadly accepted "
        "agricultural knowledge, but do not invent local regulations, "
        "diagnoses, chemical product rates, or guaranteed outcomes. If the "
        "question is not about agriculture, say that it is outside this "
        "assistant's scope. If crop, region, growth stage, or symptoms are "
        "needed to answer safely, say what is missing and ask concise "
        "follow-up questions. Prefer practical, low-risk steps. For pesticides "
        "or fertilizer, advise following the local product label and local "
        "agricultural-extension guidance; never provide an unsupported dose. "
        "Return concise, plain-language structured JSON.\n\n"
        f"Farmer's question: {query.strip()}"
    )
    return _generate_content(prompt, TEXT_RESPONSE_SCHEMA)


def generate_leaf_analysis(
    image_bytes: bytes,
    mime_type: str,
    question: str = "",
) -> dict[str, Any]:
    if not image_bytes:
        raise ValueError("The uploaded image is empty.")
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise ValueError("Image must be smaller than 15 MB.")
    if mime_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise ValueError("Upload a JPG, PNG, or WEBP crop image.")

    prompt = (
        "Act as a cautious plant-health assistant. Inspect the attached photo "
        "and identify the plant or leaf only as specifically as the visible "
        "evidence supports. State 'Uncertain' rather than guessing if you "
        "cannot identify it. Describe visible signs and distinguish "
        "observation from diagnosis. Give a likely condition only if the "
        "photo supports it; otherwise state that the cause cannot be "
        "diagnosed from this image. Recommend practical, low-risk immediate "
        "steps. In chemical_guidance, provide a pesticide or fungicide "
        "active ingredient/class only when the diagnosis supports it; never "
        "invent a product, brand, application rate, or local approval. If "
        "the diagnosis is uncertain, explicitly advise not to spray until "
        "the cause is confirmed. Always tell the farmer to use only products "
        "registered locally for that crop and problem, and to follow the "
        "product label and protective-equipment instructions. Include "
        "practical non-chemical measures in treatment_steps. Mention when "
        "an in-person diagnosis is needed. Return concise, plain-language "
        "structured JSON."
    )
    if question.strip():
        prompt += f"\n\nFarmer's additional details: {question.strip()}"

    return _generate_content(
        prompt,
        IMAGE_RESPONSE_SCHEMA,
        image_bytes=image_bytes,
        mime_type=mime_type,
    )


def format_text_advisory(result: dict[str, Any]) -> str:
    sections = [result.get("summary", "").strip()]
    recommendations = result.get("recommendations", [])
    if recommendations:
        sections.append(
            "What to do:\n" + "\n".join(f"- {step}" for step in recommendations)
        )
    precautions = result.get("precautions", [])
    if precautions:
        sections.append(
            "Precautions:\n" + "\n".join(f"- {step}" for step in precautions)
        )
    limitations = result.get("limitations", "").strip()
    if limitations:
        sections.append(limitations)
    return "\n\n".join(section for section in sections if section)
