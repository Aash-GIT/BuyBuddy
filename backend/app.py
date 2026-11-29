
from flask import Flask, request, jsonify
from flask_cors import CORS

from ai_engine import get_ai_response
from preference_extractor import extract_preferences
from recommendation import get_recommendations

from conversation_memory import (
    create_session,
    get_session,
    update_preferences,
    add_to_history,
    get_conversation_history
)

app = Flask(__name__)
CORS(app)


# Temporary product catalogue for testing

PRODUCTS = [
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


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "BuyBuddy AI Backend is running!"
    })


@app.route("/api/session", methods=["POST"])
def new_session():

    session_id = create_session()

    return jsonify({
        "session_id": session_id,
        "message": "New BuyBuddy session created!"
    })


@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()
    session_id = data.get("session_id")

    if not isinstance(user_message, str) or not user_message:
        return jsonify({
            "error": "Please provide a valid message."
        }), 400

    # Step 1: Retrieve customer session
    session_id, session = get_session(session_id)

    # Step 2: Extract new preferences
    new_preferences = extract_preferences(user_message)

    # Step 3: Update existing memory
    preferences = update_preferences(
        session,
        new_preferences
    )

    # Step 4: Store customer message
    add_to_history(
        session,
        "user",
        user_message
    )

    # Step 5: Find matching products
    recommendations = get_recommendations(
        PRODUCTS,
        preferences
    )

    # Step 6: Generate response
    if recommendations:

        product_summary = "\n".join([
            f"{p['name']} - Rs. {p['price']} - Rating: {p['rating']}"
            for p in recommendations
        ])

        ai_message = (
            f"Customer request: {user_message}\n"
            f"Remembered preferences: {preferences}\n"
            f"Matching products from the catalogue:\n"
            f"{product_summary}\n\n"
            "Explain the recommendations conversationally. "
            "Only use the supplied product information. "
            "Do not invent specifications or prices."
        )

        reply = get_ai_response(ai_message)

    else:
        reply = (
            "I couldn't find products matching your requirements "
            "in my current catalogue. You can adjust your budget "
            "or preferences and try again."
        )

    # Step 7: Store BuyBuddy's response
    add_to_history(
        session,
        "assistant",
        reply
    )

    # Step 8: Return response
    return jsonify({
        "session_id": session_id,
        "reply": reply,
        "preferences": preferences,
        "recommendations": recommendations,
        "conversation_history": get_conversation_history(session),
        "mascot_state": "excited" if recommendations else "confused"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
