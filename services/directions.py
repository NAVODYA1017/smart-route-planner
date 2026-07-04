"""
directions.py
Handles calls to Google Directions API to get an optimized route
that visits multiple stops (waypoints) before reaching the destination.
"""
import re
import os
import requests

GOOGLE_DIRECTIONS_URL = "https://maps.googleapis.com/maps/api/directions/json"


def get_optimized_route(origin, destination, waypoints):
    api_key = os.getenv("GOOGLE_MAPS_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_MAPS_API_KEY is not set. Check your .env file.")

    waypoints_param = "optimize:true|" + "|".join(waypoints)

    params = {
        "origin": origin,
        "destination": destination,
        "waypoints": waypoints_param,
        "key": api_key,
    }

    response = requests.get(GOOGLE_DIRECTIONS_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if data.get("status") != "OK":
        raise RuntimeError(f"Directions API error: {data.get('status')} - {data.get('error_message', '')}")

    route = data["routes"][0]
    legs = route["legs"]

    total_distance_m = sum(leg["distance"]["value"] for leg in legs)
    total_duration_s = sum(leg["duration"]["value"] for leg in legs)

    def clean_html(text):
        # Replace tags with a space instead of nothing, so words don't stick together
        text = re.sub(r"<[^>]+>", " ", text)
        # Collapse multiple spaces into one
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    steps = []
    for leg in legs:
        for step in leg["steps"]:
            steps.append(clean_html(step["html_instructions"]))

    return {
        "ordered_waypoints": route.get("waypoint_order", []),
        "total_distance_m": total_distance_m,
        "total_duration_s": total_duration_s,
        "steps": steps,
    }


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    origin = "6.9271,79.8612"
    destination = "6.9022,79.8607"
    waypoints = ["6.9147,79.8560", "6.9200,79.8650"]

    result = get_optimized_route(origin, destination, waypoints)
    print("Best order for stops:", result["ordered_waypoints"])
    print("Total distance (m):", result["total_distance_m"])
    print("Total duration (s):", result["total_duration_s"])