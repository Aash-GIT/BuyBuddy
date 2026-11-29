
from product_normalizer import normalize_products
import json


products = [
    {
        "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
        "price": "₹2,990",
        "rating": "4.5 out of 5 stars",
        "image": "",
        "url": ""
    },
    {
        "title": "JBL Tune 510BT Wireless Headphones",
        "price": "₹2,499",
        "rating": "4.3 out of 5 stars",
        "image": "",
        "url": ""
    },
    {
        "title": "Bose QuietComfort Noise Cancellation Headphones",
        "price": "₹15,000",
        "rating": "4.8 out of 5 stars",
        "image": "",
        "url": ""
    },
    {
        "title": "Sony Wireless Headphones",
        "price": "Unavailable",
        "rating": None
    }
]


normalized = normalize_products(products)

print("NORMALIZED PRODUCTS\n")

print(json.dumps(normalized, indent=4))


assert normalized[0]["price"] == 2990.0
assert normalized[0]["rating"] == 4.5
assert normalized[0]["brand"] == "Sony"
assert normalized[0]["category"] == "headphones"
assert "wireless" in normalized[0]["features"]

assert normalized[1]["price"] == 2499.0
assert normalized[2]["price"] == 15000.0

assert normalized[3]["price"] is None
assert normalized[3]["rating"] is None

print("\nAll normalization tests passed!")
