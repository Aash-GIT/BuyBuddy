
def filter_products(products, preferences):
    """
    Filters products using the user's requirements.
    """

    filtered_products = []

    budget = preferences.get("budget")
    category = preferences.get("category")
    preferred_brand = preferences.get("brand")
    required_features = preferences.get("features", [])

    for product in products:

        # Budget check
        if budget is not None and product.get("price", 0) > budget:
            continue

        # Category check
        if category:
            product_category = product.get("category", "").lower()

            if category.lower() not in product_category:
                continue

        # Brand preference check
        if preferred_brand:
            product_brand = product.get("brand", "").lower()

            if preferred_brand.lower() not in product_brand:
                continue

        # Feature check
        product_features = [
            feature.lower()
            for feature in product.get("features", [])
        ]

        if required_features:
            matched_features = sum(
                1 for feature in required_features
                if any(feature.lower() in item for item in product_features)
            )

            if matched_features == 0:
                continue

        filtered_products.append(product)

    return filtered_products


def rank_products(products, preferences):
    """
    Ranks matching products based on user preferences.
    """

    required_features = preferences.get("features", [])

    for product in products:

        score = 0

        product_features = [
            feature.lower()
            for feature in product.get("features", [])
        ]

        for feature in required_features:
            if any(feature.lower() in item for item in product_features):
                score += 10

        # Give a small preference to higher-rated products
        score += product.get("rating", 0) * 2

        product["match_score"] = score

    return sorted(
        products,
        key=lambda product: product["match_score"],
        reverse=True
    )


def get_recommendations(products, preferences):
    """
    Filters and ranks products.
    """

    matching_products = filter_products(products, preferences)

    ranked_products = rank_products(
        matching_products,
        preferences
    )

    return ranked_products
