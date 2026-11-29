
from recommendation import get_recommendations

products = [
    {
        "name": "JBL Tune 510BT",
        "price": 2499,
        "category": "headphones",
        "brand": "JBL",
        "rating": 4.3,
        "features": ["wireless", "bluetooth", "40 hour battery"]
    },
    {
        "name": "Sony WH-CH520",
        "price": 2990,
        "category": "headphones",
        "brand": "Sony",
        "rating": 4.5,
        "features": ["wireless", "bluetooth", "50 hour battery"]
    },
    {
        "name": "Bose QuietComfort",
        "price": 15000,
        "category": "headphones",
        "brand": "Bose",
        "rating": 4.8,
        "features": ["wireless", "noise cancellation"]
    }
]

preferences = {
    "budget": 3000,
    "category": "headphones",
    "features": ["wireless"]
}

results = get_recommendations(products, preferences)

for product in results:
    print(product["name"], "-", product["price"], "-", product["match_score"])
