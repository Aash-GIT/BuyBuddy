
from product_normalizer import normalize_product

from recommendation import get_recommendations

from response_engine import (
    format_price,
    format_rating,
    greeting_response,
    product_analysis_response,
    budget_analysis_response,
    feature_inquiry_response,
    purchase_evaluation_response,
    recommendation_response,
    acknowledgement_response
)


# Real Amazon product from our previous test
product = normalize_product({
    "title": (
        "soundcore by Anker Q20i Hybrid "
        "Active Noise Cancelling Headphones, Blue"
    ),
    "price": "₹4,999.00",
    "rating": "4 out of 5"
})


preferences = {
    "category": "headphones",
    "budget": 3000,
    "brand": None,
    "features": ["noise cancellation"]
}


# TEST 1
print("\nTEST 1: CURRENCY FORMATTING")

assert format_price(4999) == "₹4,999"

assert format_price(2499.50) == "₹2,499.50"

assert format_price(None) == "Unavailable"

print("PASS")


# TEST 2
print("\nTEST 2: RATING FORMATTING")

assert format_rating(4.0) == "4.0/5"

assert format_rating(None) == "Unavailable"

assert format_rating(7) == "Unavailable"

print("PASS")


# TEST 3
print("\nTEST 3: PRODUCT ANALYSIS\n")

reply = product_analysis_response(product)

print(reply)

assert "Soundcore by Anker" in reply

assert "₹4,999" in reply

assert "4.0/5" in reply

assert "$" not in reply

print("\nPASS")


# TEST 4
print("\nTEST 4: PRODUCT ABOVE BUDGET\n")

reply = budget_analysis_response(
    product,
    preferences
)

print(reply)

assert "₹1,999" in reply

assert "above your budget" in reply

print("\nPASS")


# TEST 5
print("\nTEST 5: PRODUCT WITHIN BUDGET\n")

higher_budget = {
    **preferences,
    "budget": 6000
}

reply = budget_analysis_response(
    product,
    higher_budget
)

print(reply)

assert "₹1,001" in reply

assert "within your budget" in reply

print("\nPASS")


# TEST 6
print("\nTEST 6: EXACT BUDGET MATCH")

exact_budget = {
    **preferences,
    "budget": 4999
}

reply = budget_analysis_response(
    product,
    exact_budget
)

assert "exactly equal" in reply

print("PASS")


# TEST 7
print("\nTEST 7: UNKNOWN BUDGET")

reply = budget_analysis_response(
    product,
    {"budget": None}
)

assert "maximum budget" in reply

print("PASS")


# TEST 8
print("\nTEST 8: UNKNOWN PRICE")

unknown_price_product = {
    **product,
    "price": None
}

reply = budget_analysis_response(
    unknown_price_product,
    preferences
)

assert "price is unavailable" in reply

print("PASS")


# TEST 9
print("\nTEST 9: FEATURE INQUIRY\n")

reply = feature_inquiry_response(product)

print(reply)

assert "Hybrid active noise cancellation" in reply

print("\nPASS")


# TEST 10
print("\nTEST 10: PURCHASE EVALUATION\n")

reply = purchase_evaluation_response(
    product,
    preferences
)

print(reply)

assert "₹1,999" in reply

assert "alternatives within your budget" in reply

print("\nPASS")


# TEST 11
print("\nTEST 11: RECOMMENDATION EXPLANATIONS\n")

products = [

    normalize_product({
        "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
        "price": "₹2,990",
        "rating": "4.5 out of 5"
    }),

    normalize_product({
        "title": "JBL Tune 510BT Wireless Headphones",
        "price": "₹2,499",
        "rating": "4.3 out of 5"
    }),

    product
]


shopping_preferences = {
    "category": "headphones",
    "budget": 3000,
    "brand": None,
    "features": ["wireless"]
}


recommendations = get_recommendations(
    products,
    shopping_preferences
)


reply = recommendation_response(
    recommendations,
    shopping_preferences
)

print(reply)

assert "Sony WH-CH520" in reply

assert "JBL Tune 510BT" in reply

assert "₹2,990" in reply

assert "₹2,499" in reply

assert "₹4,999" not in reply

print("\nPASS")


# TEST 12
print("\nTEST 12: NO PRODUCT AVAILABLE")

assert "Open a product page" in (
    product_analysis_response(None)
)

print("PASS")


# TEST 13
print("\nTEST 13: GREETING")

assert "BuyBuddy" in greeting_response()

print("PASS")


# TEST 14
print("\nTEST 14: ACKNOWLEDGEMENT")

assert "welcome" in acknowledgement_response()

print("PASS")


# TEST 15
print("\nTEST 15: UNKNOWN FEATURES")

unknown_features_product = {
    **product,
    "features": []
}

reply = feature_inquiry_response(
    unknown_features_product
)

assert "couldn't verify" in reply

print("PASS")


# TEST 16
print("\nTEST 16: NO RECOMMENDATIONS")

reply = recommendation_response(
    [],
    shopping_preferences
)

assert "couldn't confirm" in reply

print("PASS")


print("\n" + "=" * 60)

print("Total tests: 16")

print("Passed: 16")

print("Failed: 0")

print("\nAll grounded response tests passed!")
