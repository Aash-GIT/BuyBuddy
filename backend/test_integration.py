
import requests


BASE_URL = "http://127.0.0.1:5000"


products = [
    {
        "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
        "price": "₹2,990",
        "rating": "4.5 out of 5 stars"
    },
    {
        "title": "JBL Tune 510BT Wireless Headphones",
        "price": "₹2,499",
        "rating": "4.3 out of 5 stars"
    },
    {
        "title": "Bose Wireless Headphones",
        "price": "₹15,000",
        "rating": "4.8 out of 5 stars"
    }
]


# Create a new session
session_response = requests.post(
    f"{BASE_URL}/api/session",
    timeout=30
)

session_response.raise_for_status()

session_id = session_response.json()["session_id"]

print("Session created:", session_id)


def send_message(message, products):

    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={
            "message": message,
            "session_id": session_id,
            "products": products
        },
        timeout=180
    )

    response.raise_for_status()

    return response.json()


# TEST 1
print("\nTEST 1: DYNAMIC PRODUCT RECOMMENDATIONS\n")

result = send_message(
    "I want wireless headphones under 3000 rupees",
    products
)

print("Preferences:", result["preferences"])
print("Products received:", result["products_received"])
print("Products analyzed:", result["products_analyzed"])

print("\nRecommendations:")

for product in result["recommendations"]:

    print(
        product["name"],
        "| Price:", product["price"],
        "| Score:", product["match_score"]
    )

print("\nAI Reply:", result["reply"])

assert result["products_received"] == 3
assert result["products_analyzed"] == 3
assert len(result["recommendations"]) == 2

assert all(
    product["price"] <= 3000
    for product in result["recommendations"]
)


# TEST 2
print("\nTEST 2: CONVERSATION MEMORY\n")

result = send_message(
    "Only Sony please",
    products
)

print("Preferences:", result["preferences"])

print("\nRecommendations:")

for product in result["recommendations"]:

    print(product["name"])

assert result["preferences"]["budget"] == 3000
assert result["preferences"]["brand"].lower() == "sony"

assert len(result["recommendations"]) == 1
assert result["recommendations"][0]["brand"] == "Sony"


# TEST 3
print("\nTEST 3: NO WEBSITE PRODUCTS\n")

result = send_message(
    "Show me more headphones",
    []
)

print("AI Reply:", result["reply"])
print("Recommendations:", result["recommendations"])

assert result["products_received"] == 0
assert result["recommendations"] == []


print("\nAll API integration tests passed!")
