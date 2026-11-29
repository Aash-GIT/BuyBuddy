
from flask import Flask, request, jsonify
from flask_cors import CORS

import re
import math

from ai_engine import get_ai_response
from preference_extractor import extract_preferences
from recommendation import get_recommendations
from product_normalizer import normalize_products
from intent_detector import detect_intent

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
    recommendation_response
)

from comparison_engine import (
    compare_products,
    comparison_response
)


app = Flask(__name__)
CORS(app)


# ==================================================
# 1. HELPER FUNCTIONS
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
# 2. EXPLICIT BUDGET EXTRACTION
# ==================================================

def extract_explicit_budget(message):

    patterns = [

        r"(?:₹|rs\.?|inr)\s*(\d[\d,]*(?:\.\d+)?)",

        r"(\d[\d,]*(?:\.\d+)?)\s*(?:rupees|inr)\b",

        r"(?:under|below|within|up to|less than|maximum)"
        r"\s+(?:₹|rs\.?\s*)?(\d[\d,]*(?:\.\d+)?)",

        r"\bbudget\s*(?:of|is|to|:)?\s*"
        r"(?:₹|rs\.?\s*)?(\d[\d,]*(?:\.\d+)?)"
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            message,
            re.IGNORECASE
        )

        if match:

            try:

                budget = float(
                    match.group(1).replace(",", "")
                )

                if valid_budget(budget):

                    return budget

            except ValueError:

                continue

    return None


# ==================================================
# 3. PREFERENCE VALIDATION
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

    if isinstance(features, list):

        cleaned["features"] = [

            feature.strip().lower()

            for feature in features

            if isinstance(feature, str)
            and feature.strip()
        ]

    return cleaned


# ==================================================
# 4. CATEGORY STANDARDIZATION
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
# 5. UPDATE SHOPPING PREFERENCES
# ==================================================

def process_preferences(session, message, intent):

    extraction_intents = {

        "product_discovery",

        "preference_refinement",

        "budget_refinement",
    }

    new_preferences = empty_preferences()

    if intent in extraction_intents:

        new_preferences = sanitize_preferences(
            extract_preferences(message)
        )

        new_preferences["category"] = (
            standardize_category(
                new_preferences["category"],
                message
            )
        )

    budget_intents = extraction_intents | {
        "budget_analysis",
        "purchase_evaluation"
        "product_comparison"
    }

    if intent in budget_intents:

        explicit_budget = extract_explicit_budget(
            message
        )

        if explicit_budget is not None:

            new_preferences["budget"] = (
                explicit_budget
            )

    # Changing category starts a new product search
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

    return update_preferences(
        session,
        new_preferences
    )


# ==================================================
# 6. CURRENT PRODUCT SELECTION
# ==================================================

def select_current_product(products):

    if len(products) == 1:

        return products[0]

    return None


# ==================================================
# 7. GENERAL AI CONVERSATION
# ==================================================

def general_ai_response(message):

    prompt = (

        f"User message: {message}\n\n"

        "You are BuyBuddy, a friendly shopping "
        "assistant.\n"

        "Explain shopping concepts and your "
        "capabilities naturally.\n"

        "Do not invent specific product prices, "
        "ratings, specifications or availability.\n"

        "You cannot purchase products or modify "
        "the user's shopping cart.\n"

        "You can analyze product information "
        "provided by supported shopping websites.\n"

        "Keep the response concise."
    )

    try:

        return get_ai_response(prompt)

    except Exception as error:

        print("AI response error:", error)

        return (
            "I'm BuyBuddy, your shopping assistant. "
            "I can help analyze products, check budgets "
            "and compare available options."
        )


# ==================================================
# 8. BACKEND HEALTH CHECK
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

            "conversation_memory": True
        }
    })


# ==================================================
# 9. CREATE SESSION
# ==================================================

@app.route("/api/session", methods=["POST"])
def new_session():

    session_id = create_session()

    return jsonify({

        "session_id": session_id,

        "message": "New BuyBuddy session created!"
    })


# ==================================================
# 10. RESET SESSION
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
# 11. PRODUCT COMPARISON ENDPOINT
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
# 12. MAIN CHAT ENDPOINT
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

    # Validate incoming request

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

    # Retrieve session

    session_id, session = get_session(
        session_id
    )

    # Normalize website products

    products = normalize_products(
        raw_products
    )

    # Identify user intent

    intent = detect_intent(
        user_message
    )

    # Initialize response fields

    recommendations = []

    comparison = None

    mascot_state = "happy"

    # Reset preferences when requested

    if intent == "reset_preferences":

        clear_session(session)

    # Extract and update preferences

    preferences = process_preferences(
        session,
        user_message,
        intent
    )

    # Identify the current product

    current_product = select_current_product(
        products
    )

    # Store user message

    add_to_history(
        session,
        "user",
        user_message
    )

    # ==============================================
    # INTENT-BASED ROUTING
    # ==============================================

    # 1. GREETING

    if intent == "greeting":

        reply = greeting_response()

        mascot_state = "happy"

    # 2. ACKNOWLEDGEMENT

    elif intent == "acknowledgement":

        reply = acknowledgement_response()

        mascot_state = "happy"

    # 3. RESET PREFERENCES

    elif intent == "reset_preferences":

        reply = (
            "I've cleared your previous preferences "
            "and conversation. Let's start fresh! "
            "What are you looking for?"
        )

        mascot_state = "happy"

    # 4. PRODUCT ANALYSIS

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

    # 5. BUDGET ANALYSIS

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

    # 6. FEATURE INQUIRY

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

    # 7. PURCHASE EVALUATION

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

    # 8. PRODUCT COMPARISON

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

    # 9. PRODUCT DISCOVERY AND REFINEMENT

    elif intent in {

        "product_discovery",

        "preference_refinement",

        "budget_refinement"
    }:

        if (
            intent == "budget_refinement"
            and extract_explicit_budget(
                user_message
            ) is None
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
                "I understand what you're looking for! "
                "Open a relevant product page or shopping "
                "search results so I can analyze the "
                "available products."
            )

            mascot_state = "curious"

    # 10. GENERAL CONVERSATION

    else:

        reply = general_ai_response(
            user_message
        )

        mascot_state = "happy"

    # ==============================================
    # STORE ASSISTANT RESPONSE
    # ==============================================

    add_to_history(
        session,
        "assistant",
        reply
    )

    # ==============================================
    # DEBUG INFORMATION
    # ==============================================

    print("\n--- BUYBUDDY REQUEST ---")

    print("Session ID:", session_id)

    print("Message:", user_message)

    print("Detected intent:", intent)

    print("Preferences:", preferences)

    print("Raw products received:", len(raw_products))

    print("Normalized products:", len(products))

    print("Recommendations:", len(recommendations))

    print("Comparison generated:", comparison is not None)

    print("Mascot state:", mascot_state)

    # ==============================================
    # UNIFIED JSON RESPONSE
    # ==============================================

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
# 13. START FLASK SERVER
# ==================================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True,

        use_reloader=False
    )
