"""
weather.py
Fetches current weather + forecast from OpenWeatherMap API
for a given location (used to warn users about rain/heat on their trip).
"""

import os
import requests

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_current_weather(lat, lng):
    """
    Get current weather conditions for a location.

    Args:
        lat (float): latitude
        lng (float): longitude

    Returns:
        dict: {
            "temperature_c": float,
            "feels_like_c": float,
            "condition": str,       # e.g. "Rain", "Clear", "Clouds"
            "description": str,     # e.g. "light rain"
            "humidity": int,
            "wind_speed_ms": float
        }
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY is not set. Check your .env file.")

    params = {
        "lat": lat,
        "lon": lng,
        "appid": api_key,
        "units": "metric",  # gives temperature in Celsius directly
    }

    response = requests.get(OPENWEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    if str(data.get("cod")) != "200":
        raise RuntimeError(f"Weather API error: {data.get('message', 'unknown error')}")

    weather_info = data["weather"][0]
    main_info = data["main"]
    wind_info = data.get("wind", {})

    return {
        "temperature_c": main_info.get("temp"),
        "feels_like_c": main_info.get("feels_like"),
        "condition": weather_info.get("main"),
        "description": weather_info.get("description"),
        "humidity": main_info.get("humidity"),
        "wind_speed_ms": wind_info.get("speed"),
    }


# Quick manual test - run this file directly to try it out
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    # Example: Colombo coordinates
    test_lat, test_lng = 6.9271, 79.8612

    print("Getting current weather for Colombo...")
    weather = get_current_weather(test_lat, test_lng)
    print(f"  Temperature: {weather['temperature_c']}°C (feels like {weather['feels_like_c']}°C)")
    print(f"  Condition: {weather['condition']} - {weather['description']}")
    print(f"  Humidity: {weather['humidity']}%")
    print(f"  Wind: {weather['wind_speed_ms']} m/s")