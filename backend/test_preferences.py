
from preference_extractor import extract_preferences

message = "I need wireless headphones under 3000 rupees with good battery life"

preferences = extract_preferences(message)

print("Extracted preferences:")
print(preferences)
