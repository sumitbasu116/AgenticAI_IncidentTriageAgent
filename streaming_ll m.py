import requests
import os
from dotenv import load_dotenv
import json

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "openai/gpt-oss-20b",
    "messages": [
        {
            "role": "system",
            "content": "You are a helpful assistant."
        },
        {
            "role": "user",
            "content": "What is Agentic AI?"
        }
    ],
    "temperature": 0.1
}
payload["stream"] = True

try:
    response = requests.post(
        url,
        headers=headers,
        stream=True,
        json=payload,
        timeout=60
    )

    # Raise an exception for HTTP 4xx or 5xx errors
    response.raise_for_status()
    full_response = ""
    response.encoding = "utf-8"
    for line in response.iter_lines(decode_unicode=True):

        if not line:
            continue

        if line.startswith("data:"):
            data = line[5:].strip()

            if data == "[DONE]":
                break

            chunk = json.loads(data)

            if chunk.get("choices"):
                content = chunk["choices"][0]["delta"].get("content")

                if content:
                    full_response+=content
                    print(content, end="", flush=True)
    print()

except requests.exceptions.Timeout:
    print("Request timed out.")

except requests.exceptions.HTTPError as e:
    print("HTTP error:", e)

except requests.exceptions.RequestException as e:
    print("Request failed:", e)