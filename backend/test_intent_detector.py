
from intent_detector import detect_intent


test_cases = [

    (
        "Hi BuyBuddy!",
        "greeting"
    ),

    (
        "I want wireless headphones under 3000",
        "product_discovery"
    ),

    (
        "Tell me about the product I am currently viewing.",
        "product_analysis"
    ),

    (
        "Is this product within my budget of 3000 rupees?",
        "budget_analysis"
    ),

    (
        "What features does this product have?",
        "feature_inquiry"
    ),

    (
        "Compare Sony and JBL headphones",
        "product_comparison"
    ),

    (
        "Is this product worth buying?",
        "purchase_evaluation"
    ),

    (
        "Only Sony please",
        "preference_refinement"
    ),

    (
        "Show me something cheaper",
        "budget_refinement"
    ),

    (
        "Forget my previous requirements",
        "reset_preferences"
    ),

    (
        "Thank you BuyBuddy",
        "acknowledgement"
    ),

    (
        "Does this product have Bluetooth?",
        "feature_inquiry"
    ),

    (
        "Should I buy this?",
        "purchase_evaluation"
    ),

    (
        "Can I afford this product?",
        "budget_analysis"
    ),

    (
        "What can you do?",
        "general_conversation"
    ),

    (
        "Find me a laptop under 50000",
        "product_discovery"
    ),

    (
        "Which one is better?",
        "product_comparison"
    ),

    (
        "What is the price of this product?",
        "product_analysis"
    ),

    (
        "Reset my preferences",
        "reset_preferences"
    ),

    (
        "",
        "general_conversation"
    )
]


passed = 0

failed = 0


print("BUYBUDDY INTENT DETECTION TESTS")
print("=" * 60)


for index, (message, expected) in enumerate(
    test_cases,
    start=1
):

    detected = detect_intent(message)

    success = detected == expected

    if success:
        passed += 1
        status = "PASS"
    else:
        failed += 1
        status = "FAIL"

    print(f"\nTEST {index}: {status}")

    print("Message:", message)

    print("Expected:", expected)

    print("Detected:", detected)


print("\n" + "=" * 60)

print("Total tests:", len(test_cases))

print("Passed:", passed)

print("Failed:", failed)

print(
    "Accuracy:",
    round(passed / len(test_cases) * 100, 2),
    "%"
)


assert failed == 0, "Some intent detection tests failed!"


print("\nAll intent detection tests passed!")
