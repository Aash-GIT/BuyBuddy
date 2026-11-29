
import requests

BASE_URL = "http://127.0.0.1:5000"

passed = 0


# ==================================================
# TEST PRODUCT DATA
# ==================================================

sony = {
    "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
    "price": "₹2,990",
    "rating": "4.5 out of 5"
}

jbl = {
    "title": "JBL Tune 510BT Wireless Headphones",
    "price": "₹2,499",
    "rating": "4.3 out of 5"
}

soundcore = {
    "title": (
        "soundcore by Anker Q20i Hybrid "
        "Active Noise Cancelling Headphones, Blue"
    ),
    "price": "₹4,999",
    "rating": "4 out of 5"
}

products = [sony, jbl, soundcore]


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def post(endpoint, data):

    response = requests.post(
        BASE_URL + endpoint,
        json=data,
        timeout=180
    )

    response.raise_for_status()

    return response.json()


def chat(message, products=None):

    global session_id

    result = post(
        "/api/chat",
        {
            "session_id": session_id,
            "message": message,
            "products": products or []
        }
    )

    session_id = result["session_id"]

    return result


def success():

    global passed

    passed += 1

    print("PASS")


# ==================================================
# TEST 1: BACKEND HEALTH
# ==================================================

print("\nTEST 1: BACKEND HEALTH")

response = requests.get(
    BASE_URL,
    timeout=10
)

response.raise_for_status()

health = response.json()

assert health["product_mode"] == "dynamic"

assert health["engines"]["intent_detection"]

assert health["engines"]["grounded_responses"]

assert health["engines"]["comparison"]

success()


# ==================================================
# TEST 2: SESSION CREATION
# ==================================================

print("\nTEST 2: SESSION CREATION")

session = post("/api/session", {})

session_id = session["session_id"]

assert session_id

print("Session:", session_id)

success()


# ==================================================
# TEST 3: GREETING
# ==================================================

print("\nTEST 3: GREETING")

result = chat("Hi BuyBuddy!")

assert result["intent"] == "greeting"

assert result["mascot_state"] == "happy"

assert result["recommendations"] == []

assert result["comparison"] is None

print(result["reply"])

success()


# ==================================================
# TEST 4: PRODUCT DISCOVERY
# ==================================================

print("\nTEST 4: PRODUCT DISCOVERY")

result = chat(
    "Find wireless headphones under 3000 rupees",
    products
)

assert result["intent"] == "product_discovery"

assert result["preferences"]["budget"] == 3000

assert result["preferences"]["category"] == "headphones"

assert len(result["recommendations"]) == 2

assert all(
    product["price"] <= 3000
    for product in result["recommendations"]
)

print(result["reply"])

success()


# ==================================================
# TEST 5: CONVERSATION MEMORY
# ==================================================

print("\nTEST 5: CONVERSATION MEMORY")

result = chat(
    "Only Sony please",
    products
)

assert result["intent"] == "preference_refinement"

assert result["preferences"]["budget"] == 3000

assert result["preferences"]["brand"].lower() == "sony"

assert len(result["recommendations"]) == 1

success()


# ==================================================
# TEST 6: CURRENT PRODUCT ANALYSIS
# ==================================================

print("\nTEST 6: CURRENT PRODUCT ANALYSIS")

result = chat(
    "Tell me about the product I am currently viewing.",
    [soundcore]
)

assert result["intent"] == "product_analysis"

assert "₹4,999" in result["reply"]

assert "Soundcore by Anker" in result["reply"]

assert "4.0/5" in result["reply"]

assert result["recommendations"] == []

print(result["reply"])

success()


# ==================================================
# TEST 7: REMEMBERED BUDGET ANALYSIS
# ==================================================

print("\nTEST 7: REMEMBERED BUDGET ANALYSIS")

result = chat(
    "Is this product within my budget?",
    [soundcore]
)

assert result["intent"] == "budget_analysis"

assert result["preferences"]["budget"] == 3000

assert "₹1,999" in result["reply"]

assert "above your budget" in result["reply"]

print(result["reply"])

success()


# ==================================================
# TEST 8: EXPLICIT BUDGET ANALYSIS
# ==================================================

print("\nTEST 8: EXPLICIT BUDGET ANALYSIS")

result = chat(
    "Is this product within my budget of 6000 rupees?",
    [soundcore]
)

assert result["intent"] == "budget_analysis"

assert result["preferences"]["budget"] == 6000

assert "₹1,001" in result["reply"]

assert "within your budget" in result["reply"]

print(result["reply"])

success()


# ==================================================
# TEST 9: FEATURE INQUIRY
# ==================================================

print("\nTEST 9: FEATURE INQUIRY")

result = chat(
    "What features does this product have?",
    [soundcore]
)

assert result["intent"] == "feature_inquiry"

assert "Hybrid active noise cancellation" in result["reply"]

print(result["reply"])

success()


# ==================================================
# TEST 10: PURCHASE EVALUATION
# ==================================================

