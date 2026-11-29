
import requests
from prompts import SYSTEM_PROMPT

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2"


def get_ai_response(user_message, conversation_history=None):
    if conversation_history is None:
        conversation_history = []

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    messages.extend(conversation_history)

    messages.append({
        "role": "user",
        "content": user_message
    })

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "messages": messages,
                "stream": False
            },
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        return result["message"]["content"]

    except requests.exceptions.ConnectionError:
        return "I couldn't connect to my AI engine. Please check whether Ollama is running."

    except requests.exceptions.Timeout:
        return "My AI engine is taking too long to respond. Please try again."

    except requests.exceptions.RequestException as error:
        return f"Something went wrong while processing your request: {error}"
