
from product_normalizer import normalize_product
import json


product = {
    "title": (
        "soundcore by Anker Q20i Hybrid "
        "Active Noise Cancelling Headphones, Blue"
    ),
    "price": "₹4,999.00",
    "rating": "4 out of 5"
}


result = normalize_product(product)

print("NORMALIZED REAL PRODUCT\n")

print(json.dumps(result, indent=4))


assert result["brand"] == "Soundcore by Anker"

assert result["price"] == 4999.0

assert result["currency"] == "INR"

assert result["rating"] == 4.0

assert result["category"] == "headphones"

assert "noise cancellation" in result["features"]

assert "active noise cancellation" in result["features"]

assert "hybrid active noise cancellation" in result["features"]


# Test incorrect brand detection
unknown_product = normalize_product({
    "title": "Wireless Noise Cancelling Headphones",
    "price": "₹1,999",
    "rating": "4.2 out of 5"
})

assert unknown_product["brand"] == ""


# Test invalid rating
invalid_rating_product = normalize_product({
    "title": "Sony Wireless Headphones",
    "price": "₹2,999",
    "rating": "-4"
})

assert invalid_rating_product["rating"] is None


print("\nAll real product tests passed!")
