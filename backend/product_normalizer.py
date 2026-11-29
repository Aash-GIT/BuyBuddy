
import re
import math


KNOWN_BRANDS = [
    "Soundcore by Anker",
    "Soundcore",
    "Anker",
    "Sony",
    "JBL",
    "Bose",
    "boAt",
    "Noise",
    "Samsung",
    "Apple",
    "OnePlus",
    "Realme",
    "HP",
    "Dell",
    "Lenovo",
    "Asus",
    "Acer",
    "Logitech",
    "Sennheiser",
    "Philips",
    "Xiaomi",
    "Motorola",
    "Nothing"
]


CATEGORY_KEYWORDS = {
    "headphones": ["headphone", "headset"],
    "earbuds": ["earbud", "earphone", "tws"],
    "smartphones": ["smartphone", "mobile phone"],
    "laptops": ["laptop", "notebook", "macbook"],
    "smartwatches": ["smartwatch", "smart watch"],
    "speakers": ["speaker"],
    "keyboards": ["keyboard"],
    "mouse": ["mouse"],
    "tablets": ["tablet", "ipad"],
    "monitors": ["monitor"],
    "televisions": ["television", "smart tv"],
    "cameras": ["camera"]
}


FEATURE_KEYWORDS = [
    "wireless",
    "bluetooth",
    "noise cancellation",
    "active noise cancellation",
    "waterproof",
    "water resistant",
    "fast charging",
    "touchscreen",
    "gaming",
    "microphone",
    "rechargeable",
    "foldable",
    "5g",
    "usb-c",
    "wifi"
]


# Convert website prices into numeric values
def clean_price(value):

    if value is None or isinstance(value, bool):
        return None

    if isinstance(value, (int, float)):

        price = float(value)

    else:

        value = str(value).replace(",", "")

        match = re.fullmatch(
            r"\s*(?:₹|Rs\.?|INR)?\s*(\d+(?:\.\d+)?)\s*",
            value,
            re.IGNORECASE
        )

        if not match:
            return None

        price = float(match.group(1))

    if not math.isfinite(price) or price <= 0:
        return None

    return price


# Convert website ratings into numeric values
def clean_rating(value):

    if value is None or isinstance(value, bool):
        return None

    match = re.fullmatch(
        r"\s*(\d+(?:\.\d+)?)"
        r"(?:\s*(?:out of|/)\s*5)?"
        r"(?:\s*stars?)?\s*",
        str(value),
        re.IGNORECASE
    )

    if not match:
        return None

    rating = float(match.group(1))

    if math.isfinite(rating) and 0 <= rating <= 5:
        return rating

    return None


# Detect brand from the beginning of the title
def detect_brand(title):

    title = title.strip()

    sorted_brands = sorted(
        KNOWN_BRANDS,
        key=len,
        reverse=True
    )

    for brand in sorted_brands:

        pattern = r"^" + re.escape(brand) + r"\b"

        if re.search(pattern, title, re.IGNORECASE):

            # Avoid mistaking noise cancellation for a brand
            if brand.lower() == "noise":

                if re.match(
                    r"^noise\s+cancell",
                    title,
                    re.IGNORECASE
                ):
                    continue

            return brand

    return ""


# Detect product category
def detect_category(title):

    title = title.lower()

    for category, keywords in CATEGORY_KEYWORDS.items():

        if any(
            re.search(
                r"\b" + re.escape(keyword) + r"s?\b",
                title
            )
            for keyword in keywords
        ):

            return category

    return ""


# Detect features mentioned in the product title
def detect_features(title):

    title = title.lower()

    features = []

    # Detect standard features
    for feature in FEATURE_KEYWORDS:

        if re.search(
            r"\b" + re.escape(feature) + r"\b",
            title
        ):

            features.append(feature)

    # Detect noise cancellation variations
    if re.search(
        r"\b(?:noise cancell?ing|noise cancellation|anc)\b",
        title
    ):

        features.append("noise cancellation")

    # Detect active noise cancellation
    if re.search(
        r"\bactive noise cancell?(?:ing|ation)\b",
        title
    ):

        features.append("active noise cancellation")

    # Detect hybrid active noise cancellation
    if re.search(
        r"\bhybrid active noise cancell?(?:ing|ation)\b",
        title
    ):

        features.append("hybrid active noise cancellation")

    # Detect battery duration
    battery_match = re.search(
        r"\b\d+\s*[- ]?\s*(?:hours?|hrs?)\b",
        title
    )

    if battery_match:

        features.append(battery_match.group())

    # Remove duplicate features
    return list(dict.fromkeys(features))


# Normalize a single website product
def normalize_product(product):

    if not isinstance(product, dict):
        return None

    title = product.get("title") or product.get("name")

    if not isinstance(title, str) or not title.strip():
        return None

    title = title.strip()

    features = product.get("features", [])

    if isinstance(features, str):

        features = [features]

    if not isinstance(features, list):

        features = []

    # Clean existing features
    features = [
        feature.strip().lower()
        for feature in features
        if isinstance(feature, str) and feature.strip()
    ]

    # Add features detected from the title
    features.extend(detect_features(title))

    # Remove duplicate features
    features = list(dict.fromkeys(features))

    return {
        "name": title,

        "price": clean_price(
            product.get("price")
        ),

        "currency": "INR",

        "rating": clean_rating(
            product.get("rating")
        ),

        "brand": str(
            product.get("brand") or detect_brand(title)
        ),

        "category": str(
            product.get("category") or detect_category(title)
        ).lower(),

        "features": features,

        "image": product.get("image", ""),

        "url": product.get("url", "")
    }


# Normalize multiple website products
def normalize_products(products):

    if not isinstance(products, list):
        return []

    normalized_products = []

    for product in products:

        normalized = normalize_product(product)

        if normalized is not None:

            normalized_products.append(normalized)

    return normalized_products
