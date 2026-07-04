"""
geocode.py
Converts a place name (e.g. "Anuradhapura, Sri Lanka") into
latitude/longitude coordinates using Google Geocoding API.
"""

import os
import requests

GOOGLE_GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"


def geocode_place(place_name):
    """
    Convert a place name into coordinates.

    Args:
        place_name (str): e.g. "Anuradhapura, Sri Lanka"

    Returns:
        dict: {"lat": float, "lng": float, "formatted_address": str}
        or None if not found
    """
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_MAPS_API_KEY is not set. Check your .env file.")

    params = {
        "address": place_name,
        "key": api_key,
    }

    response = requests.get(GOOGLE_GEOCODE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if data.get("status") != "OK" or not data.get("results"):
        return None

    result = data["results"][0]
    location = result["geometry"]["location"]

    return {
        "lat": location["lat"],
        "lng": location["lng"],
        "formatted_address": result["formatted_address"],
    }


# Quick manual test
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    place = "Anuradhapura, Sri Lanka"
    result = geocode_place(place)
    print(f"Geocoding '{place}':")
    print(result)