
import json

from product_normalizer import normalize_products

from comparison_engine import (
    compare_products,
    comparison_response,
    find_winner
)


products = normalize_products([

    {
        "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
        "price": "₹2,990",
        "rating": "4.5 out of 5"
    },

    {
        "title": "JBL Tune 510BT Wireless Headphones",
        "price": "₹2,499",
        "rating": "4.3 out of 5"
    }

])


preferences = {
    "category": "headphones",
    "budget": 3000,
    "brand": None,
    "features": ["wireless"]
}


# Helper function to retrieve a comparison row
def get_row(comparison, label):

    return next(
        row
        for row in comparison["rows"]
        if row["label"] == label
    )


# TEST 1
print("\nTEST 1: BASIC PRODUCT COMPARISON")

comparison = compare_products(
    products,
    preferences
)

assert comparison is not None

assert len(comparison["products"]) == 2

print("PASS")


# TEST 2
print("\nTEST 2: PRICE COMPARISON")

price_row = get_row(comparison, "Price")

assert price_row["values"] == [
    "₹2,990",
    "₹2,499"
]

assert price_row["winner_index"] == 1

print("PASS")


# TEST 3
print("\nTEST 3: RATING COMPARISON")

rating_row = get_row(comparison, "Rating")

assert rating_row["values"] == [
    "4.5/5",
    "4.3/5"
]

assert rating_row["winner_index"] == 0

print("PASS")


# TEST 4
print("\nTEST 4: FEATURE COMPARISON")

wireless_row = get_row(
    comparison,
    "Wireless"
)

assert wireless_row["values"] == [
    "Yes",
    "Yes"
]

bluetooth_row = get_row(
    comparison,
    "Bluetooth"
)

assert bluetooth_row["values"] == [
    "Yes",
    "Not verified"
]

print("PASS")


# TEST 5
print("\nTEST 5: BUDGET COMPARISON")

budget_row = get_row(
    comparison,
    "Budget"
)

assert budget_row["values"] == [
    "Within budget",
    "Within budget"
]

print("PASS")


# TEST 6
print("\nTEST 6: RECOMMENDED PRODUCT")

assert comparison["recommended_index"] == 0

print("Recommended:", products[0]["name"])

print("PASS")


# TEST 7
print("\nTEST 7: COMPARISON EXPLANATION\n")

reply = comparison_response(comparison)

print(reply)

assert "₹491" in reply

assert "₹2,499" in reply

assert "4.5/5" in reply

print("\nPASS")


# TEST 8
print("\nTEST 8: SINGLE PRODUCT")

assert compare_products(
    [products[0]],
    preferences
) is None

print("PASS")


# TEST 9
print("\nTEST 9: NO PRODUCTS")

assert compare_products(
    [],
    preferences
) is None

print("PASS")


# TEST 10
print("\nTEST 10: MISSING PRICE")

missing_price_products = [

    products[0],

    {
        **products[1],
        "price": None
    }

]

result = compare_products(
    missing_price_products,
    preferences
)

price_row = get_row(result, "Price")

assert price_row["values"][1] == "Unavailable"

assert price_row["winner_index"] is None

print("PASS")


# TEST 11
print("\nTEST 11: MISSING RATING")

missing_rating_products = [

    products[0],

    {
        **products[1],
        "rating": None
    }

]

result = compare_products(
    missing_rating_products,
    preferences
)

rating_row = get_row(result, "Rating")

assert rating_row["values"][1] == "Unavailable"

assert rating_row["winner_index"] is None

print("PASS")


# TEST 12
print("\nTEST 12: PRICE AND RATING TIES")

assert find_winner(
    [2990, 2990],
    prefer_lower=True
) is None

assert find_winner(
    [4.5, 4.5]
) is None

print("PASS")


# TEST 13
print("\nTEST 13: BOTH PRODUCTS OVER BUDGET")

low_budget = {
    **preferences,
    "budget": 1000
}

result = compare_products(
    products,
    low_budget
)

assert result["recommended_index"] is None

print("PASS")


# TEST 14
print("\nTEST 14: DIFFERENT CURRENCIES")

different_currency_products = [

    products[0],

    {
        **products[1],
        "currency": "USD"
    }

]

result = compare_products(
    different_currency_products,
    preferences
)

assert get_row(
    result,
    "Price"
)["winner_index"] is None

assert result["recommended_index"] is None

print("PASS")


# TEST 15
print("\nTEST 15: ORIGINAL DATA NOT MODIFIED")

assert "_comparison_index" not in products[0]

assert "_comparison_index" not in products[1]

print("PASS")


# TEST 16
print("\nTEST 16: DIFFERENT PRODUCT CATEGORIES")

different_category_products = [

    products[0],

    {
        **products[1],
        "category": "speakers"
    }

]

result = compare_products(
    different_category_products,
    preferences
)

assert result["recommended_index"] is None

print("PASS")


# Display complete JSON for frontend compatibility
print("\nFINAL COMPARISON JSON\n")

print(
    json.dumps(
        comparison,
        indent=4,
        ensure_ascii=False
    )
)


print("\n" + "=" * 60)

print("Total tests: 16")

print("Passed: 16")

print("Failed: 0")

print("\nAll product comparison tests passed!")
