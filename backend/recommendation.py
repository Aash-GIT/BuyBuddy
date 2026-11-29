
import math
import re


FEATURE_SYNONYMS = {
    "wireless": [
        "wireless", "bluetooth", "cordless"
    ],
    "noise cancellation": [
        "noise cancellation",
        "active noise cancellation",
        "anc",
        "noise cancelling"
    ],
    "good battery life": [
        "battery life",
        "hour battery",
        "hours",
        "hrs",
        "playtime"
    ],
    "water resistant": [
        "water resistant",
        "waterproof",
        "ipx4",
        "ipx5",
        "ipx7"
    ]
}


def normalize_text(value):

    return str(value or "").strip().lower()


def valid_number(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def contains_term(text, term):

    return bool(
        re.search(
            r"\b" + re.escape(term) + r"\b",
            text
        )
    )


def feature_matches(feature, product):

    feature = normalize_text(feature)

    product_features = [
        normalize_text(item)
        for item in (product.get("features") or [])
    ]

    product_text = " ".join([
        normalize_text(product.get("name")),
        *product_features
    ])

    if not feature:
        return False

    # Battery duration needs separate handling
    if feature == "good battery life":

        durations = re.findall(
            r"\b(\d+)\s*[- ]?\s*(?:hours?|hrs?)\b",
            product_text
        )

        # Prototype threshold for headphones
        return any(int(hours) >= 30 for hours in durations)

    keywords = FEATURE_SYNONYMS.get(
        feature,
        [feature]
    )

    return any(
        contains_term(product_text, keyword)
        for keyword in keywords
    )


def filter_products(products, preferences):

    filtered_products = []

    budget = preferences.get("budget")
    category = normalize_text(
        preferences.get("category")
    )
    preferred_brand = normalize_text(
        preferences.get("brand")
    )

    for product in products:

        price = product.get("price")

        # Budget validation
        if budget is not None:

            if not valid_number(price):
                continue

            if not valid_number(budget):
                continue

            if price <= 0 or price > budget:
                continue

        # Category validation
        if category:

            product_category = normalize_text(
                product.get("category")
            )

            if category.rstrip("s") != product_category.rstrip("s"):
                continue

        # Brand validation
        if preferred_brand:

            product_brand = normalize_text(
                product.get("brand")
            )

            if preferred_brand != product_brand:
                continue

        filtered_products.append(product)

    return filtered_products


def rank_products(products, preferences):

    required_features = preferences.get("features") or []

    ranked_products = []

    for product in products:

        score = 0
        matched_features = []
        unverified_features = []

        # Feature matching
        for feature in required_features:

            if feature_matches(feature, product):

                score += 10
                matched_features.append(feature)

            else:

                unverified_features.append(feature)

        # Rating score
        rating = product.get("rating")

        if valid_number(rating) and 0 <= rating <= 5:

            score += rating * 2

        # Copy product instead of modifying original
        ranked_product = product.copy()

        ranked_product["match_score"] = round(score, 2)

        ranked_product["matched_features"] = matched_features

        ranked_product["unverified_features"] = unverified_features

        ranked_products.append(ranked_product)

    return sorted(
        ranked_products,
        key=lambda product: product["match_score"],
        reverse=True
    )


def get_recommendations(products, preferences):

    matching_products = filter_products(
        products,
        preferences
    )

    ranked_products = rank_products(
        matching_products,
        preferences
    )

    return ranked_products
