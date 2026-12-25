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

response = requests.post(
    url,
    headers=headers,
    json=payload,
    timeout=60
)
response.raise_for_status()
data = response.json()

print(data["choices"][0]["message"]["content"])
print(data["usage"])
# Input tokens
print(data["usage"]["prompt_tokens"])

# Generated tokens
print(data["usage"]["completion_tokens"])

# Total tokens consumed
print(data["usage"]["total_tokens"])


# print(response.status_code)
# print(response.text)