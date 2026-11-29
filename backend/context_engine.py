
import re
import math


# ==================================================
# 1. VALIDATE NUMERICAL AMOUNTS
# ==================================================

def valid_amount(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


# ==================================================
# 2. PARSE SHOPPING AMOUNTS
# ==================================================

def parse_amount(value):

    if not isinstance(value, str):
        return None

    value = value.lower().strip()
    value = value.replace(",", "")

    pattern = (
        r"(?:₹|rs\.?|inr)?\s*"
        r"(\d+(?:\.\d+)?)\s*"
        r"(thousand|lakhs?|lacs?|k|l)?"
        r"\s*(?:rupees|inr)?"
    )

    match = re.fullmatch(pattern, value)

    if not match:
        return None

    amount = float(match.group(1))

    unit = match.group(2)

    multipliers = {
        "k": 1000,
        "thousand": 1000,
        "l": 100000,
        "lakh": 100000,
        "lakhs": 100000,
        "lac": 100000,
        "lacs": 100000
    }

    amount *= multipliers.get(unit, 1)

    if not valid_amount(amount):
        return None

    return round(amount, 2)


# ==================================================
# 3. CONTEXTUAL BUDGET OPERATIONS
# ==================================================

def detect_budget_operation(message, current_budget):

    message = message.lower().strip()

    # Remove existing budget restriction

    clear_patterns = [

        r"\bno budget limit\b",

        r"\bany budget\b",

        r"\bremove (?:my )?budget(?: limit)?\b",

        r"\bforget (?:my )?budget\b",

        r"\bprice doesn['’]?t matter\b",

        r"\bno price limit\b"
    ]

    if any(
        re.search(pattern, message)
        for pattern in clear_patterns
    ):

        return {
            "action": "clear",
            "value": None
        }

    # Percentage-based budget changes

    percentage_match = re.search(

        r"\b(increase|raise|reduce|decrease|lower)"
        r"\s+(?:(?:my|the) )?(?:budget|it)"
        r"\s+by\s+(\d+(?:\.\d+)?)\s*%",

        message
    )

    if percentage_match:

        if not valid_amount(current_budget):

            return {
                "action": "clarify",
                "reason": "missing_budget"
            }

        operation = percentage_match.group(1)

        percentage = float(
            percentage_match.group(2)
        )

        if operation in ["increase", "raise"]:

            new_budget = current_budget * (
                1 + percentage / 100
            )

        else:

            new_budget = current_budget * (
                1 - percentage / 100
            )

        if not valid_amount(new_budget):

            return {
                "action": "clarify",
                "reason": "invalid_budget"
            }

        return {
            "action": "set",
            "value": round(new_budget, 2)
        }

    # Absolute increase or decrease

    relative_match = re.search(

        r"\b(increase|raise|reduce|decrease|lower)"
        r"\s+(?:(?:my|the) )?(?:budget|it)"
        r"\s+by\s+"
        r"((?:₹|rs\.?|inr)?\s*"
        r"\d[\d,]*(?:\.\d+)?"
        r"\s*(?:thousand|lakhs?|lacs?|k|l)?"
        r"\s*(?:rupees|inr)?)"
        r"(?![\d.%])",

        message
    )

    if relative_match:

        if not valid_amount(current_budget):

            return {
                "action": "clarify",
                "reason": "missing_budget"
            }

        operation = relative_match.group(1)

        amount = parse_amount(
            relative_match.group(2)
        )

        if amount is None:

            return {
                "action": "clarify",
                "reason": "invalid_amount"
            }

        if operation in ["increase", "raise"]:

            new_budget = current_budget + amount

        else:

            new_budget = current_budget - amount

        if not valid_amount(new_budget):

            return {
                "action": "clarify",
                "reason": "invalid_budget"
            }

        return {
            "action": "set",
            "value": round(new_budget, 2)
        }

    # Explicit budget replacement

    amount_pattern = (
        r"((?:₹|rs\.?|inr)?\s*"
        r"\d[\d,]*(?:\.\d+)?"
        r"\s*(?:thousand|lakhs?|lacs?|k|l)?"
        r"\s*(?:rupees|inr)?)"
        r"(?![\w.%])"
    )

    explicit_patterns = [

        r"\b(?:under|below|up to|less than|maximum)"
        r"\s+" + amount_pattern,

        r"\bbudget\s*(?:of|is|to|:)\s*"
        + amount_pattern,

        r"\b(?:increase|raise|reduce|decrease|lower|change)"
        r"\s+(?:(?:my|the) )?(?:budget|it)"
        r"\s+to\s+" + amount_pattern
    ]

    for pattern in explicit_patterns:

        match = re.search(pattern, message)

        if match:

            amount = parse_amount(
                match.group(1)
            )

            if amount is not None:

                return {
                    "action": "set",
                    "value": amount
                }

    # No explicit budget operation detected

    return {
        "action": "none"
    }


# ==================================================
# 4. BRAND PREFERENCE REMOVAL
# ==================================================

def should_clear_brand(message):

    message = message.lower()

    patterns = [

        r"\bany brand\b",

        r"\ball brands\b",

        r"\bno brand preference\b",

        r"\bbrand doesn['’]?t matter\b",

        r"\bremove (?:my )?brand(?: preference)?\b",

        r"\bforget (?:my )?brand(?: preference)?\b",

        r"\bnot particular about (?:the )?brand\b"
    ]

    return any(
        re.search(pattern, message)
        for pattern in patterns
    )


# ==================================================
# 5. FEATURE PREFERENCE REMOVAL
# ==================================================

def detect_removed_features(message, features):

    message = message.lower()

    removed_features = []

    for feature in features:

        if not isinstance(feature, str):
            continue

        feature_pattern = re.escape(
            feature.lower().strip()
        )

        patterns = [

            r"\b(?:i )?(?:don't|do not) need\s+"
            + feature_pattern + r"\b",

            r"\b(?:i )?(?:don't|do not) want\s+"
            + feature_pattern + r"\b",

            r"\bremove\s+"
            + feature_pattern + r"\b",

            r"\bforget\s+"
            + feature_pattern + r"\b",

            r"\b"
            + feature_pattern
            + r"\s+(?:is not|isn't) required\b"
        ]

        if any(
            re.search(pattern, message)
            for pattern in patterns
        ):

            removed_features.append(feature)

    return removed_features


# ==================================================
# 6. CHEAPER PRODUCT REQUESTS
# ==================================================

def wants_cheaper_products(message):

    patterns = [

        r"\bsomething cheaper\b",

        r"\bshow me cheaper\b",

        r"\bcheaper alternatives\b",

        r"\bmore affordable\b",

        r"\bmake it cheaper\b"
    ]

    return any(
        re.search(pattern, message.lower())
        for pattern in patterns
    )


# ==================================================
# 7. MAIN CONTEXT ANALYSIS FUNCTION
# ==================================================

def analyze_context(message, preferences):

    preferences = preferences or {}

    budget_operation = detect_budget_operation(
        message,
        preferences.get("budget")
    )

    clear_brand = should_clear_brand(message)

    removed_features = detect_removed_features(
        message,
        preferences.get("features") or []
    )

    cheaper_requested = wants_cheaper_products(
        message
    )

    has_contextual_change = any([

        budget_operation["action"] != "none",

        clear_brand,

        bool(removed_features),

        cheaper_requested
    ])

    return {

        "budget_operation": budget_operation,

        "clear_brand": clear_brand,

        "removed_features": removed_features,

        "cheaper_requested": cheaper_requested,

        "has_contextual_change": has_contextual_change
    }

# ==================================================
# 8. APPLY CONTEXTUAL PREFERENCE CHANGES
# ==================================================

def apply_context_changes(preferences, context):

    updated_preferences = {
        "category": preferences.get("category"),
        "budget": preferences.get("budget"),
        "brand": preferences.get("brand"),
        "features": list(
            preferences.get("features") or []
        )
    }

    budget_operation = context.get(
        "budget_operation", {}
    )

    action = budget_operation.get("action")

    # Update budget

    if action == "set":

        new_budget = budget_operation.get("value")

        if valid_amount(new_budget):

            updated_preferences["budget"] = new_budget

    # Remove budget restriction

    elif action == "clear":

        updated_preferences["budget"] = None

    # Remove brand restriction

    if context.get("clear_brand"):

        updated_preferences["brand"] = None

    # Remove unwanted feature preferences

    removed_features = {

        feature.strip().lower()

        for feature in context.get(
            "removed_features", []
        )

        if isinstance(feature, str)
    }

    updated_preferences["features"] = [

        feature

        for feature in updated_preferences["features"]

        if feature.strip().lower()
        not in removed_features
    ]

    return updated_preferences
