
from conversation_memory import (
    create_session,
    get_session,
    update_preferences,
    add_to_history,
    get_conversation_history
)


# Create a new customer session
session_id = create_session()

print("Session ID:", session_id)


# First customer message
session_id, session = get_session(session_id)

first_preferences = {
    "category": "headphones",
    "budget": 3000,
    "brand": None,
    "features": ["wireless"]
}

update_preferences(session, first_preferences)

add_to_history(
    session,
    "user",
    "I want wireless headphones under 3000"
)


# Second customer message
second_preferences = {
    "category": None,
    "budget": None,
    "brand": "Sony",
    "features": []
}

update_preferences(session, second_preferences)

add_to_history(
    session,
    "user",
    "Only Sony, please"
)


# Display final memory
print("\nRemembered preferences:")
print(session["preferences"])

print("\nConversation history:")
print(get_conversation_history(session))
