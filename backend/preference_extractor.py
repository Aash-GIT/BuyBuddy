
import json
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


def extract_preferences(user_message):

    system_prompt = """
You are BuyBuddy's shopping preference extraction engine.

Extract shopping requirements from the user's message.

Return ONLY valid JSON in this exact structure:

{
    "category": null,
    "budget": null,
    "brand": null,
    "features": []
}

CATEGORY RULES:
- If the user says headphones, earphones, earbuds or headsets,
  category must be "headphones".
- If the user says laptop or notebook, category must be "laptops".
- If the user says mobile or smartphone, category must be "mobiles".
- If the user says shoes or sneakers, category must be "shoes".
- If the user says watch or smartwatch, category must be "watches".
- If the user says keyboard or mouse, identify the appropriate category.
- Never leave category null when the product type is clearly mentioned.

OTHER RULES:
- Budget must be a number in INR.
- If no budget is mentioned, use null.
- If no brand is mentioned, use null.
- Features must be a list of strings.
- Do not invent requirements.
- Return JSON only, without markdown.

EXAMPLE:

User: I need wireless headphones under 3000 rupees.

Output:
{
    "category": "headphones",
    "budget": 3000,
    "brand": null,
    "features": ["wireless"]
}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                "stream": False,
                "format": "json"
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        extracted_data = json.loads(
            result["message"]["content"]
        )

        return extracted_data

    except (
        requests.exceptions.RequestException,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError
    ) as error:

        print("Preference extraction error:", error)

        return {
            "category": None,
            "budget": None,
            "brand": None,
            "features": []
        }
