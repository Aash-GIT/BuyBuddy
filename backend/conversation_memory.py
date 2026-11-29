
import uuid


# Temporary storage for different users' conversations
sessions = {}


def create_session():
    """
    Creates a new conversation session.
    """

    session_id = str(uuid.uuid4())

    sessions[session_id] = {
        "preferences": {
            "category": None,
            "budget": None,
            "brand": None,
            "features": []
        },
        "history": []
    }

    return session_id


def get_session(session_id):
    """
    Retrieves an existing session.
    Creates a new session if the ID is missing or unknown.
    """

    if not session_id or session_id not in sessions:
        session_id = create_session()

    return session_id, sessions[session_id]


def update_preferences(session, new_preferences):
    """
    Updates existing preferences without forgetting
    requirements from previous messages.
    """

    current_preferences = session["preferences"]

    # Update category, budget and brand when provided
    for key in ["category", "budget", "brand"]:

        new_value = new_preferences.get(key)

        if new_value is not None:
            current_preferences[key] = new_value

    # Preserve and combine features
    existing_features = current_preferences["features"]

    new_features = new_preferences.get("features", [])

    for feature in new_features:

        if feature.lower() not in [
            item.lower() for item in existing_features
        ]:
            existing_features.append(feature)

    return current_preferences


def add_to_history(session, role, message):
    """
    Stores a conversation message.
    """

    session["history"].append({
        "role": role,
        "content": message
    })


def get_conversation_history(session):
    """
    Returns the conversation history.
    """

    return session["history"]
