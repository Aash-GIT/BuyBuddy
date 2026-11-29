
from flask import Flask, request, jsonify
from flask_cors import CORS

import re
import math

from ai_engine import get_ai_response
from preference_extractor import extract_preferences
from recommendation import get_recommendations
from product_normalizer import normalize_products
from intent_detector import detect_intent

from context_engine import (
    analyze_context,
    apply_context_changes,
    parse_amount
)

from conversation_memory import (
    create_session,
    get_session,
    update_preferences,
    add_to_history,
    get_conversation_history
)

from response_engine import (
    greeting_response,
    acknowledgement_response,
    product_analysis_response,
    budget_analysis_response,
    feature_inquiry_response,
    purchase_evaluation_response,
    recommendation_response,
    format_price
)

from comparison_engine import (
    compare_products,
    comparison_response
)


app = Flask(__name__)
CORS(app)


# ==================================================
# 1. BASIC HELPER FUNCTIONS
# ==================================================

def empty_preferences():

    return {
        "category": None,
        "budget": None,
        "brand": None,
        "features": []
    }


def clear_session(session):

    session["preferences"] = empty_preferences()

    session["history"] = []


def valid_budget(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


# ==================================================
# 2. PREFERENCE VALIDATION
# ==================================================

def sanitize_preferences(data):

    cleaned = empty_preferences()

    if not isinstance(data, dict):

        return cleaned

    category = data.get("category")

    brand = data.get("brand")

    budget = data.get("budget")

    features = data.get("features", [])

    if isinstance(category, str) and category.strip():

        cleaned["category"] = category.strip().lower()

    if isinstance(brand, str) and brand.strip():

        cleaned["brand"] = brand.strip()

    if valid_budget(budget):

        cleaned["budget"] = budget

    elif isinstance(budget, str):

        cleaned["budget"] = parse_amount(budget)

    if isinstance(features, list):

        cleaned["features"] = [

            feature.strip().lower()

            for feature in features

            if isinstance(feature, str)
            and feature.strip()
        ]

    return cleaned


# ==================================================
# 3. CATEGORY STANDARDIZATION
# ==================================================

def standardize_category(category, message):

    message = message.lower()

    if re.search(
        r"\b(?:earbuds?|earphones?|tws)\b",
        message
    ):

        return "earbuds"

    if re.search(
        r"\b(?:smartwatches?|smart watches)\b",
        message
    ):

        return "smartwatches"

    aliases = {

        "headphone": "headphones",

        "headset": "headphones",

        "headsets": "headphones",

        "earphone": "earbuds",

        "earphones": "earbuds",

        "earbud": "earbuds",

        "laptop": "laptops",

        "notebook": "laptops",

        "notebooks": "laptops",

        "mobile": "smartphones",

        "mobiles": "smartphones",

        "smartphone": "smartphones",

        "smartwatch": "smartwatches",

        "speaker": "speakers",

        "keyboard": "keyboards",

        "tablet": "tablets",

        "monitor": "monitors"
    }

    return aliases.get(category, category)


# ==================================================
# 4. ADDITIONAL EXPLICIT BUDGET DETECTION
# ==================================================

def extract_explicit_budget(message):

    amount_pattern = (
        r"((?:₹|rs\.?|inr)?\s*"
        r"\d[\d,]*(?:\.\d+)?"
        r"\s*(?:thousand|lakhs?|lacs?|k|l)?"
        r"\s*(?:rupees|inr)?)"
        r"(?![\w.%])"
    )

    patterns = [

        r"\bwithin\s+" + amount_pattern,

        r"\bbudget\s+(?:of\s+|is\s+|to\s+)?"
        + amount_pattern
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            message,
            re.IGNORECASE
        )

        if match:

            amount = parse_amount(
                match.group(1)
            )

            if amount is not None:

                return amount

    return None


# ==================================================
# 5. CONTEXTUAL PREFERENCE PROCESSING
# ==================================================

def process_preferences(
    session,
    message,
    intent,
    context
):

    extraction_intents = {

        "product_discovery",

        "preference_refinement",

        "budget_refinement"
    }

    budget_intents = extraction_intents | {

        "budget_analysis",

        "purchase_evaluation",

        "product_comparison"
    }

    budget_operation = context[
        "budget_operation"
    ]

    action = budget_operation["action"]

    # Preserve preferences for unrelated messages

    if intent not in budget_intents:

        return session["preferences"]

    # Do not modify memory for invalid budget requests

    if action == "clarify":

        return session["preferences"]

    new_preferences = empty_preferences()

    # Use Ollama for discovery and ordinary refinements.
    # Pure budget operations can bypass the LLM.

    needs_extraction = (

        intent == "product_discovery"

        or (

            intent == "preference_refinement"

            and not context["clear_brand"]

            and not context["removed_features"]
        )

        or (

            intent == "budget_refinement"

            and action == "none"

            and not context["cheaper_requested"]
        )
    )

    if needs_extraction:

        new_preferences = sanitize_preferences(
            extract_preferences(message)
        )

        new_preferences["category"] = (
            standardize_category(
                new_preferences["category"],
                message
            )
        )

    # Explicit contextual operations take priority
    # over LLM-generated budget values.

    if action != "none":

        new_preferences["budget"] = None

    else:

        explicit_budget = extract_explicit_budget(
            message
        )

        if explicit_budget is not None:

            new_preferences["budget"] = (
                explicit_budget
            )

    # Clear old brand and features when changing category

    old_category = session["preferences"].get(
        "category"
    )

    new_category = new_preferences.get(
        "category"
    )

    if (
        old_category
        and new_category
        and old_category != new_category
    ):

        session["preferences"]["brand"] = None

        session["preferences"]["features"] = []

    # Apply ordinary extracted preferences

    preferences = update_preferences(
        session,
        new_preferences
    )

    # Apply deterministic contextual operations

    preferences = apply_context_changes(
        preferences,
        context
    )

    session["preferences"] = preferences

    return preferences


# ==================================================
# 6. CONTEXTUAL RESPONSE GENERATION
# ==================================================

def contextual_confirmation(context):

    messages = []

    operation = context["budget_operation"]

    action = operation["action"]

    if action == "set":

        messages.append(

            "Your budget is now "

            + format_price(operation["value"])

            + "."
        )

    elif action == "clear":

        messages.append(
            "I've removed your budget limit."
        )

    if context["clear_brand"]:

        messages.append(
            "I'll consider all brands."
        )

    removed_features = context[
        "removed_features"
    ]

    if removed_features:

        messages.append(

            "I've removed these feature preferences: "

            + ", ".join(removed_features)

            + "."
        )

    return " ".join(messages)


def budget_clarification(context):

    reason = context[
        "budget_operation"
    ].get("reason")

    if reason == "missing_budget":

        return (
            "I don't have a previous budget to adjust. "
            "What is your maximum budget?"
        )

    if reason == "invalid_budget":

        return (
            "That change would produce an invalid budget. "
            "Please provide a positive budget amount."
        )

    return (
        "Could you clarify the budget amount "
        "you want to use?"
    )


# ==================================================
# 7. CHEAPER PRODUCT SELECTION
# ==================================================

def get_cheaper_recommendations(
    products,
    preferences
):

    reference_price = preferences.get(
        "budget"
    )

    if not valid_budget(reference_price):

        return None

    recommendations = get_recommendations(
        products,
        preferences
    )

    cheaper_products = [

        product

        for product in recommendations

        if valid_budget(product.get("price"))

        and product["price"] < reference_price
    ]

    cheaper_products.sort(

        key=lambda product: (

            product["price"],

            -product.get("match_score", 0)
        )
    )

    return cheaper_products[:5]


# ==================================================
# 8. CURRENT PRODUCT SELECTION
# ==================================================

def select_current_product(products):

    if len(products) == 1:

        return products[0]

    return None


# ==================================================
# 9. GENERAL AI CONVERSATION
# ==================================================

def general_ai_response(message):

    prompt = (

        f"User message: {message}\n\n"

        "You are BuyBuddy, a friendly shopping assistant.\n"

        "Explain shopping concepts and your capabilities.\n"

        "Do not invent specific product prices, ratings, "
        "specifications or availability.\n"

        "You cannot purchase products or modify carts.\n"

        "You can analyze supplied website product data.\n"

        "Keep the response concise."
    )

    try:

        return get_ai_response(prompt)

    except Exception as error:

        print("AI response error:", error)

        return (
            "I'm BuyBuddy, your shopping assistant. "
            "I can analyze products, check budgets "
            "and compare available options."
        )


# ==================================================
# 10. BACKEND HEALTH CHECK
# ==================================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({

        "message": "BuyBuddy AI Backend is running!",

        "product_mode": "dynamic",

        "engines": {

            "intent_detection": True,

            "grounded_responses": True,

            "recommendation": True,

            "comparison": True,

            "conversation_memory": True,

            "contextual_intelligence": True
        }
    })


