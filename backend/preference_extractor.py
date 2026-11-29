
import json
import re
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


# ==================================================
# 1. SUPPORTED PRODUCT CATEGORIES
# ==================================================

CATEGORY_ALIASES = {
    "headphones": [
        "headphones", "headphone", "headsets", "headset"
    ],
    "earbuds": [
        "earbuds", "earbud", "earphones", "earphone", "tws"
    ],
    "laptops": [
        "laptops", "laptop", "notebooks", "notebook"
    ],
    "smartphones": [
        "smartphones", "smartphone", "mobiles",
        "mobile", "phones", "phone"
    ],
    "smartwatches": [
        "smartwatches", "smartwatch",
        "smart watches", "smart watch"
    ],
    "watches": ["watches", "watch"],
    "speakers": ["speakers", "speaker"],
    "keyboards": ["keyboards", "keyboard"],
    "mouse": ["mouse", "mice"],
    "tablets": ["tablets", "tablet"],
    "monitors": ["monitors", "monitor"],
    "televisions": ["televisions", "television", "tv"],
    "cameras": ["cameras", "camera"],
    "shoes": ["shoes", "shoe", "sneakers", "sneaker"]
}


# ==================================================
# 2. KNOWN BRANDS
# ==================================================

KNOWN_BRANDS = [
    "Soundcore by Anker",
    "Amazon Basics",
    "Hewlett Packard",
    "Sennheiser",
    "Zebronics",
    "Soundcore",
    "Samsung",
    "Motorola",
    "OnePlus",
    "Logitech",
    "Philips",
    "Nothing",
    "Realme",
    "Lenovo",
    "Xiaomi",
    "Apple",
    "Noise",
    "Sony",
    "boAt",
    "JBL",
    "Bose",
    "Anker",
    "Dell",
    "Asus",
    "Acer",
    "HP",
    "Nike",
    "Adidas",
    "Puma"
]


# ==================================================
# 3. EMPTY PREFERENCES
# ==================================================

def empty_preferences():

    return {
        "category": None,
        "budget": None,
        "brand": None,
        "features": []
    }


# ==================================================
# 4. DETERMINISTIC CATEGORY DETECTION
# ==================================================

def detect_category(message):

    message = message.lower()

    for category, aliases in CATEGORY_ALIASES.items():

        for alias in aliases:

            pattern = (
                r"\b" + re.escape(alias) + r"\b"
            )

            if re.search(pattern, message):

                return category

    return None


# ==================================================
# 5. DETERMINISTIC BRAND DETECTION
# ==================================================

def detect_brand(message):

    message = message.lower()

    # Avoid treating noise cancellation as the Noise brand.

    message = re.sub(
        r"\bnoise[\s-]+(?:cancellation|cancelling|canceling|reduction|isolation)\b",
        "",
        message
    )

    brands = sorted(
        KNOWN_BRANDS,
        key=len,
        reverse=True
    )

    matches = []

    for brand in brands:

        pattern = (
            r"\b" + re.escape(brand.lower()) + r"\b"
        )

        if re.search(pattern, message):

            # Avoid interpreting explicitly rejected brands
            # as positive preferences.

            negative_pattern = (
                r"\b(?:not|no|except|avoid|exclude)"
                r"\s+" + re.escape(brand.lower()) + r"\b"
            )

            if re.search(negative_pattern, message):

                continue

            matches.append(brand)

            # Prevent overlapping matches such as
            # Soundcore by Anker and Anker.

            message = re.sub(pattern, "", message)

    if len(matches) == 1:

        return matches[0]

    return None


# ==================================================
# 6. VALIDATE EXTRACTED PREFERENCES
# ==================================================

