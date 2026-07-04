import requests

url = "http://127.0.0.1:5000/api/smart-plan"

payload = {
    "text": "I want to go to Anuradhapura, fill my gas, get some bread, groceries and cake, less traffic way, and tell me the weather",
    "origin": {"lat": 6.9271, "lng": 79.8612}  # pretend user is currently in Colombo
}

response = requests.post(url, json=payload)

print("Status code:", response.status_code)
print("Response:")
print(response.json())