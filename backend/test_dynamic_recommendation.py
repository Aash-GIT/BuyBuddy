
from product_normalizer import normalize_products
from recommendation import get_recommendations


raw_products = [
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
    },
    {
        "title": "Sony Wireless Headphones",
        "price": "Unavailable",
        "rating": None
    },
    {
        "title": "boAt Wireless Headphones",
        "price": "₹1,499",
        "rating": None
    }
]


products = normalize_products(raw_products)


preferences = {
    "category": "headphones",
    "budget": 3000,
    "brand": None,
    "features": ["wireless"]
}


print("TEST 1: HEADPHONES UNDER 3000\n")

recommendations = get_recommendations(
    products,
    preferences
)

for product in recommendations:

    print(
        product["name"],
        "| Price:", product["price"],
        "| Rating:", product["rating"],
        "| Score:", product["match_score"]
    )


assert len(recommendations) == 3

assert recommendations[0]["brand"] == "Sony"

assert recommendations[1]["brand"] == "JBL"

assert recommendations[2]["brand"] == "boAt"

assert all(
    product["price"] <= 3000
    for product in recommendations
)


print("\nTEST 2: ONLY SONY\n")

preferences["brand"] = "Sony"

recommendations = get_recommendations(
    products,
    preferences
)

for product in recommendations:

    print(
        product["name"],
        "| Price:", product["price"],
        "| Score:", product["match_score"]
    )


assert len(recommendations) == 1

assert recommendations[0]["brand"] == "Sony"


print("\nTEST 3: ORIGINAL DATA NOT MODIFIED")

assert all(
    "match_score" not in product
    for product in products
)


print("\nAll dynamic recommendation tests passed!")
