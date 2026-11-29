
from response_engine import (
    valid_number,
    format_price,
    format_rating
)

from recommendation import (
    get_recommendations,
    feature_matches
)


# --------------------------------------------------
# 1. FIND A UNIQUE WINNER
# --------------------------------------------------

def find_winner(values, prefer_lower=False):

    # Do not declare a winner if any value is missing
    if not values or not all(
        valid_number(value) for value in values
    ):
        return None

    if prefer_lower:

        best_value = min(values)

    else:

        best_value = max(values)

    winners = [
        index
        for index, value in enumerate(values)
        if value == best_value
    ]

    # A tie has no unique winner
    if len(winners) != 1:
        return None

    return winners[0]


# --------------------------------------------------
# 2. BUILD A COMPARISON ROW
# --------------------------------------------------

def create_row(label, values, winner_index=None):

    return {
        "label": label,
        "values": values,
        "winner_index": winner_index
    }


# --------------------------------------------------
# 3. COLLECT AVAILABLE FEATURES
# --------------------------------------------------

def collect_features(products, preferences):

    features = []

    # Prioritize the user's requested features
    for feature in preferences.get("features") or []:

        features.append(feature.strip().lower())

    # Include features from available products
    for product in products:

        for feature in product.get("features") or []:

            features.append(feature.strip().lower())

    # Remove duplicates and empty values
    features = list(dict.fromkeys(
        feature for feature in features if feature
    ))

    # Keep the comparison table manageable
    return features[:15]


# --------------------------------------------------
# 4. DETERMINE RECOMMENDED PRODUCT
# --------------------------------------------------

def find_recommended_product(products, preferences):

    # Preserve the original product index
    indexed_products = []

    for index, product in enumerate(products):

        indexed_product = product.copy()

        indexed_product["_comparison_index"] = index

        indexed_products.append(indexed_product)

    ranked_products = get_recommendations(
        indexed_products,
        preferences
    )

    if not ranked_products:

        return (
            None,
            "None of the compared products could be "
            "confirmed to meet your current filters."
        )

    # Avoid declaring a winner when scores are tied
    if len(ranked_products) > 1:

        if (
            ranked_products[0]["match_score"]
            == ranked_products[1]["match_score"]
        ):

            return (
                None,
                "Multiple products have the same "
                "match score. No unique recommendation "
                "could be determined."
            )

    best_product = ranked_products[0]

    recommended_index = best_product[
        "_comparison_index"
    ]

    reason = (
        f"{best_product['name']} ranks highest "
        "according to your current preferences "
        "and our matching rules."
    )

    return recommended_index, reason


# --------------------------------------------------
# 5. MAIN COMPARISON ENGINE
# --------------------------------------------------

