
import requests


BASE_URL = "http://127.0.0.1:5000"

passed = 0
failed = 0


# ==================================================
# 1. SAMPLE WEBSITE PRODUCTS
# ==================================================

products = [

    {
        "title": "Sony WH-CH520 Wireless Bluetooth Headphones",
        "price": "₹2,990",
        "rating": "4.5 out of 5"
    },

    {
        "title": "JBL Tune 510BT Wireless Headphones",
        "price": "₹2,499",
        "rating": "4.3 out of 5"
    },

    {
        "title": "Soundcore by Anker Q20i Hybrid Active Noise Cancelling Headphones",
        "price": "₹4,999",
        "rating": "4.0 out of 5"
    },

    {
        "title": "Bose Wireless Headphones",
        "price": "₹15,000",
        "rating": "4.7 out of 5"
    }
]


# ==================================================
# 2. API HELPER FUNCTIONS
# ==================================================

def post(endpoint, data):

    response = requests.post(

        BASE_URL + endpoint,

        json=data,

        timeout=180
    )

    response.raise_for_status()

    return response.json()


def create_session():

    result = post("/api/session", {})

    return result["session_id"]


session_id = create_session()


def chat(message, product_list=None):

    global session_id

    result = post(

        "/api/chat",

        {
            "session_id": session_id,

            "message": message,

            "products": (
                product_list
                if product_list is not None
                else products
            )
        }
    )

    session_id = result["session_id"]

    print("User:", message)

    print("Intent:", result["intent"])

    print("Preferences:", result["preferences"])

    print("Reply:", result["reply"])

    return result


def reset():

    global session_id

    result = post(

        "/api/reset",

        {"session_id": session_id}
    )

    session_id = result["session_id"]

    return result


def run_test(name, function):

    global passed, failed

    print("\n" + "=" * 60)

    print(name)

    print("=" * 60)

    try:

        function()

        passed += 1

        print("\nPASS")

    except Exception as error:

        failed += 1

        print("\nFAIL:", repr(error))


# ==================================================
# 3. CONTEXTUAL API TESTS
# ==================================================

def test_1():

    response = requests.get(
        BASE_URL,
        timeout=10
    )

    response.raise_for_status()

    result = response.json()

    assert result["engines"][
        "contextual_intelligence"
    ] is True


def test_2():

    reset()

    result = chat(
        "Find wireless headphones under 3k"
    )

    preferences = result["preferences"]

    assert result["intent"] == "product_discovery"

    assert preferences["budget"] == 3000

    assert preferences["category"] == "headphones"

    assert "wireless" in preferences["features"]

    assert len(result["recommendations"]) == 2

    assert all(
        product["price"] <= 3000
        for product in result["recommendations"]
    )


def test_3():

    result = chat("My budget is 1.5k")

    assert result["intent"] == "budget_refinement"

    assert result["preferences"]["budget"] == 1500

    assert result["recommendations"] == []


def test_4():

    result = chat("My budget is 1 lakh")

    assert result["preferences"]["budget"] == 100000


def test_5():

    chat("My budget is 5k")

    result = chat("Increase my budget by 500")

    assert result["preferences"]["budget"] == 5500


def test_6():

    chat("My budget is 5k")

    result = chat("Reduce my budget by 500")

    assert result["preferences"]["budget"] == 4500


def test_7():

    chat("My budget is 5k")

    result = chat("Reduce my budget by 20%")

    assert result["preferences"]["budget"] == 4000


def test_8():

    chat("My budget is 5k")

    result = chat("Increase my budget by 10%")

    assert result["preferences"]["budget"] == 5500


def test_9():

    reset()

    result = chat(
        "Find wireless Sony headphones under 5k"
    )

    assert result["preferences"]["brand"].lower() == "sony"

    result = chat("Any brand is fine")

    preferences = result["preferences"]

    assert preferences["brand"] is None

    assert preferences["budget"] == 5000

    assert preferences["category"] == "headphones"

    assert "wireless" in preferences["features"]

    assert len(result["recommendations"]) == 3


def test_10():

    reset()

    chat(
        "Find wireless headphones under 5k"
    )

    result = chat(
        "I don't need wireless anymore"
    )

    assert "wireless" not in (
        result["preferences"]["features"]
    )

    assert result["preferences"]["budget"] == 5000

    assert result["preferences"]["category"] == "headphones"


def test_11():

    reset()

    chat(
        "Find Sony headphones under 5k"
    )

    result = chat("No budget limit")

    assert result["preferences"]["budget"] is None

    assert result["preferences"]["brand"].lower() == "sony"

    assert result["preferences"]["category"] == "headphones"


def test_12():

    reset()

    chat(
        "Find Sony headphones under 5k"
    )

    result = chat("Forget my budget")

    assert result["intent"] == "budget_refinement"

    assert result["preferences"]["budget"] is None

    assert result["preferences"]["brand"].lower() == "sony"

    assert result["preferences"]["category"] == "headphones"

    assert len(result["conversation_history"]) >= 4


def test_13():

    reset()

    chat(
        "Find wireless Sony headphones under 5k"
    )

    result = chat(
        "Any brand is fine, under 3k"
    )

    preferences = result["preferences"]

    assert preferences["brand"] is None

    assert preferences["budget"] == 3000

    assert preferences["category"] == "headphones"

    assert "wireless" in preferences["features"]

    assert len(result["recommendations"]) == 2


