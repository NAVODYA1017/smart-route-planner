"""
app.py
Main Flask application for the Smart Multi-Stop Route Planner.
"""
from services.nlp_parser import parse_user_request
from services.geocode import geocode_place
from services.weather import get_current_weather
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv

from services.places import get_nearby_places
from services.directions import get_optimized_route

load_dotenv()

app = Flask(__name__)


@app.route("/api/smart-plan", methods=["POST"])
def smart_plan():
    data = request.get_json(force=True)

    user_text = data.get("text")
    origin = data.get("origin")  # user's current location: {"lat":.., "lng":..}

    if not user_text:
        return jsonify({"error": "text is required"}), 400
    if not origin:
        return jsonify({"error": "origin is required"}), 400

    try:
        # Step 1: Parse the natural language request
        parsed = parse_user_request(user_text)

        if not parsed["destination"]:
            return jsonify({"error": "Could not detect a destination in your request"}), 400
        if not parsed["categories"]:
            return jsonify({"error": "Could not detect any stops needed (gas, grocery, etc.)"}), 400

        # Step 2: Convert destination name into coordinates
        geo_result = geocode_place(parsed["destination"])
        if not geo_result:
            return jsonify({"error": f"Could not find location: {parsed['destination']}"}), 404

        destination = {"lat": geo_result["lat"], "lng": geo_result["lng"]}

        # Step 3: Find stops along the way (reusing existing logic)
        chosen_stops = []
        for category in parsed["categories"]:
            nearby = get_nearby_places(origin["lat"], origin["lng"], category, max_results=1)
            if nearby:
                stop = nearby[0]
                stop["category"] = category
                chosen_stops.append(stop)

        if not chosen_stops:
            return jsonify({"error": "No places found for the detected categories"}), 404

        # Step 4: Get optimized route
        origin_str = f"{origin['lat']},{origin['lng']}"
        destination_str = f"{destination['lat']},{destination['lng']}"
        waypoints_str = [f"{s['lat']},{s['lng']}" for s in chosen_stops]

        route_result = get_optimized_route(origin_str, destination_str, waypoints_str)
        ordered_indexes = route_result["ordered_waypoints"]
        ordered_stops = [chosen_stops[i] for i in ordered_indexes] if ordered_indexes else chosen_stops

        # Step 5: Get weather if requested
        weather = None
        if parsed["want_weather"]:
            weather = get_current_weather(destination["lat"], destination["lng"])

        return jsonify({
            "understood": parsed,
            "destination_resolved": geo_result["formatted_address"],
            "stops": ordered_stops,
            "total_distance_m": route_result["total_distance_m"],
            "total_duration_s": route_result["total_duration_s"],
            "steps": route_result["steps"],
            "weather": weather,
        })

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 502

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "Smart Route Planner API is running"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)