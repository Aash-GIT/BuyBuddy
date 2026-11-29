
from flask import Flask, request, jsonify
from flask_cors import CORS

from ai_engine import get_ai_response
from preference_extractor import extract_preferences
from recommendation import get_recommendations

app = Flask(__name__)
CORS(app)


# Temporary product catalogue for testing
# Later, this will receive real products from the extension.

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


@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({
            "error": "Please provide a message."
        }), 400

    # Step 1: Understand shopping requirements
    preferences = extract_preferences(user_message)

    # Step 2: Find matching products
    recommendations = get_recommendations(
        PRODUCTS,
        preferences
    )

    # Step 3: Generate conversational response
    if recommendations:

        product_summary = "\n".join([
            f"{p['name']} - Rs. {p['price']} - Rating: {p['rating']}"
            for p in recommendations
        ])

        ai_message = (
            "The following products were selected from the catalogue:\n"
            + product_summary
            + "\nExplain these recommendations to the user. "
            "Do not invent product specifications or prices."
        )

        reply = get_ai_response(ai_message)

    else:
        reply = (
            "I couldn't find products matching those requirements "
            "in my current catalogue. Try adjusting your budget or features."
        )

    # Step 4: Return results
    return jsonify({
        "reply": reply,
        "preferences": preferences,
        "recommendations": recommendations,
        "mascot_state": "excited" if recommendations else "confused"
    })


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
