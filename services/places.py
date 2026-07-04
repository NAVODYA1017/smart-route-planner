"""
places.py
Handles all calls to Google Places API to find nearby stops
(grocery, gas, pharmacy, food) near a given location.
"""

import os
import requests

GOOGLE_PLACES_URL = "https://maps.googleapis.com/maps/api/place/nearbysearch/json"

CATEGORY_TO_PLACE_TYPE = {
    "grocery": "supermarket",
    "gas": "gas_station",
    "pharmacy": "pharmacy",
    "food": "restaurant",
    "bakery": "bakery",
}


def get_nearby_places(lat, lng, category, radius=1500, max_results=5):
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_MAPS_API_KEY is not set. Check your .env file.")

    if category not in CATEGORY_TO_PLACE_TYPE:
        raise ValueError(
            f"Unknown category '{category}'. Valid options: {list(CATEGORY_TO_PLACE_TYPE.keys())}"
        )

    place_type = CATEGORY_TO_PLACE_TYPE[category]

    params = {
        "location": f"{lat},{lng}",
        "radius": radius,
        "type": place_type,
        "key": api_key,
    }

    response = requests.get(GOOGLE_PLACES_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if data.get("status") not in ("OK", "ZERO_RESULTS"):
        raise RuntimeError(f"Places API error: {data.get('status')} - {data.get('error_message', '')}")

    results = []
    for place in data.get("results", [])[:max_results]:
        location = place.get("geometry", {}).get("location", {})
        results.append({
            "name": place.get("name"),
            "lat": location.get("lat"),
            "lng": location.get("lng"),
            "rating": place.get("rating", 0),
            "place_id": place.get("place_id"),
        })

    return results


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    test_lat, test_lng = 6.9271, 79.8612

    print("Searching for pharmacies near Colombo...")
    places = get_nearby_places(test_lat, test_lng, "pharmacy")
    for p in places:
        print(f"  - {p['name']} (rating: {p['rating']})")