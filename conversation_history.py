import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}
messages=[
        {
            "role": "system",
            "content": "You are a helpful assistant."
        }
    ]
user_input = input("You:")
messages.append(
    {
        "role": "user",
        "content": user_input
    }
)

payload = {
    "model": "openai/gpt-oss-20b",
    "messages": messages,
    "temperature": 0.1
}

try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    # Raise an exception for HTTP 4xx or 5xx errors
    response.raise_for_status()

    # Parse the JSON response
    data = response.json()

    # Print the LLM response
    print(data["choices"][0]["message"]["content"])

    # Print token usage
    print(data["usage"])

except requests.exceptions.Timeout:
    print("Request timed out.")

except requests.exceptions.HTTPError as e:
    print("HTTP error:", e)

except requests.exceptions.RequestException as e:
    print("Request failed:", e)