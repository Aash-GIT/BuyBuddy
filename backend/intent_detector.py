
import re

from context_engine import analyze_context


INTENT_PATTERNS = {

    "reset_preferences": [
        r"\breset\b.*\b(preferences|requirements|budget)\b",
        r"\bforget\b.*\b(preferences|requirements|budget)\b",
        r"\bstart over\b",
        r"\bnew chat\b",
        r"\bclear\b.*\b(memory|preferences|conversation)\b"
    ],

    "product_comparison": [
        r"\bcompare\b",
        r"\bcomparison\b",
        r"\bversus\b",
        r"\bvs\b",
        r"\bdifference between\b",
        r"\bwhich one is better\b",
        r"\bwhich is better\b"
    ],

    "budget_analysis": [
        r"\bwithin\b.*\bbudget\b",
        r"\bunder\b.*\bmy budget\b",
        r"\bafford\b",
        r"\baffordable for me\b",
        r"\bover\b.*\bbudget\b",
        r"\bexceed\b.*\bbudget\b",
        r"\bfit\b.*\bbudget\b",
        r"\btoo expensive\b",
        r"\bis this\b.*\bunder\b",
        r"\bis this\b.*\bbudget\b"
    ],

    "purchase_evaluation": [
        r"\bworth buying\b",
        r"\bworth it\b",
        r"\bshould i buy\b",
        r"\bshould i purchase\b",
        r"\bgood value\b",
        r"\bvalue for money\b",
        r"\bis this product good\b",
        r"\bis this a good\b"
    ],

    "feature_inquiry": [
        r"\bwhat features\b",
        r"\bwhat specifications\b",
        r"\bwhat specs\b",
        r"\bproduct specifications\b",
        r"\btell me\b.*\bfeatures\b",
        r"\bdoes (this|it)\b.*\bhave\b",
        r"\bdoes (this|it)\b.*\bsupport\b",
        r"\bhow long\b.*\bbattery\b",
        r"\bwhat is\b.*\bbattery life\b"
    ],

    "product_analysis": [
        r"\btell me about\b.*\b(product|this|item)\b",
        r"\bcurrently viewing\b",
        r"\bcurrent product\b",
        r"\banaly[sz]e\b.*\b(product|this|item)\b",
        r"\bexplain\b.*\b(product|this|item)\b",
        r"\bproduct details\b",
        r"\bwhat is this product\b",
        r"\bhow much\b.*\b(this|it)\b",
        r"\bwhat is\b.*\bprice\b",
        r"\bwhat is\b.*\brating\b"
    ],

    "budget_refinement": [
        r"\bsomething cheaper\b",
        r"\bshow me cheaper\b",
        r"\bmake it cheaper\b",
        r"\bmore affordable\b",
        r"\bincrease\b.*\bbudget\b",
        r"\bdecrease\b.*\bbudget\b",
        r"\breduce\b.*\bbudget\b",
        r"\bchange\b.*\bbudget\b",
        r"\bmy new budget\b",
        r"\bmy budget is\b",
        r"\bno budget limit\b"
    ],

    "preference_refinement": [
        r"^only\b",
        r"^preferably\b",
        r"\bi prefer\b",
        r"\bchange\b.*\bbrand\b",
        r"\bnot this brand\b",
        r"\bother brands\b",
        r"\binstead of\b",
        r"\bany brand\b",
        r"\bno brand preference\b"
    ],

    "product_discovery": [
        r"\bfind\b",
        r"\bsearch for\b",
        r"\brecommend\b",
        r"\bsuggest\b",
        r"\bshow me\b",
        r"\bi want\b",
        r"\bi need\b",
        r"\bi am looking for\b",
        r"\bi'm looking for\b",
        r"\bbest\b.*\bunder\b",
        r"\balternatives\b"
    ]
}


def detect_intent(message, preferences=None):

    if not isinstance(message, str):
        return "general_conversation"

    message = message.strip().lower()

    if not message:
        return "general_conversation"

    preferences = preferences or {}

    # Simple greetings

    if re.fullmatch(
        r"(hi|hello|hey|good morning|good evening)"
        r"(\s+buybuddy)?[!. ]*",
        message
    ):
        return "greeting"

    # Simple acknowledgements

    if re.fullmatch(
        r"(thanks|thank you|okay|ok|cool|great|nice)"
        r"(\s+buybuddy)?[!. ]*",
        message
    ):
        return "acknowledgement"

    # Analyze contextual operations

    context = analyze_context(
        message,
        preferences
    )

    budget_action = context[
        "budget_operation"
    ]["action"]

    # Explicit complete conversation reset

    if re.search(
        r"\b(?:start over|new chat)\b|"
        r"\b(?:reset|clear|forget)\b.*"
        r"\b(?:preferences|requirements|memory|conversation)\b",
        message
    ):
        return "reset_preferences"

    # Preserve the purpose of product questions

    protected_intents = [

        "product_comparison",

        "budget_analysis",

        "purchase_evaluation",

        "feature_inquiry",

        "product_analysis"
    ]

    for intent in protected_intents:

        for pattern in INTENT_PATTERNS[intent]:

            if re.search(pattern, message):

                return intent

    # Preference removal

    if (
        context["clear_brand"]
        or context["removed_features"]
    ):

        return "preference_refinement"

    # Cheaper alternatives

    if context["cheaper_requested"]:

        return "budget_refinement"

    # Preserve product discovery requests

    for pattern in INTENT_PATTERNS[
        "product_discovery"
    ]:

        if re.search(pattern, message):

            return "product_discovery"

    # Contextual budget operations

    if budget_action != "none":

        return "budget_refinement"

    # Remaining ordinary intents

    for intent, patterns in INTENT_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, message):

                return intent

    return "general_conversation"
