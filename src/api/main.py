from pathlib import Path
import sys
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# DATABASE
# ============================================================

from src.api.database import (
    save_advisory,
    get_history
)


# ============================================================
# WEATHER
# ============================================================

from src.api.weather import (
    get_current_weather
)


# ============================================================
# ADVISORY ENGINE
# ============================================================

from src.advisory.advisory_engine import (
    build_text_advisory
)


# ============================================================
# FASTAPI APPLICATION
# ============================================================

app = FastAPI(
    title="AI Farmer Advisory API",
    description=(
        "Backend API for the AI-Based Farmer Query "
        "Support and Advisory System."
    ),
    version="1.0.0"
)


# ============================================================
# REQUEST MODEL
# ============================================================

class AdvisoryRequest(BaseModel):
    query: str
    location: Optional[str] = None


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():
    return {
        "message": "AI Farmer Advisory API is running.",
        "endpoints": [
            "/",
            "/health",
            "/advisory",
            "/history",
            "/weather"
        ]
    }


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "AI Farmer Advisory API"
    }


# ============================================================
# ADVISORY
# ============================================================

@app.post("/advisory")
def advisory(
    request: AdvisoryRequest
):
    """
    Generate a fresh farmer response with Gemini.

    An optional location can be provided to attach
    current weather information to the final advisory.
    """

    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Query cannot be empty."
        )

    try:

        # ----------------------------------------------------
        # Generate an answer directly instead of retrieving a dataset row.
        # ----------------------------------------------------

        from src.advisory.gemini_advisor import (
            format_text_advisory,
            generate_text_advisory,
        )

        generated = generate_text_advisory(query)
        result = {
            "query": query,
            "intent": generated.get("intent"),
            "confidence": None,
            "advisory": format_text_advisory(generated),
            "source_question": None,
            "source_distance": None,
        }

        # ----------------------------------------------------
        # Optional weather
        # ----------------------------------------------------

        weather_data = None

        if request.location:

            location = request.location.strip()

            if location:

                try:

                    weather_data = get_current_weather(
                        location
                    )

                except Exception:
                    # Don't fail the agricultural advisory
                    # just because weather lookup failed.
                    weather_data = None

        # ----------------------------------------------------
        # Build final advisory
        # ----------------------------------------------------

        final_result = build_text_advisory(
            result,
            weather=weather_data
        )
        final_result.update(generated)

        # ----------------------------------------------------
        # Save original advisory result
        # ----------------------------------------------------

        save_advisory(
            result
        )

        return final_result

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Advisory processing failed: "
                f"{exc}"
            )
        )


# ============================================================
# HISTORY
# ============================================================

@app.get("/history")
def history(
    limit: int = 20
):

    if limit < 1:
        limit = 1

    if limit > 100:
        limit = 100

    try:

        records = get_history(
            limit
        )

        return {
            "count": len(records),
            "records": records
        }

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Could not retrieve history: "
                f"{exc}"
            )
        )


# ============================================================
# WEATHER
# ============================================================

@app.get("/weather")
def weather(
    location: str
):

    location = location.strip()

    if not location:
        raise HTTPException(
            status_code=400,
            detail="Location cannot be empty."
        )

    try:

        return get_current_weather(
            location
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=(
                "Weather request failed: "
                f"{exc}"
            )
        )