def test_14():

    reset()

    chat(
        "Find headphones under 5k"
    )

    result = chat(
        "Show me something cheaper"
    )

    recommendations = result["recommendations"]

    prices = [
        product["price"]
        for product in recommendations
    ]

    assert result["intent"] == "budget_refinement"

    assert len(prices) == 3

    assert prices == sorted(prices)

    assert all(price < 5000 for price in prices)

    assert result["preferences"]["budget"] == 5000

    assert "ranks highest according to" not in result["reply"]


def test_15():

    reset()

    result = chat("Something cheaper")

    assert result["recommendations"] == []

    assert result["preferences"]["budget"] is None

    assert "budget" in result["reply"].lower()


def test_16():

    reset()

    chat("My budget is 3k")

    result = chat(
        "Reduce my budget by 5000"
    )

    assert result["preferences"]["budget"] == 3000

    assert result["recommendations"] == []

    assert "invalid budget" in result["reply"].lower()


def test_17():

    reset()

    result = chat(
        "Increase my budget by 500"
    )

    assert result["preferences"]["budget"] is None

    assert result["recommendations"] == []

    assert "previous budget" in result["reply"].lower()


def test_18():

    reset()

    result = chat(

        "Compare these products under 3k",

        products[:3]
    )

    assert result["intent"] == "product_comparison"

    assert result["preferences"]["budget"] == 3000

    assert result["preferences"]["brand"] is None

    assert result["preferences"]["category"] is None

    assert result["preferences"]["features"] == []

    comparison = result["comparison"]

    assert comparison is not None

    assert len(comparison["products"]) == 3

    recommended_index = comparison["recommended_index"]

    assert recommended_index is not None

    recommended_product = comparison["products"][
        recommended_index
    ]

    assert recommended_product["price"] <= 3000


def test_19():

    reset()

    result = chat(
        "Find Sony headphones under 3k"
    )

    assert result["preferences"]["budget"] == 3000

    assert result["preferences"]["brand"].lower() == "sony"

    original_session = session_id

    other_session = create_session()

    assert original_session != other_session

    result = post(

        "/api/chat",

        {
            "session_id": other_session,

            "message": "Hi BuyBuddy!",

            "products": []
        }
    )

    assert result["preferences"]["budget"] is None

    assert result["preferences"]["brand"] is None

    assert result["preferences"]["category"] is None

    assert result["preferences"]["features"] == []

    result = chat("Hi BuyBuddy!", [])

    assert result["preferences"]["budget"] == 3000

    assert result["preferences"]["brand"].lower() == "sony"


def test_20():

    reset()

    chat(
        "Find wireless Sony headphones under 5k"
    )

    result = chat("Start over")

    preferences = result["preferences"]

    assert result["intent"] == "reset_preferences"

    assert preferences["budget"] is None

    assert preferences["brand"] is None

    assert preferences["category"] is None

    assert preferences["features"] == []

    assert result["recommendations"] == []

    assert result["comparison"] is None

    assert len(result["conversation_history"]) == 2


# ==================================================
# 4. EXECUTE ALL TESTS
# ==================================================

tests = [

    ("TEST 1: CONTEXT ENGINE AVAILABILITY", test_1),

    ("TEST 2: SHORTHAND BUDGET 3K", test_2),

    ("TEST 3: DECIMAL SHORTHAND BUDGET", test_3),

    ("TEST 4: LAKH BUDGET", test_4),

    ("TEST 5: ABSOLUTE BUDGET INCREASE", test_5),

    ("TEST 6: ABSOLUTE BUDGET REDUCTION", test_6),

    ("TEST 7: PERCENTAGE BUDGET REDUCTION", test_7),

    ("TEST 8: PERCENTAGE BUDGET INCREASE", test_8),

    ("TEST 9: BRAND PREFERENCE REMOVAL", test_9),

    ("TEST 10: FEATURE PREFERENCE REMOVAL", test_10),

    ("TEST 11: BUDGET LIMIT REMOVAL", test_11),

    ("TEST 12: FORGET BUDGET WITHOUT RESET", test_12),

    ("TEST 13: COMBINED PREFERENCE CHANGES", test_13),

    ("TEST 14: CHEAPER ALTERNATIVES", test_14),

    ("TEST 15: CHEAPER WITHOUT REFERENCE BUDGET", test_15),

    ("TEST 16: INVALID BUDGET REDUCTION", test_16),

    ("TEST 17: RELATIVE CHANGE WITHOUT BUDGET", test_17),

    ("TEST 18: CONTEXTUAL PRODUCT COMPARISON", test_18),

    ("TEST 19: CONTEXTUAL SESSION ISOLATION", test_19),

    ("TEST 20: COMPLETE CONVERSATION RESET", test_20)
]


for name, function in tests:

    run_test(name, function)


# ==================================================
# 5. FINAL TEST REPORT
# ==================================================

print("\n" + "=" * 60)

print("BUYBUDDY CONTEXTUAL API TEST RESULTS")

print("=" * 60)

print("Total tests:", len(tests))

print("Passed:", passed)

print("Failed:", failed)

print(
    "Pass rate:",
    round(passed / len(tests) * 100, 2),
    "%"
)

if failed == 0:

    print("\nAll contextual API tests passed!")

else:

    print("\nSome contextual API tests require correction.")

assert failed == 0, "Contextual API testing failed."
