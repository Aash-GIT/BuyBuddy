
from context_engine import (
    parse_amount,
    analyze_context
)


preferences = {
    "category": "headphones",
    "budget": 5000,
    "brand": "Sony",
    "features": [
        "wireless",
        "noise cancellation"
    ]
}


tests = [

    ("Parse 3k",
     lambda: parse_amount("3k") == 3000),

    ("Parse 1.5k",
     lambda: parse_amount("1.5k") == 1500),

    ("Parse 1 lakh",
     lambda: parse_amount("1 lakh") == 100000),

    ("Parse Indian currency",
     lambda: parse_amount("₹5,000") == 5000),

    ("Parse invalid amount",
     lambda: parse_amount("hello") is None),

    ("Parse zero amount",
     lambda: parse_amount("0") is None),

    ("Explicit shorthand budget",
     lambda: analyze_context(
         "Find headphones under 3k",
         preferences
     )["budget_operation"]["value"] == 3000),

    ("Increase budget to 8k",
     lambda: analyze_context(
         "Increase my budget to 8k",
         preferences
     )["budget_operation"]["value"] == 8000),

    ("Reduce budget by 20 percent",
     lambda: analyze_context(
         "Reduce my budget by 20%",
         preferences
     )["budget_operation"]["value"] == 4000),

    ("Increase budget by 10 percent",
     lambda: analyze_context(
         "Increase my budget by 10%",
         preferences
     )["budget_operation"]["value"] == 5500),

    ("Reduce budget by 500",
     lambda: analyze_context(
         "Reduce my budget by 500",
         preferences
     )["budget_operation"]["value"] == 4500),

    ("Increase budget by 2k",
     lambda: analyze_context(
         "Increase my budget by 2k",
         preferences
     )["budget_operation"]["value"] == 7000),

    ("Reject negative resulting budget",
     lambda: analyze_context(
         "Reduce my budget by 6000",
         preferences
     )["budget_operation"]["action"] == "clarify"),

    ("Reject 100 percent budget reduction",
     lambda: analyze_context(
         "Reduce my budget by 100%",
         preferences
     )["budget_operation"]["action"] == "clarify"),

    ("Relative change without existing budget",
     lambda: analyze_context(
         "Increase my budget by 500",
         {}
     )["budget_operation"]["reason"] == "missing_budget"),

    ("Remove budget restriction",
     lambda: analyze_context(
         "No budget limit",
         preferences
     )["budget_operation"]["action"] == "clear"),

    ("Remove brand restriction",
     lambda: analyze_context(
         "Any brand is fine",
         preferences
     )["clear_brand"] is True),

    ("Remove wireless feature",
     lambda: analyze_context(
         "I don't need wireless anymore",
         preferences
     )["removed_features"] == ["wireless"]),

    ("Remove noise cancellation feature",
     lambda: analyze_context(
         "Remove noise cancellation",
         preferences
     )["removed_features"] == ["noise cancellation"]),

    ("Detect cheaper alternatives",
     lambda: analyze_context(
         "Show me cheaper alternatives",
         preferences
     )["cheaper_requested"] is True),

    ("Ordinary greeting",
     lambda: analyze_context(
         "Hi BuyBuddy",
         preferences
     )["has_contextual_change"] is False),

    ("Combined preference changes",
     lambda: (
         analyze_context(
             "Any brand is fine, under 3k",
             preferences
         )["clear_brand"] is True
         and
         analyze_context(
             "Any brand is fine, under 3k",
             preferences
         )["budget_operation"]["value"] == 3000
     ))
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

print("CONTEXT ENGINE TEST RESULTS")

print("Total tests:", len(tests))

print("Passed:", passed)

print("Failed:", len(tests) - passed)

assert passed == len(tests), "Some context tests failed."
