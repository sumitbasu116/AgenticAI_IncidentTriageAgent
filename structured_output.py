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
            "content": """
            You are an incident triage assistant.

            Return the incident report as JSON
            with the following fields:

            - severity
            - root_cause
            - evidence
            - recommended_action

            Return only JSON.
            """
        },
        {
            "role": "user",
            "content": """
            Payment API is failing.
            CPU utilization is 85%.
            Logs show database connection timeouts.
            """
        }
    ],
    "temperature": 0.1
}

payload["response_format"] = {
    "type": "json_schema",
    "json_schema": {
        "name": "incident_report",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "severity": {
                    "type": "string",
                    "enum": [
                        "LOW", "MEDIUM",
                        "HIGH", "CRITICAL"
                    ]
                },
                "root_cause": {
                    "type": "string"
                },
                "evidence": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    }
                },
                "recommended_action": {
                    "type": "string"
                }
            },
            "required": [
                "severity",
                "root_cause",
                "evidence",
                "recommended_action"
            ],
            "additionalProperties": False
        }
    }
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
    content = data["choices"][0]["message"]["content"]

    # Print the LLM response
    print(content)
    # Convert JSON string into a Python dictionary
    incident_report = json.loads(content)

    print(type(content))
    print(type(incident_report))
    # Print token usage
    print(data["usage"])

    # Access individual fields
    print(incident_report["severity"])

    print("Root Cause:", incident_report["root_cause"])

    print("Evidence:")
    for evidence in incident_report["evidence"]:
        print("-", evidence)
    print("Recommended Action:",
        incident_report["recommended_action"])

except requests.exceptions.Timeout:
    print("Request timed out.")

except requests.exceptions.HTTPError as e:
    print("HTTP error:", e)

except requests.exceptions.RequestException as e:
    print("Request failed:", e)