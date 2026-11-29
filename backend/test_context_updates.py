
from context_engine import (
    analyze_context,
    apply_context_changes
)


original_preferences = {
    "category": "headphones",
    "budget": 5000,
    "brand": "Sony",
    "features": [
        "wireless",
        "noise cancellation"
    ]
}


def update(message, preferences=None):

    if preferences is None:

        preferences = original_preferences

    context = analyze_context(
        message,
        preferences
    )

    return apply_context_changes(
        preferences,
        context
    )


tests = [

    (
        "Update shorthand budget",
        lambda: update(
            "My budget is 3k"
        )["budget"] == 3000
    ),

    (
        "Reduce budget by percentage",
        lambda: update(
            "Reduce my budget by 20%"
        )["budget"] == 4000
    ),

    (
        "Increase budget by amount",
        lambda: update(
            "Increase my budget by 500"
        )["budget"] == 5500
    ),

    (
        "Clear budget restriction",
        lambda: update(
            "No budget limit"
        )["budget"] is None
    ),

    (
        "Clear brand restriction",
        lambda: update(
            "Any brand is fine"
        )["brand"] is None
    ),

    (
        "Remove wireless preference",
        lambda: update(
            "I don't need wireless anymore"
        )["features"] == [
            "noise cancellation"
        ]
    ),

    (
        "Remove noise cancellation preference",
        lambda: update(
            "Remove noise cancellation"
        )["features"] == [
            "wireless"
        ]
    ),

    (
        "Preserve product category",
        lambda: update(
            "Any brand is fine"
        )["category"] == "headphones"
    ),

    (
        "Preserve unrelated preferences",
        lambda: (
            update(
                "My budget is 3k"
            )["brand"] == "Sony"

            and

            update(
                "My budget is 3k"
            )["features"] == [
                "wireless",
                "noise cancellation"
            ]
        )
    ),

    (
        "Apply combined preference changes",
        lambda: (
            update(
                "Any brand is fine, under 3k"
            )["budget"] == 3000

            and

            update(
                "Any brand is fine, under 3k"
            )["brand"] is None
        )
    ),

    (
        "Reject invalid budget changes",
        lambda: update(
            "Reduce my budget by 6000"
        )["budget"] == 5000
    ),

    (
        "Preserve budget for cheaper request",
        lambda: update(
            "Something cheaper"
        )["budget"] == 5000
    ),

    (
        "Preserve preferences for greeting",
        lambda: update(
            "Hi BuyBuddy"
        ) == original_preferences
    ),

    (
        "Do not mutate original preferences",
        lambda: (
            update(
                "Any brand is fine"
            )["brand"] is None

            and

            original_preferences["brand"] == "Sony"

            and

            original_preferences["budget"] == 5000

            and

            original_preferences["features"] == [
                "wireless",
                "noise cancellation"
            ]
        )
    )
]


passed = 0

for index, (name, test) in enumerate(tests, 1):

    try:

        assert test()

        print(f"TEST {index}: {name} - PASS")

        passed += 1

    except Exception as error:

        print(f"TEST {index}: {name} - FAIL")

        print("Error:", error)


print("\n" + "=" * 60)

print("CONTEXT UPDATE TEST RESULTS")

print("Total tests:", len(tests))

print("Passed:", passed)

print("Failed:", len(tests) - passed)

assert passed == len(tests), "Some tests failed."


# ==================================================
# DEMONSTRATE MULTI-TURN CONVERSATION
# ==================================================

print("\nMULTI-TURN CONVERSATION DEMO")

current_preferences = {
    "category": "headphones",
    "budget": 5000,
    "brand": "Sony",
    "features": [
        "wireless",
        "noise cancellation"
    ]
}

messages = [

    "Reduce my budget by 20%",

    "Any brand is fine",

    "I don't need wireless anymore",

    "Increase my budget by 500",

    "No budget limit"
]

for message in messages:

    current_preferences = update(
        message,
        current_preferences
    )

    print("\nUser:", message)

    print("Updated preferences:")

    print(current_preferences)
