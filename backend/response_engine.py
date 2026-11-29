
import math


# --------------------------------------------------
# 1. VALUE VALIDATION
# --------------------------------------------------

def valid_number(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


# --------------------------------------------------
# 2. CURRENCY FORMATTING
# --------------------------------------------------

def format_price(price, currency="INR"):

    if not valid_number(price) or price < 0:
        return "Unavailable"

    symbols = {
        "INR": "₹",
        "USD": "$",
        "EUR": "€",
        "GBP": "£"
    }

    symbol = symbols.get(currency, currency + " ")

    if float(price).is_integer():

        return f"{symbol}{price:,.0f}"

    return f"{symbol}{price:,.2f}"


# --------------------------------------------------
# 3. RATING FORMATTING
# --------------------------------------------------

def format_rating(rating):

    if not valid_number(rating):
        return "Unavailable"

    if not 0 <= rating <= 5:
        return "Unavailable"

    return f"{rating:.1f}/5"


# --------------------------------------------------
# 4. GREETING RESPONSE
# --------------------------------------------------

def greeting_response():

    return (
        "Hey! I'm BuyBuddy, your personal shopping assistant. "
        "I can analyze products, check your budget, "
        "compare options and help you find suitable products."
    )


# --------------------------------------------------
# 5. PRODUCT ANALYSIS
# --------------------------------------------------

def product_analysis_response(product):

    if not product:

        return (
            "Open a product page so I can tell you "
            "more about the product you're viewing."
        )

    name = product.get("name") or "Unknown product"

    brand = product.get("brand") or "Not verified"

    category = product.get("category") or "Not verified"

    price = format_price(
        product.get("price"),
        product.get("currency", "INR")
    )

    rating = format_rating(
        product.get("rating")
    )

    features = product.get("features") or []

    lines = [
        "Here's what I found about this product:",
        "",
        f"Product: {name}",
        f"Brand: {brand}",
        f"Category: {category.capitalize()}",
        f"Price: {price}",
        f"Rating: {rating}",
        "",
        "Available features:"
    ]

    if features:

        for feature in features:

            lines.append(f"- {feature.capitalize()}")

    else:

        lines.append(
            "No specific features could be verified "
            "from the available product information."
        )

    lines.append("")

    lines.append(
        "This information is based on the available listing data."
    )

    return "\n".join(lines)


# --------------------------------------------------
# 6. BUDGET ANALYSIS
# --------------------------------------------------

def budget_analysis_response(product, preferences):

    if not product:

        return (
            "Open a product page so I can check "
            "whether it fits your budget."
        )

    budget = preferences.get("budget")

    price = product.get("price")

    currency = product.get("currency", "INR")

    name = product.get("name") or "This product"

    if not valid_number(budget) or budget <= 0:

        return (
            "What is your maximum budget? "
            "I'll check whether this product fits within it."
        )

    if currency != "INR":

        return (
            "The product and your budget use different "
            "currencies. I cannot compare them reliably "
            "without currency conversion."
        )

    if not valid_number(price) or price <= 0:

        return (
            "The product price is unavailable, so I cannot "
            "confirm whether it fits your budget."
        )

    formatted_price = format_price(price, currency)

    formatted_budget = format_price(budget, currency)

    difference = round(budget - price, 2)

    if difference > 0:

        remaining = format_price(
            difference,
            currency
        )

        return (
            f"Yes! {name} is within your budget.\n\n"
            f"Product price: {formatted_price}\n"
            f"Your budget: {formatted_budget}\n"
            f"Remaining budget: {remaining}\n\n"
            "The listed price fits your budget."
        )

    elif difference == 0:

        return (
            f"{name} costs {formatted_price}, "
            "which is exactly equal to your budget.\n\n"
            "There is no remaining budget for additional charges."
        )

    else:

        excess = format_price(
            abs(difference),
            currency
        )

        return (
            f"{name} is above your budget.\n\n"
            f"Product price: {formatted_price}\n"
            f"Your budget: {formatted_budget}\n"
            f"Amount over budget: {excess}\n\n"
            "You may want to consider a more affordable alternative."
        )


# --------------------------------------------------
# 7. FEATURE INQUIRY
# --------------------------------------------------

def feature_inquiry_response(product):

    if not product:

        return (
            "Open a product page so I can analyze "
            "its available features."
        )

    name = product.get("name") or "This product"

    features = product.get("features") or []

    if not features:

        return (
            f"I couldn't verify specific features for {name} "
            "from the available listing information.\n\n"
            "This does not necessarily mean the product "
            "does not support those features."
        )

    lines = [
        f"Here are the available features of {name}:",
        ""
    ]

    for feature in features:

        lines.append(f"- {feature.capitalize()}")

    lines.append("")

    lines.append(
        "Other specifications have not been verified "
        "from the supplied product information."
    )

    return "\n".join(lines)


# --------------------------------------------------
# 8. PURCHASE EVALUATION
# --------------------------------------------------

def purchase_evaluation_response(product, preferences):

    if not product:

        return (
            "Open the product you're considering, "
            "and I'll help you evaluate it."
        )

    name = product.get("name") or "This product"

    price = product.get("price")

    rating = product.get("rating")

    budget = preferences.get("budget")

    currency = product.get("currency", "INR")

    features = product.get("features") or []

    lines = [
        f"Here's my assessment of {name}:",
        "",
        f"Price: {format_price(price, currency)}",
        f"Rating: {format_rating(rating)}",
        "",
        "Budget assessment:"
    ]

    if (
        valid_number(budget)
        and budget > 0
        and valid_number(price)
        and price > 0
        and currency == "INR"
    ):

        if price <= budget:

            lines.append(
                "- The listed price fits your budget."
            )

        else:

            excess = format_price(
                price - budget,
                currency
            )

            lines.append(
                f"- It exceeds your budget by {excess}."
            )

    else:

        lines.append(
            "- Affordability could not be confirmed."
        )

    lines.append("")
    lines.append("Rating assessment:")

    if valid_number(rating) and 0 <= rating <= 5:

        if rating >= 4:

            lines.append(
                "- The product has a relatively high listed rating."
            )

        elif rating >= 3:

            lines.append(
                "- The product has a moderate listed rating."
            )

        else:

            lines.append(
                "- The listed rating is relatively low."
            )

    else:

        lines.append(
            "- Customer rating is unavailable."
        )

    lines.append("")
    lines.append("Available features:")

    if features:

        for feature in features:

            lines.append(f"- {feature.capitalize()}")

    else:

        lines.append(
            "- Product features could not be verified."
        )

    lines.append("")
    lines.append("My recommendation:")

    if (
        valid_number(budget)
        and budget > 0
        and valid_number(price)
        and price > budget
        and currency == "INR"
    ):

        lines.append(
            "Consider alternatives within your budget "
            "before deciding to purchase this product."
        )

    else:

        lines.append(
            "Check whether the available features meet your needs. "
            "Compare similar products and review customer feedback "
            "before making a purchase decision."
        )

    return "\n".join(lines)


# --------------------------------------------------
# 9. RECOMMENDATION EXPLANATIONS
# --------------------------------------------------

def recommendation_response(recommendations, preferences):

    if not recommendations:

        return (
            "I couldn't confirm matching products "
            "among the available listings.\n\n"
            "Try adjusting your preferences or exploring "
            "other search results."
        )

    count = len(recommendations)

    lines = [
        f"I found {count} potential "
        f"{'match' if count == 1 else 'matches'} "
        "based on your preferences.",
        ""
    ]

    for index, product in enumerate(
        recommendations,
        start=1
    ):

        name = product.get("name") or "Unknown product"

        price = format_price(
            product.get("price"),
            product.get("currency", "INR")
        )

        rating = format_rating(
            product.get("rating")
        )

        matched = product.get("matched_features") or []

        unverified = product.get("unverified_features") or []

        lines.append(f"{index}. {name}")

        lines.append(f"Price: {price}")

        lines.append(f"Rating: {rating}")

        if matched:

            lines.append(
                "Matched features: " + ", ".join(matched)
            )

        if unverified:

            lines.append(
                "Unverified features: " + ", ".join(unverified)
            )

        lines.append("")

    if count > 1:

        best_product = recommendations[0]

        lines.append(
            f"{best_product['name']} ranks highest "
            "according to your current preferences "
            "and our matching rules."
        )

    lines.append(
        "Recommendations are based only on "
        "the available product information."
    )

    return "\n".join(lines)


# --------------------------------------------------
# 10. ACKNOWLEDGEMENT RESPONSE
# --------------------------------------------------

def acknowledgement_response():

    return (
        "You're welcome! Let me know if you'd like "
        "help exploring or comparing more products."
    )