def compare_products(products, preferences=None):

    if preferences is None:

        preferences = {}

    if not isinstance(products, list):

        return None

    if len(products) < 2:

        return None

    # Compare a maximum of five products
    products = products[:5]

    rows = []

    prices = [
        product.get("price")
        for product in products
    ]

    ratings = [
        product.get("rating")
        for product in products
    ]

    currencies = [
        product.get("currency", "INR")
        for product in products
    ]

    same_currency = len(set(currencies)) == 1

    # ----------------------------------------------
    # PRICE COMPARISON
    # ----------------------------------------------

    price_values = [

        format_price(
            product.get("price"),
            product.get("currency", "INR")
        )

        for product in products
    ]

    price_winner = None

    if same_currency:

        price_winner = find_winner(
            prices,
            prefer_lower=True
        )

    rows.append(
        create_row(
            "Price",
            price_values,
            price_winner
        )
    )

    # ----------------------------------------------
    # RATING COMPARISON
    # ----------------------------------------------

    rating_values = [
        format_rating(rating)
        for rating in ratings
    ]

    rating_winner = find_winner(ratings)

    rows.append(
        create_row(
            "Rating",
            rating_values,
            rating_winner
        )
    )

    # ----------------------------------------------
    # BRAND COMPARISON
    # ----------------------------------------------

    rows.append(
        create_row(
            "Brand",
            [
                product.get("brand") or "Not verified"
                for product in products
            ]
        )
    )

    # ----------------------------------------------
    # CATEGORY COMPARISON
    # ----------------------------------------------

    rows.append(
        create_row(
            "Category",
            [
                (
                    product.get("category")
                    or "Not verified"
                ).capitalize()

                for product in products
            ]
        )
    )

    # ----------------------------------------------
    # BUDGET COMPARISON
    # ----------------------------------------------

    budget = preferences.get("budget")

    if valid_number(budget) and budget > 0:

        budget_values = []

        for product in products:

            price = product.get("price")

            currency = product.get("currency", "INR")

            if (
                not valid_number(price)
                or price <= 0
                or currency != "INR"
            ):

                budget_values.append("Not verified")

            elif price <= budget:

                budget_values.append("Within budget")

            else:

                excess = format_price(
                    price - budget,
                    currency
                )

                budget_values.append(
                    f"{excess} over budget"
                )

        rows.append(
            create_row(
                "Budget",
                budget_values
            )
        )

    # ----------------------------------------------
    # FEATURE COMPARISON
    # ----------------------------------------------

    features = collect_features(
        products,
        preferences
    )

    for feature in features:

        values = []

        for product in products:

            if feature_matches(feature, product):

                values.append("Yes")

            else:

                values.append("Not verified")

        rows.append(
            create_row(
                feature.capitalize(),
                values
            )
        )

    # ----------------------------------------------
    # PRODUCT RECOMMENDATION
    # ----------------------------------------------

    product_categories = {
        product.get("category")
        for product in products
    }

    if not same_currency:

        recommended_index = None

        reason = (
            "The products use different currencies. "
            "A reliable overall recommendation "
            "could not be determined."
        )

    elif (
        len(product_categories) != 1
        or not all(product_categories)
    ):

        recommended_index = None

        reason = (
            "The products do not have a confirmed "
            "common category, so an overall winner "
            "would not be reliable."
        )

    else:

        recommended_index, reason = (
            find_recommended_product(
                products,
                preferences
            )
        )

    # ----------------------------------------------
    # FINAL STRUCTURED COMPARISON
    # ----------------------------------------------

    return {
        "products": [
            product.copy()
            for product in products
        ],

        "rows": rows,

        "recommended_index": recommended_index,

        "reason": reason
    }


# --------------------------------------------------
# 6. GENERATE COMPARISON EXPLANATION
# --------------------------------------------------

def comparison_response(comparison):

    if not comparison:

        return (
            "I need at least two products to make "
            "a comparison. Open a search results page "
            "or provide another product."
        )

    products = comparison["products"]

    rows = comparison["rows"]

    lines = [
        f"Here's my comparison of {len(products)} products:",
        ""
    ]

    # Summarize price and rating winners
    for row in rows:

        winner_index = row.get("winner_index")

        if winner_index is None:

            continue

        winner = products[winner_index]

        if row["label"] == "Price":

            price = format_price(
                winner.get("price"),
                winner.get("currency", "INR")
            )

            lines.append(
                f"Lowest listed price: "
                f"{winner['name']} at {price}."
            )

            prices = [
                product.get("price")
                for product in products
            ]

            if all(valid_number(p) for p in prices):

                difference = max(prices) - min(prices)

                if difference > 0:

                    savings = format_price(
                        difference,
                        winner.get("currency", "INR")
                    )

                    lines.append(
                        f"It costs {savings} less than "
                        "the most expensive compared product."
                    )

        elif row["label"] == "Rating":

            rating = format_rating(
                winner.get("rating")
            )

            lines.append(
                f"Highest listed rating: "
                f"{winner['name']} at {rating}."
            )

    lines.append("")

    lines.append(
        comparison["reason"]
    )

    lines.append("")

    lines.append(
        "This comparison is based on available "
        "listing information. Unverified features "
        "should not be treated as absent."
    )

    return "\n".join(lines)
