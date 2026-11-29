
import requests

URL = "http://127.0.0.1:5000"

# First, create a session
session_response = requests.post(
    f"{URL}/api/session"
)

session_id = session_response.json()["session_id"]

print("Created session:", session_id)


# First message
first_response = requests.post(
    f"{URL}/api/chat",
    json={
        "message": "I want wireless headphones under 3000 rupees",
        "session_id": session_id
    }
)

print("\nFIRST MESSAGE")
print(first_response.json()["preferences"])


# Second message using the SAME session
second_response = requests.post(
    f"{URL}/api/chat",
    json={
        "message": "Only Sony please",
        "session_id": session_id
    }
)

print("\nSECOND MESSAGE")
print(second_response.json()["preferences"])