print("\nTEST 10: PURCHASE EVALUATION")

result = chat(
    "Is this product worth buying?",
    [soundcore]
)

assert result["intent"] == "purchase_evaluation"

assert "₹4,999" in result["reply"]

assert "4.0/5" in result["reply"]

print(result["reply"])

success()


# ==================================================
# TEST 11: RESET ENDPOINT
# ==================================================

print("\nTEST 11: RESET ENDPOINT")

result = post(
    "/api/reset",
    {"session_id": session_id}
)

session_id = result["session_id"]

assert result["preferences"]["budget"] is None

assert result["preferences"]["brand"] is None

assert result["preferences"]["category"] is None

assert result["preferences"]["features"] == []

assert result["conversation_history"] == []

success()


# ==================================================
# TEST 12: COMPARISON THROUGH CHAT
# ==================================================

print("\nTEST 12: COMPARISON THROUGH CHAT")

result = chat(
    "Compare these two products",
    [sony, jbl]
)

assert result["intent"] == "product_comparison"

assert result["comparison"] is not None

assert len(result["comparison"]["products"]) == 2
assert result["comparison"]["recommended_index"] == 0

assert "₹491" in result["reply"]

print(result["reply"])

success()


# ==================================================
# TEST 13: DIRECT COMPARISON ENDPOINT
# ==================================================

print("\nTEST 13: DIRECT COMPARISON ENDPOINT")

result = post(
    "/api/compare",
    {
        "session_id": session_id,
        "products": [sony, jbl]
    }
)

assert result["intent"] == "product_comparison"

comparison = result["comparison"]

assert comparison is not None

price_row = next(
    row for row in comparison["rows"]
    if row["label"] == "Price"
)

rating_row = next(
    row for row in comparison["rows"]
    if row["label"] == "Rating"
)

assert price_row["winner_index"] == 1

assert rating_row["winner_index"] == 0

success()


# ==================================================
# TEST 14: INSUFFICIENT COMPARISON PRODUCTS
# ==================================================

print("\nTEST 14: INSUFFICIENT COMPARISON PRODUCTS")

result = chat(
    "Compare these products",
    [sony]
)

assert result["comparison"] is None

assert "at least two products" in result["reply"]

success()


# ==================================================
# TEST 15: AMBIGUOUS CURRENT PRODUCT
# ==================================================

print("\nTEST 15: AMBIGUOUS CURRENT PRODUCT")

result = chat(
    "Tell me about this product",
    [sony, jbl]
)

assert result["intent"] == "product_analysis"

assert "multiple products" in result["reply"]

success()


# ==================================================
# TEST 16: NO WEBSITE DATA
# ==================================================

print("\nTEST 16: NO WEBSITE DATA")

result = chat(
    "Tell me about this product"
)

assert result["recommendations"] == []

assert result["products_received"] == 0

assert "Open a product page" in result["reply"]

success()


# ==================================================
# TEST 17: RESET THROUGH CONVERSATION
# ==================================================

print("\nTEST 17: RESET THROUGH CONVERSATION")

result = chat("Forget my previous requirements")

assert result["intent"] == "reset_preferences"

assert result["preferences"]["budget"] is None

assert result["preferences"]["brand"] is None

assert result["preferences"]["features"] == []

success()


# ==================================================
# TEST 18: EMPTY MESSAGE VALIDATION
# ==================================================

print("\nTEST 18: EMPTY MESSAGE VALIDATION")

response = requests.post(
    BASE_URL + "/api/chat",
    json={
        "session_id": session_id,
        "message": "",
        "products": []
    },
    timeout=10
)

assert response.status_code == 400

assert "error" in response.json()

success()


# ==================================================
# TEST 19: INVALID PRODUCT DATA
# ==================================================

print("\nTEST 19: INVALID PRODUCT DATA")

response = requests.post(
    BASE_URL + "/api/chat",
    json={
        "session_id": session_id,
        "message": "Find headphones",
        "products": "invalid"
    },
    timeout=10
)

assert response.status_code == 400

success()


# ==================================================
# TEST 20: SESSION ISOLATION
# ==================================================

print("\nTEST 20: SESSION ISOLATION")

chat(
    "Find Sony headphones under 3000 rupees",
    products
)

new_session = post(
    "/api/session",
    {}
)

assert new_session["session_id"] != session_id

result = post(
    "/api/chat",
    {
        "session_id": new_session["session_id"],
        "message": "Hi BuyBuddy!",
        "products": []
    }
)

assert result["preferences"]["budget"] is None

assert result["preferences"]["brand"] is None

assert result["preferences"]["category"] is None

assert result["preferences"]["features"] == []

assert result["comparison"] is None

assert result["intent"] == "greeting"

success()


# ==================================================
# FINAL TEST RESULTS
# ==================================================

print("\n" + "=" * 60)

print("BUYBUDDY FULL API TEST RESULTS")

print("Total tests: 20")

print("Passed:", passed)

print("Failed:", 20 - passed)

print("\nAll comprehensive API tests passed!")