# ==================================================
# 11. CREATE SESSION
# ==================================================

@app.route("/api/session", methods=["POST"])
def new_session():

    session_id = create_session()

    return jsonify({

        "session_id": session_id,

        "message": "New BuyBuddy session created!"
    })


# ==================================================
# 12. RESET SESSION
# ==================================================

@app.route("/api/reset", methods=["POST"])
def reset_session():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request data."
        }), 400

    session_id = data.get("session_id")

    if not isinstance(session_id, str):

        session_id = None

    session_id, session = get_session(
        session_id
    )

    clear_session(session)

    return jsonify({

        "session_id": session_id,

        "message": "Conversation reset successfully.",

        "preferences": session["preferences"],

        "conversation_history": [],

        "mascot_state": "happy"
    })


# ==================================================
# 13. PRODUCT COMPARISON ENDPOINT
# ==================================================

@app.route("/api/compare", methods=["POST"])
def compare():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request data."
        }), 400

    session_id = data.get("session_id")

    raw_products = data.get("products", [])

    if not isinstance(session_id, str):

        session_id = None

    if not isinstance(raw_products, list):

        return jsonify({
            "error": "Products must be a list."
        }), 400

    session_id, session = get_session(
        session_id
    )

    products = normalize_products(
        raw_products
    )

    preferences = session["preferences"]

    comparison = compare_products(
        products,
        preferences
    )

    reply = comparison_response(
        comparison
    )

    return jsonify({

        "session_id": session_id,

        "intent": "product_comparison",

        "reply": reply,

        "mascot_state": (
            "curious" if comparison else "confused"
        ),

        "comparison": comparison
    })