def validate_extraction(data, user_message):

    preferences = empty_preferences()

    if not isinstance(data, dict):

        data = {}

    detected_category = detect_category(
        user_message
    )

    detected_brand = detect_brand(
        user_message
    )

    # Category must be explicitly mentioned.
    # Never allow an invented category into memory.

    preferences["category"] = detected_category

    # Deterministic brand detection takes priority.

    if detected_brand:

        preferences["brand"] = detected_brand

    else:

        extracted_brand = data.get("brand")

        if (
            isinstance(extracted_brand, str)
            and extracted_brand.strip()
        ):

            extracted_brand = extracted_brand.strip()

            pattern = (
                r"\b"
                + re.escape(extracted_brand.lower())
                + r"\b"
            )

            negative_pattern = (
                r"\b(?:not|no|except|avoid|exclude)"
                r"\s+"
                + re.escape(extracted_brand.lower())
                + r"\b"
            )

            if (
                re.search(pattern, user_message.lower())
                and not re.search(
                    negative_pattern,
                    user_message.lower()
                )
                and detect_category(extracted_brand) is None
                and extracted_brand.lower() not in {
                    "wireless",
                    "bluetooth",
                    "noise cancellation",
                    "any",
                    "any brand"
                }
            ):

                preferences["brand"] = extracted_brand

    # Budget validation is completed in app.py.

    budget = data.get("budget")

    if isinstance(budget, (int, float, str)):

        if not isinstance(budget, bool):

            preferences["budget"] = budget

    # Feature validation

    features = data.get("features", [])

    if isinstance(features, list):

        preferences["features"] = list(dict.fromkeys(

            feature.strip().lower()

            for feature in features

            if isinstance(feature, str)
            and feature.strip()
        ))

    return preferences


# ==================================================
# 7. CONTEXT-AWARE LLM EXTRACTION
# ==================================================

def extract_preferences(
    user_message,
    current_preferences=None
):

    current_preferences = (
        current_preferences or empty_preferences()
    )

    system_prompt = """
You are BuyBuddy's shopping preference extraction engine.

Extract ONLY new shopping requirements explicitly
expressed in the latest user message.

Previous preferences are provided for context only.
Do not repeat previous preferences in your output.

Return ONLY valid JSON in this exact structure:

{
    "category": null,
    "budget": null,
    "brand": null,
    "features": []
}

CATEGORY RULES:

- Category means the type of product.
- Brand means the manufacturer or company.
- Never confuse brands with product categories.
- Noise, Sony, JBL, boAt, Apple and Samsung are brands.
- Headphones, laptops and smartphones are categories.
- If no new product category is explicitly mentioned,
  return null for category.
- Earbuds and earphones belong to earbuds.
- Headphones and headsets belong to headphones.

BUDGET RULES:

- Budget must be expressed in INR.
- If no new budget is explicitly mentioned,
  return null.
- Do not invent a budget.

BRAND RULES:

- Extract a brand only when the user requests it.
- Do not treat noise cancellation as the Noise brand.
- If no new brand is mentioned, return null.
- Do not extract rejected brands as preferred brands.

FEATURE RULES:

- Features must be a list of strings.
- Extract only newly requested positive features.
- Do not extract removed or rejected features.
- Do not invent requirements.

EXAMPLES:

User: Find wireless headphones under 3000.

Output:
{
    "category": "headphones",
    "budget": 3000,
    "brand": null,
    "features": ["wireless"]
}

User: Only Noise, please.

Output:
{
    "category": null,
    "budget": null,
    "brand": "Noise",
    "features": []
}

User: I prefer Sony.

Output:
{
    "category": null,
    "budget": null,
    "brand": "Sony",
    "features": []
}

User: I want good battery life.

Output:
{
    "category": null,
    "budget": null,
    "brand": null,
    "features": ["good battery life"]
}

User: Find laptops under 50000.

Output:
{
    "category": "laptops",
    "budget": 50000,
    "brand": null,
    "features": []
}

User: I want noise cancellation.

Output:
{
    "category": null,
    "budget": null,
    "brand": null,
    "features": ["noise cancellation"]
}

Return JSON only, without markdown.
"""

    contextual_message = (
        "Previous shopping preferences:\n"
        + json.dumps(current_preferences)
        + "\n\nLatest user message:\n"
        + user_message
    )

    try:

        response = requests.post(

            OLLAMA_URL,

            json={

                "model": MODEL_NAME,

                "messages": [

                    {
                        "role": "system",
                        "content": system_prompt
                    },

                    {
                        "role": "user",
                        "content": contextual_message
                    }
                ],

                "stream": False,

                "format": "json",

                "options": {
                    "temperature": 0
                }
            },

            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        extracted_data = json.loads(
            result["message"]["content"]
        )

        print(
            "Raw LLM extraction:",
            extracted_data
        )

        validated = validate_extraction(
            extracted_data,
            user_message
        )

        print(
            "Validated extraction:",
            validated
        )

        return validated

    except (

        requests.exceptions.RequestException,

        json.JSONDecodeError,

        KeyError,

        TypeError,

        ValueError

    ) as error:

        print(
            "Preference extraction error:",
            error
        )

        # Deterministic fallback if Ollama fails.

        return validate_extraction(
            {},
            user_message
        )
