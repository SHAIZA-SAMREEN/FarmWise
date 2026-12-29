from urllib.parse import quote
from urllib.request import Request, urlopen
import json


# ============================================================
# HELPER: HTTP GET
# ============================================================

def get_json(url):
    """
    Send a GET request and return JSON response.
    """

    request = Request(
        url,
        headers={
            "User-Agent": "AI-Farmer-Advisory-System/1.0"
        }
    )

    with urlopen(
        request,
        timeout=15
    ) as response:

        return json.loads(
            response.read().decode("utf-8")
        )


# ============================================================
# LOCATION SEARCH
# ============================================================

def geocode_location(location):
    """
    Convert a place name into latitude/longitude.
    """

    location = location.strip()

    if not location:
        raise ValueError(
            "Location cannot be empty."
        )

    encoded_location = quote(
        location
    )

    url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={encoded_location}"
        "&count=1"
        "&language=en"
        "&format=json"
    )

    data = get_json(url)

    results = data.get(
        "results",
        []
    )

    if not results:
        raise ValueError(
            f"Location not found: {location}"
        )

    place = results[0]

    return {
        "name": place.get("name"),
        "country": place.get("country"),
        "latitude": place.get("latitude"),
        "longitude": place.get("longitude"),
        "timezone": place.get("timezone")
    }


# ============================================================
# CURRENT WEATHER
# ============================================================

def get_current_weather(location):
    """
    Get current weather for a location.
    """

    place = geocode_location(
        location
    )

    latitude = place["latitude"]
    longitude = place["longitude"]

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}"
        f"&longitude={longitude}"
        "&current="
        "temperature_2m,"
        "relative_humidity_2m,"
        "precipitation,"
        "rain,"
        "wind_speed_10m"
        "&timezone=auto"
    )

    data = get_json(url)

    current = data.get(
        "current",
        {}
    )

    return {
        "location": place["name"],
        "country": place["country"],
        "latitude": latitude,
        "longitude": longitude,
        "timezone": place["timezone"],
        "temperature_c": current.get(
            "temperature_2m"
        ),
        "humidity_percent": current.get(
            "relative_humidity_2m"
        ),
        "precipitation_mm": current.get(
            "precipitation"
        ),
        "rain_mm": current.get(
            "rain"
        ),
        "wind_speed_kmh": current.get(
            "wind_speed_10m"
        ),
        "weather_time": current.get(
            "time"
        )
    }