# ==================================================
# 14. MAIN CHAT ENDPOINT
# ==================================================

@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify({
            "error": "Invalid request data."
        }), 400

    user_message = data.get("message", "")

    session_id = data.get("session_id")

    raw_products = data.get("products", [])

    # Validate request

    if not isinstance(user_message, str):

        return jsonify({
            "error": "Please provide a valid message."
        }), 400

    user_message = user_message.strip()

    if not user_message:

        return jsonify({
            "error": "Message cannot be empty."
        }), 400

    if not isinstance(session_id, str):

        session_id = None

    if not isinstance(raw_products, list):

        return jsonify({
            "error": "Products must be a list."
        }), 400

    # Retrieve existing conversation

    session_id, session = get_session(
        session_id
    )

    products = normalize_products(
        raw_products
    )

    # Analyze message using existing preferences

    context = analyze_context(

        user_message,

        session["preferences"]
    )

    intent = detect_intent(

        user_message,

        session["preferences"]
    )

    recommendations = []

    comparison = None

    mascot_state = "happy"

    confirmation = ""

    # Reset conversation if requested

    if intent == "reset_preferences":

        clear_session(session)

        preferences = session["preferences"]

    else:

        preferences = process_preferences(

            session,

            user_message,

            intent,

            context
        )

        if intent in {

            "product_discovery",

            "preference_refinement",

            "budget_refinement",

            "budget_analysis",

            "purchase_evaluation",

            "product_comparison"
        }:

            if context["budget_operation"]["action"] != "clarify":

                confirmation = contextual_confirmation(
                    context
                )

    current_product = select_current_product(
        products
    )

    add_to_history(
        session,
        "user",
        user_message
    )

    # ==============================================
    # INTENT ROUTING
    # ==============================================

    if intent == "greeting":

        reply = greeting_response()

    elif intent == "acknowledgement":

        reply = acknowledgement_response()

    elif intent == "reset_preferences":

        reply = (
            "I've cleared your previous preferences "
            "and conversation. Let's start fresh! "
            "What are you looking for?"
        )

    # Invalid contextual budget operations

    elif (
        intent in {

            "product_discovery",

            "budget_refinement",

            "preference_refinement",

            "budget_analysis",

            "purchase_evaluation",

            "product_comparison"
        }

        and context["budget_operation"]["action"] == "clarify"
    ):

        reply = budget_clarification(
            context
        )

        mascot_state = "curious"

    # Product analysis

    elif intent == "product_analysis":

        if len(products) > 1:

            reply = (
                "I can see multiple products. "
                "Open the specific product you want "
                "me to analyze."
            )

        else:

            reply = product_analysis_response(
                current_product
            )

        mascot_state = "curious"

    # Budget analysis

    elif intent == "budget_analysis":

        if len(products) > 1:

            reply = (
                "There are multiple products available. "
                "Open a specific product or ask me "
                "to compare them against your budget."
            )

        else:

            reply = budget_analysis_response(
                current_product,
                preferences
            )

        mascot_state = "curious"

    # Feature inquiry

    elif intent == "feature_inquiry":

        if len(products) > 1:

            reply = (
                "Which product would you like to "
                "learn about? Open its product page "
                "so I can analyze its features."
            )

        else:

            reply = feature_inquiry_response(
                current_product
            )

        mascot_state = "curious"

    # Purchase evaluation

    elif intent == "purchase_evaluation":

        if len(products) > 1:

            reply = (
                "I can see several products. "
                "Open one product for an evaluation "
                "or ask me to compare the options."
            )

        else:

            reply = purchase_evaluation_response(
                current_product,
                preferences
            )

        mascot_state = "curious"

    # Product comparison

    elif intent == "product_comparison":

        comparison = compare_products(
            products,
            preferences
        )

        reply = comparison_response(
            comparison
        )

        mascot_state = (
            "curious" if comparison else "confused"
        )

    # Cheaper alternatives

    elif (
        intent == "budget_refinement"

        and context["cheaper_requested"]
    ):

        cheaper_products = get_cheaper_recommendations(
            products,
            preferences
        )

        if cheaper_products is None:

            reply = (
                "What price should I look below? "
                "Tell me your maximum budget."
            )

            mascot_state = "curious"

        elif not products:

            reply = (
                "Open a shopping results page so I "
                "can look for lower-priced alternatives."
            )

            mascot_state = "curious"

        elif cheaper_products:

            recommendations = cheaper_products

            reply = (

                "Here are lower-priced options below "
                "your current budget, ordered by price.\n\n"

                + recommendation_response(
                    recommendations,
                    preferences
                )
            )

            # The list is sorted by price, not match score.
            # Remove the ordinary ranking claim.

            reply = "\n".join(

                line for line in reply.splitlines()

                if "ranks highest according to" not in line
            )

            mascot_state = "excited"

        else:

            reply = (
                "I couldn't confirm any lower-priced "
                "matches among the supplied products."
            )

            mascot_state = "confused"

    # Product discovery and preference refinement

    elif intent in {

        "product_discovery",

        "preference_refinement",

        "budget_refinement"
    }:

        if (
            intent == "budget_refinement"

            and context["budget_operation"]["action"] == "none"

            and not confirmation
        ):

            reply = (
                "What would you like your new "
                "maximum budget to be?"
            )

            mascot_state = "curious"

        elif products:

            recommendations = get_recommendations(

                products,

                preferences
            )[:5]

            reply = recommendation_response(

                recommendations,

                preferences
            )

            mascot_state = (

                "excited"

                if recommendations

                else "confused"
            )

        else:

            reply = (
                "Open a relevant product page or shopping "
                "search results so I can analyze the "
                "available products."
            )

            mascot_state = "curious"

    # General conversation

    else:

        reply = general_ai_response(
            user_message
        )

    # Add confirmation of contextual updates

    if confirmation:

        reply = confirmation + "\n\n" + reply

    # Store assistant reply

    add_to_history(

        session,

        "assistant",

        reply
    )

    # Debug information

    print("\n--- BUYBUDDY REQUEST ---")

    print("Session ID:", session_id)

    print("Message:", user_message)

    print("Intent:", intent)

    print("Context:", context)

    print("Preferences:", preferences)

    print("Products received:", len(raw_products))

    print("Products analyzed:", len(products))

    print("Recommendations:", len(recommendations))

    print("Comparison generated:", comparison is not None)

    # Unified API response

    return jsonify({

        "session_id": session_id,

        "intent": intent,

        "reply": reply,

        "preferences": preferences,

        "recommendations": recommendations,

        "comparison": comparison,

        "conversation_history": (
            get_conversation_history(session)
        ),

        "mascot_state": mascot_state,

        "products_received": len(raw_products),

        "products_analyzed": len(products),

        "product_source": "website"
    })


# ==================================================
# 15. START FLASK SERVER
# ==================================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True,

        use_reloader=False
    )
