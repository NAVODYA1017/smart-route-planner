"""
nlp_parser.py
Parses a free-text user request like:
  "I want to go to Anuradhapura, fill gas, get bread, groceries and cake,
   avoid traffic, and tell me the weather"

Extracts:
  - destination (place name)
  - categories (list of stop types: gas, grocery, bakery, pharmacy, food)
  - avoid_traffic (bool)
  - want_weather (bool)

This is a rule-based (keyword matching) parser - free, no API cost,
good enough for MVP. Can be upgraded to an LLM-based parser later.
"""

import re

# Maps keywords a user might type -> our internal category names
KEYWORD_TO_CATEGORY = {
    "gas": "gas",
    "fuel": "gas",
    "petrol": "gas",
    "grocery": "grocery",
    "groceries": "grocery",
    "supermarket": "grocery",
    "pharmacy": "pharmacy",
    "medicine": "pharmacy",
    "drug store": "pharmacy",
    "bread": "bakery",
    "cake": "bakery",
    "bakery": "bakery",
    "food": "food",
    "restaurant": "food",
    "lunch": "food",
    "dinner": "food",
}

TRAFFIC_KEYWORDS = ["avoid traffic", "less traffic", "no traffic", "traffic free", "fastest way", "less jam"]
WEATHER_KEYWORDS = ["weather", "rain", "forecast", "temperature"]


def parse_user_request(text):
    """
    Parse free-text input into structured data.

    Args:
        text (str): user's natural language request

    Returns:
        dict: {
            "destination": str or None,
            "categories": list of str,
            "avoid_traffic": bool,
            "want_weather": bool
        }
    """
    text_lower = text.lower()

    # --- Extract destination ---
    # Looks for patterns like "go to X", "to X,"  "visit X"
    destination = None
    patterns = [
        r"go to ([a-zA-Z\s]+?)(?:,|\.|and|$)",
        r"to visit ([a-zA-Z\s]+?)(?:,|\.|and|$)",
        r"travel to ([a-zA-Z\s]+?)(?:,|\.|and|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            destination = match.group(1).strip().title()
            break

    # --- Extract categories ---
    categories = []
    for keyword, category in KEYWORD_TO_CATEGORY.items():
        if keyword in text_lower and category not in categories:
            categories.append(category)

    # --- Extract preferences ---
    avoid_traffic = any(kw in text_lower for kw in TRAFFIC_KEYWORDS)
    want_weather = any(kw in text_lower for kw in WEATHER_KEYWORDS)

    return {
        "destination": destination,
        "categories": categories,
        "avoid_traffic": avoid_traffic,
        "want_weather": want_weather,
    }


# Quick manual test
if __name__ == "__main__":
    test_input = (
        "I want to go to Anuradhapura, I want to fill my gas, get some bread, "
        "groceries and cake, less traffic way, and what is the weather"
    )

    result = parse_user_request(test_input)
    print("Input:", test_input)
    print("\nParsed result:")
    for key, value in result.items():
        print(f"  {key}: {value}")